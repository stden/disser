"""BDD вызывает настоящие API контура; дефекты создаются во временных данных."""

import json
import os
import tempfile
from copy import deepcopy
from pathlib import Path

from behave import given, then, when

from tools.thesis_dsl.__main__ import NUMERIC_SOURCES
from tools.thesis_dsl.citations import BibliographicEntry, validate_citation_metadata
from tools.thesis_dsl.generation import apply_outputs
from tools.thesis_dsl.layout import visible_passport
from tools.thesis_dsl.passport import PASSPORT
from tools.thesis_dsl.rules_dsl import evaluate
from tools.thesis_dsl.traces import load_trace_graph


@when('применена проекция через "{kind}"')
def apply_projection_case(context, kind):
    with tempfile.TemporaryDirectory() as directory:
        root, stage = Path(directory)/"repo", Path(directory)/"stage"
        (root/"generated").mkdir(parents=True)
        (stage/"generated").mkdir(parents=True)
        protected = root/"rules.py"
        protected.write_text("исходное основание")
        relative = "generated/probe.txt"
        if kind == "посторонний путь":
            relative = "rules.py"
        elif kind == "символьная ссылка":
            (root/relative).symlink_to(protected)
        elif kind == "жёсткая ссылка":
            os.link(protected, root/relative)
        else:
            raise AssertionError(kind)
        (stage/relative).write_text("новая проекция")
        error = None
        try:
            apply_outputs(root, stage, [relative])
        except ValueError as rejected:
            error = str(rejected)
        context.engine_protected = protected.read_text()
        context.engine_projection = (root/relative).read_text()
        context.engine_expected_write = kind == "жёсткая ссылка"
        context.engine_error = error


@then("защищённое основание сохранило исходное содержимое")
def protected_source_unchanged(context):
    assert context.engine_protected == "исходное основание"


@then("запись выполнена только в допустимой проекции")
def projection_scope_verified(context):
    if context.engine_expected_write:
        assert context.engine_error is None
        assert context.engine_projection == "новая проекция"
        return
    assert context.engine_error
    assert context.engine_projection == "исходное основание"


@when("узлы карты исследования переставлены в обратном порядке")
def permute_trace_nodes(context):
    model = json.loads((context.repo/"specs/dissertation/model.json").read_text())
    model["nodes"].reverse()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root/"specs/dissertation").mkdir(parents=True)
        (root/"specs/dissertation/model.json").write_text(json.dumps(model))
        context.engine_model_label = load_trace_graph(root).node_by_id("result.model").label


@then("результат модели связан с первым элементом научной новизны")
def trace_label_preserves_identity(context):
    assert context.engine_model_label == PASSPORT.novelty[0].text


@when("во второй копии паспорта изменён видимый текст локальным правилом Typst")
def change_second_passport(context):
    block = "Проанализировать процессы обмена знаниями."
    marked = '#metadata((thesis_dsl: "passport-boundary", block: "goal-tasks", edge: "begin"))\n'
    marked += block + '\n\n#metadata((thesis_dsl: "passport", block: "goal-tasks", text: '
    marked += json.dumps(block, ensure_ascii=False) + '))\n'
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        source = marked + '\n#block[\n#show "Проанализировать": "Не анализировать"\n' + marked + '\n]'
        (root/"toy.typ").write_text(source)
        context.engine_passport = visible_passport(root, "toy.typ", {"goal-tasks": block}, root/"render")


@then("контроль PDF обнаруживает изменённое вхождение")
def changed_passport_is_rejected(context):
    assert context.engine_passport["goal-tasks"] is False


@when('в заключении проверен ручной показатель "{text}"')
def inspect_manual_metric(context, text):
    data = {"texts": {"typst/parts/conclusion.typ": text}, "numeric_sources": NUMERIC_SOURCES}
    context.engine_violations = evaluate(data, selected=["numeric-literals"])


@when("в заключении проверен показатель из Python-проекции")
def inspect_generated_metric(context):
    inspect_manual_metric(context, '#metric("series2.by_condition.K_C_dsl.rate_pct", digits: 0)~%')


@then("правило числовых литералов сообщает нарушение")
def manual_metric_is_rejected(context):
    assert context.engine_violations
    assert all(item.rule == "numeric-literals" for item in context.engine_violations)


@then("правило числовых литералов не сообщает нарушения")
def generated_metric_is_accepted(context):
    assert not context.engine_violations


@when('проверена отсылка "{text}"')
def inspect_manual_reference(context, text):
    context.engine_violations = evaluate({"texts": {"chapter.typ": text}}, selected=["typed-references"])


@then("правило типизированных ссылок сообщает нарушение")
def manual_reference_is_rejected(context):
    assert context.engine_violations
    assert all(item.rule == "typed-references" for item in context.engine_violations)


@given("две библиографические записи с корректными скомпилированными ссылками")
def valid_citation_metadata(context):
    context.engine_entries = (BibliographicEntry("bib:a", 1, "Alpha."), BibliographicEntry("bib:b", 2, "Beta."))
    context.engine_metadata = [
        {"thesis_dsl": "bibliography-entry", "source_id": "bib:a", "number": 1},
        {"thesis_dsl": "bibliography-entry", "source_id": "bib:b", "number": 2},
        {"thesis_dsl": "citation", "ids": ["bib:a", "bib:b"]},
    ]


@when('в библиографическую связь внесён дефект "{defect}"')
def corrupt_citation_metadata(context, defect):
    metadata = deepcopy(context.engine_metadata)
    match defect:
        case "неизвестный источник":
            metadata[-1]["ids"].append("bib:unknown")
        case "неиспользованный":
            metadata[-1]["ids"].remove("bib:b")
        case "повтор якоря":
            metadata.append(deepcopy(metadata[0]))
        case "неверный номер":
            metadata[0]["number"] = 2
        case "утраченный якорь":
            metadata.pop(1)
        case _:
            raise AssertionError(defect)
    context.engine_citation_errors = validate_citation_metadata(context.engine_entries, metadata)


@then('проверка цитирования сообщает "{expected}"')
def citation_defect_is_reported(context, expected):
    assert any(expected in error for error in context.engine_citation_errors), context.engine_citation_errors


@when("проверена полная библиографическая связь")
def inspect_valid_citation_metadata(context):
    context.engine_citation_errors = validate_citation_metadata(context.engine_entries, context.engine_metadata)


@then("ошибок библиографической связи нет")
def citation_metadata_is_accepted(context):
    assert not context.engine_citation_errors, context.engine_citation_errors

"""Шаги проверки реестра и документальных контрактов."""

import json
import sys
import tempfile
from pathlib import Path

from behave import given, when, then

from bdd import document
from bdd.inventory import (MODES, check_coverage, collect_items, coverage_errors,
                           document_sources, math_spans, scenario_tags)


@given("фрагмент исходника Typst")
def given_typst_fragment(context):
    context.fragment = context.text


@when("выделены математические записи фрагмента")
def when_extract_math(context):
    context.expressions = [item["expression"] for item in math_spans(context.fragment)]


@then("получены ровно выражения")
def then_exact_math(context):
    assert context.expressions == [row["выражение"] for row in context.table], context.expressions


@when("проверен ошибочный математический фрагмент")
def when_invalid_math(context):
    context.fragment_error = None
    try:
        math_spans(context.fragment)
    except ValueError as error:
        context.fragment_error = str(error)


@then('ошибка фрагмента содержит "{message}"')
def then_fragment_error(context, message):
    assert context.fragment_error and message in context.fragment_error


@given("текущие исходники диссертации, автореферата и подключённых схем")
def given_current_sources(context):
    assert (context.repo / "typst/disser.typ").is_file()


@when("проверена карта BDD-покрытия")
def when_check_coverage(context):
    context.coverage_errors = check_coverage(context.repo)


@then("непокрытых или устаревших элементов нет")
def then_no_coverage_errors(context):
    assert not context.coverage_errors, "\n".join(context.coverage_errors)


def demo_items(text):
    return [{**item, "id": "demo:" + item["expression"], "source": "demo.typ", "kind": "math"}
            for item in math_spans(text)]


@given('реестр с формулой "{formula}" и сценарием "{tag}"')
def given_demo_registry(context, formula, tag):
    context.demo_current = demo_items(formula)
    context.demo_records = [{**item, "scenarios": [tag], "mode": "reference_model", "reason": "Независимый пример"}
                            for item in context.demo_current]


@when('в исходник добавлена формула "{formula}"')
def when_add_formula(context, formula):
    context.demo_current.extend(demo_items(formula))
    context.demo_errors = coverage_errors(context.demo_current, context.demo_records, scenario_tags(context.repo))


@then("контроль покрытия сообщает о новом элементе")
def then_missing_formula(context):
    assert any("Новый элемент" in error for error in context.demo_errors), context.demo_errors


@when("проверены ссылки реестра на сценарии")
def when_check_registry_links(context):
    context.demo_errors = coverage_errors(context.demo_current, context.demo_records, scenario_tags(context.repo))


@then("контроль покрытия сообщает об отсутствующем сценарии")
def then_missing_scenario(context):
    assert any("Отсутствующий сценарий" in error for error in context.demo_errors), context.demo_errors


@when("собран граф исходников диссертации и автореферата")
def when_source_graph(context):
    context.source_graph = document_sources(context.repo)


@then("все включения находятся внутри репозитория и существуют")
def then_valid_source_graph(context):
    assert context.source_graph
    assert all(path.is_file() and path.is_relative_to(context.repo) for path in context.source_graph)


@then("в графе присутствует приложение с портфелем проектов")
def then_appendix_present(context):
    assert context.repo / "typst/parts/appendix-a.typ" in context.source_graph


@given("описание ПОЯ с абстрактным и конкретным синтаксисом, семантикой и ограничениями")
def given_complete_language(context):
    context.language = {"абстрактный синтаксис", "конкретный синтаксис", "семантика", "ограничения"}


@given('описание ПОЯ без компонента "{component}"')
def given_incomplete_language(context, component):
    given_complete_language(context)
    context.language.remove(component)


@when("проверен состав описания языка")
def when_validate_language(context):
    context.language_valid = document.language_complete(context.language)


@then("описание языка полно")
def then_complete_language(context):
    assert context.language_valid


@then("описание языка неполно")
def then_incomplete_language(context):
    assert not context.language_valid


@when("прочитана декларативная карта диссертации")
def when_read_dsl(context):
    context.thesis_model = document.read_model(context.repo)


@then("в карте четыре положения, пять утверждений и три леммы")
def then_scientific_roles(context):
    nodes = context.thesis_model["nodes"]
    assert len([n for n in nodes if n["id"].startswith("position.")]) == 4
    assert len([n for n in nodes if n["kind"] == "proposition"]) == 5
    assert len([n for n in nodes if n["kind"] == "lemma"]) == 3


@then("будущие исследования не содержат полученных результатов")
def then_no_future_results(context):
    planned = [n for n in context.thesis_model["nodes"] if n.get("execution") == "not_run"]
    assert planned
    assert all(n["status"] == "план" and not n.get("metric_refs") for n in planned)


@when("запущена проверка актуальности представлений DSL")
def when_check_dsl(context):
    context.dsl_errors = document.projection_errors(context.repo)


@then("проверка представлений завершается успешно")
def then_dsl_current(context):
    assert not context.dsl_errors, context.dsl_errors


@when("проверены общие фрагменты введения")
def when_shared_fragments(context):
    context.shared_sources = document.shared_intro(context.repo)


@then("цель, задачи, новизна и положения подключаются из одного источника")
def then_shared_fragments(context):
    introduction, abstract = context.shared_sources
    required = {context.repo / "typst/parts/intro" / name for name in ("goal-tasks.typ", "novelty.typ", "positions.typ")}
    assert required <= introduction
    assert introduction == abstract, (introduction, abstract)


@when("проверены библиография и статистика документов")
def when_statistics(context):
    context.saved_stats, context.rendered_stats, context.source_count = document.document_statistics(context.repo)


@then("число источников соответствует списку литературы")
def then_bibliography_count(context):
    assert context.saved_stats["sources"] == context.source_count


@then("экспортированная статистика соответствует собираемому документу")
def then_rendered_statistics(context):
    assert all(context.saved_stats[key] == value for key, value in context.rendered_stats.items())
    audit = document.math_render_audit(context.repo)
    assert not audit["missing"], audit["missing"]
    assert not audit["helper_errors"], audit["helper_errors"]
    assert audit["rendered_occurrences"] >= audit["expected_occurrences"] > 0


@when("выполнена регрессия межглавных ссылок и приложения")
def when_reference_regression(context):
    context.references = document.command_result(context.repo, ["sh", "tools/test_figure_references.sh"])


@then("ссылки на приложение используют номер А.1")
def then_appendix_references(context):
    assert context.references.returncode == 0, context.references.stdout + context.references.stderr
    assert "таблица А.1; рисунок А.1" in context.references.stdout


@then("все содержательные исходники представлены в карте")
def then_all_sources_registered(context):
    items = collect_items(context.repo)
    assert {item["source"] for item in items if item["kind"] == "source"} == {
        str(path.relative_to(context.repo)) for path in document_sources(context.repo)}
    assert not context.coverage_errors, context.coverage_errors


@then("вид проверки различает пример, реальную реализацию и документальный контракт")
def then_coverage_modes(context):
    records = json.loads((context.repo / "bdd/coverage.json").read_text(encoding="utf-8"))
    assert {item["mode"] for item in records} == MODES


@then("граф включает импортированные helpers и Python-реестр иллюстраций")
def then_python_sources(context):
    required={"generated/metrics.typ","generated/metric-values.json","tools/thesis_dsl/illustrations.py","tools/thesis_dsl/illustrations_data.py"}
    paths={path.relative_to(context.repo).as_posix() for path in context.source_graph}
    assert required<=paths,required-paths
    assert not any(path.startswith("generated/figures/") and path.endswith(".typ") for path in paths)


@when("сверены активные SVG с Python-данными иллюстраций")
def when_compare_python_figures(context):
    from bdd.inventory import illustration_items
    from tools.thesis_dsl.illustrations import PROFILES,build_registry,render_svg
    active={item["illustration"] for item in illustration_items(context.repo)}
    context.figure_registry={item.name:item for item in build_registry(context.repo)}
    context.figure_errors=[]
    for name in sorted(active):
        for profile in PROFILES:
            path=context.repo/"generated/figures"/profile.name/(name+".svg")
            if not path.is_file() or path.read_text()!=render_svg(context.figure_registry[name],profile):
                context.figure_errors.append(str(path))


@then("обе полосы набора совпадают с проекциями")
def then_figures_current(context):
    assert not context.figure_errors,context.figure_errors


@then("отображения модели направлены к предметному основанию")
def then_graphic_trace_directions(context):
    model=context.figure_registry["model-m"]
    assert {(edge.source,edge.target,edge.label) for edge in model.edges}=={
        ("process","domain","Φ_D"),("syntax","process","Φ_P"),("artifacts","syntax","Φ_S")}
    text=" ".join(node.title+" "+node.text for layer in model.layers for node in layer.nodes)
    assert all(symbol in text for symbol in ("K","Amb_B","Pη","Sη","∩","∅"))


@given('временный документ Typst имеет случай "{case}"')
def given_toy_document(context,case):
    temporary=tempfile.TemporaryDirectory(prefix="bdd-math-")
    context.add_cleanup(temporary.cleanup)
    context.document_fixture=Path(temporary.name)
    sources={
        "повторное включение":'#include "shared.typ"\n#include "shared.typ"',
        "скрытая формула":"$x = 1$\n#if false [$x = 1$]",
        "неизвестная подстановка":"#let unsupported = 1\n$x = #unsupported$",
        "изменённый параметр":"#let base-rule = (threshold: 20000)\n$T = #base-rule.threshold$",
    }
    (context.document_fixture/"main.typ").write_text(sources[case])
    (context.document_fixture/"shared.typ").write_text("$x = 1$")
    context.document_case=case


@when("математические тела проверены независимым запросом Typst")
def when_math_fixture(context):
    context.math_contract_error=None
    try:
        context.math_fixture=document.math_render_audit(context.document_fixture,"main.typ")
    except ValueError as error:
        context.math_contract_error=str(error)


@then('исход содержательной сверки равен "{status}"')
def then_math_fixture(context,status):
    if status=="нет контракта":
        assert context.math_contract_error and "динамическ" in context.math_contract_error
        return
    assert context.math_contract_error is None,context.math_contract_error
    audit=context.math_fixture
    if status=="отсутствует":
        assert sum(item["count"] for item in audit["missing"])==1,audit
        return
    assert status=="сохранено" and not audit["missing"],audit
    assert audit["authored_occurrences"]==1 and audit["rendered_occurrences"]==2


@when("проверены динамические математические контракты основной рукописи")
def when_dynamic_contracts(context):
    context.dynamic_audit=document.math_render_audit(context.repo)


@then("поля лояльности разрешены из Python-модели")
def then_loyalty_dynamic(context):
    audit=context.dynamic_audit
    contracts=[item for item in audit["dynamic_contracts"] if item["family"]=="loyalty"]
    assert contracts and all(item["resolved"] for item in contracts)
    assert not audit["missing"],audit["missing"]


@then("степени и текстовые ветви p-value согласованы с исходными метриками")
def then_metric_dynamic(context):
    audit=context.dynamic_audit
    contracts=[item for item in audit["dynamic_contracts"] if item["family"]=="metric"]
    assert contracts and all(item.get("reason") for item in contracts)
    assert any(item["resolved"] is None for item in contracts)
    assert any(item["resolved"] is not None for item in contracts)
    assert not audit["helper_errors"],audit["helper_errors"]

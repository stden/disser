"""Русские шаги проверки сохранённого эксперимента и реальных интерпретаторов."""

import json
import math
import tempfile
from pathlib import Path

import pandas as pd
from behave import given, then, when

from bdd import empirical


def close(actual, expected):
    assert math.isclose(actual, float(expected), rel_tol=1e-9, abs_tol=1e-9), (actual, expected)


def expect_value_error(context, action):
    try:
        action()
    except ValueError as error:
        context.empirical_error = error
        return
    raise AssertionError("Ожидалась ошибка значения")


def assert_table(actual, expected, ordered=True):
    if not ordered:
        actual = actual.sort_values(list(actual.columns), kind="mergesort")
        expected = expected.sort_values(list(expected.columns), kind="mergesort")
    pd.testing.assert_frame_equal(actual.reset_index(drop=True), expected.reset_index(drop=True), check_dtype=False)


@when("индекс ARS рассчитан для компонентов {components}")
def ars(context, components):
    context.empirical_number = empirical.ars_score(json.loads(components))


@when("индекс ARS запрошен для недопустимых компонентов {components}")
def invalid_ars(context, components):
    expect_value_error(context, lambda: empirical.ars_score(json.loads(components)))


@then("численный результат равен {expected}")
def numeric_result(context, expected):
    close(context.empirical_number, expected)


@then("вход отвергнут с ошибкой значения")
def value_error(context):
    assert isinstance(context.empirical_error, ValueError)


@when("рассчитан интервал Уилсона для {successes:d} успехов из {count:d}")
def wilson(context, successes, count):
    context.empirical_interval = empirical.wilson_interval(successes, count)


@then("границы интервала равны {lower} и {upper}")
def interval(context, lower, upper):
    close(context.empirical_interval[0], lower)
    close(context.empirical_interval[1], upper)


@when("рассчитан критерий Мак-Немара для {first:d} и {second:d} расходящихся пар")
def mcnemar(context, first, second):
    context.empirical_number = empirical.mcnemar_probability(first, second)


@when("сводка серии {series:d} пересчитана из сохранённого журнала")
def summarize(context, series):
    context.empirical_summary = empirical.historical_summary(series)


@then("в условии {condition} учтено {count:d} решений и {passed:d} верных с медианой {tokens} лексем")
def condition_summary(context, condition, count, passed, tokens):
    row = context.empirical_summary["by_condition"][condition]
    assert (row["n"], row["pass"]) == (count, passed)
    close(row["rate"], passed / count)
    close(row["review_tokens_median"], tokens)


@then("сравнение языка с глоссарием содержит {count:d} пар, {first:d} и {second:d} расхождений и вероятность {probability}")
def paired_summary(context, count, first, second, probability):
    row = context.empirical_summary["pairs"]["K_C_dsl vs K_B_glossary"]
    assert (row["n_pairs"], row["only_first"], row["only_second"]) == (count, first, second)
    close(row["p_mcnemar"], probability)


@then("сравнение {pair} содержит 48 пар, {first:d} и {second:d} расхождений с вероятностью {probability}")
def series1_pairs(context, pair, first, second, probability):
    row = context.empirical_summary["pairs"][pair]
    assert (row["n_pairs"], row["only_first"], row["only_second"]) == (48, first, second)
    close(row["p_mcnemar"], probability)


@when("прочитана сохранённая чувствительность варианта {variant}")
def sensitivity(context, variant):
    context.empirical_summary = empirical.saved_sensitivity(variant)


@then("числа верных решений без знания, с глоссарием и с языком равны {none:d}, {text:d} и {language:d} из {count:d}")
def sensitivity_counts(context, none, text, language, count):
    rows = context.empirical_summary["by_condition"]
    for condition, passed in zip(("K_A_none", "K_B_glossary", "K_C_dsl"), (none, text, language), strict=True):
        assert (rows[condition]["n"], rows[condition]["pass"]) == (count, passed)
        close(rows[condition]["rate"], passed / count)


@then("вероятность сравнения языка с глоссарием равна {probability}")
def sensitivity_probability(context, probability):
    close(context.empirical_summary["pairs"]["K_C_dsl vs K_B_glossary"]["p_mcnemar"], probability)


@when("компактность пересчитана по сохранённым артефактам без записи отчёта")
def compactness(context):
    context.empirical_report = empirical.compactness_report()


@then("учтены {records:d} записей и все {count:d} программ ADSL-K с медианами {original} и {compact} лексем")
def compactness_programs(context, records, count, original, compact):
    report = context.empirical_report
    assert len(report["artifacts"]) == records
    row = report["conditions"]["K_C_dsl"]
    assert (row["records"], row["encoded"], row["measured_originals"]) == (count, count, count)
    close(row["paired_original_median"], original)
    close(row["compact_median"], compact)


@then("учтены {count:d} эталонов с медианами {original} и {compact} лексем")
def compactness_references(context, count, original, compact):
    row = context.empirical_report["reference_summary"]
    assert (row["records"], row["encoded"]) == (count, count)
    close(row["original_median"], original)
    close(row["compact_median"], compact)


@then("ошибочная историческая программа также включена в измерение")
def compactness_wrong(context):
    rows = [row for row in context.empirical_report["artifacts"] if row["condition"] == "K_C_dsl" and row["historical_outcome"] != "pass"]
    assert len(rows) == 1
    assert rows[0]["historical_outcome"] == "wrong_values"
    assert rows[0]["status"] == "encoded"


@when("эталон {identifier} серии {series:d} прочитан для набора {dataset}")
def reference(context, identifier, series, dataset):
    context.empirical_reference = empirical.reference_case(series, identifier, dataset)


@then("преобразование JSON в текст и обратно сохраняет точное дерево")
def roundtrip(context):
    case = context.empirical_reference
    assert empirical.roundtrip_program(case["program"]) == case["program"]


@then("валидатор принимает эталон, а исходное и текстовое исполнения совпадают с независимым эталоном задачи")
def text_reference(context):
    case = context.empirical_reference
    assert empirical.check_program(case["program"], 2) == []
    actual = empirical.execute_case(case)
    translated = empirical.execute_case(case, text=True)
    assert_table(actual, translated)
    assert_table(actual, case["expected"], ordered=case["task"].sort)


@then("валидатор принимает эталон, а исполнение совпадает с независимым эталоном задачи")
def base_reference(context):
    case = context.empirical_reference
    assert empirical.check_program(case["program"], 1) == []
    assert_table(empirical.execute_case(case), case["expected"], ordered=case["task"].sort)


@given("маленький набор ДТП с отсутствующим населением, пустым регионом и нулём пострадавших")
def small_data(context):
    context.empirical_data = empirical.small_dataset()


@when("задача {identifier} серии {series:d} исполнена эталонной программой и функцией pandas")
def small_reference(context, identifier, series):
    context.empirical_reference = empirical.reference_case(series, identifier, context.empirical_data)
    context.empirical_actual = empirical.execute_case(context.empirical_reference)


@then("оба результата содержат столбцы {columns} и строки {rows}")
def oracle_table(context, columns, rows):
    columns = json.loads(columns)
    expected = pd.DataFrame(json.loads(rows), columns=columns)
    ordered = context.empirical_reference["task"].sort
    assert_table(context.empirical_actual[columns], expected, ordered=ordered)
    assert_table(context.empirical_reference["expected"][columns], expected, ordered=ordered)


def feature_table(table):
    def scalar(value):
        try:
            return json.loads(value)
        except ValueError:
            return value
    return pd.DataFrame([[scalar(value) for value in row.cells] for row in table], columns=table.headings)


@given("таблица ДТП для арифметического края")
@given("таблица ДТП для предметного расчёта")
def arithmetic_data(context):
    context.empirical_data = (feature_table(context.table), pd.DataFrame())


@given("таблица населения для предметного расчёта")
def population_data(context):
    context.empirical_data = (context.empirical_data[0], feature_table(context.table))


@given("население A в 2023 году равно нулю")
def zero_population(context):
    population = context.empirical_data[1]
    population.loc[(population.region == "A") & (population.year == 2023), "population"] = 0


@when("исполнен текст ADSL-K")
def run_text(context):
    context.empirical_actual = empirical.run_text(context.text, *context.empirical_data)


@then("таблица результата равна")
def actual_table(context):
    assert_table(context.empirical_actual, feature_table(context.table))


@when("проверен текст ADSL-K {source}")
def check_text(context, source):
    context.empirical_errors = empirical.check_text(source.replace("\\n", "\n"))


@then("сообщение валидатора содержит {message}")
def validator_error(context, message):
    assert any(message in error for error in context.empirical_errors), context.empirical_errors


@when("разобран ошибочный текст ADSL-K {source}")
def syntax_error(context, source):
    expect_value_error(context, lambda: empirical.parse_text(source.replace("\\n", "\n")))


@then("синтаксическая ошибка указывает строку")
def syntax_location(context):
    assert "строка" in str(context.empirical_error)


@when("форматтер получает дерево с неизвестным полем")
def unrepresentable(context):
    program = {"steps": [], "output": {"table": "accidents"}, "unknown": 1}
    expect_value_error(context, lambda: empirical.roundtrip_program(program))


@when("форматтер получает неполное дерево {program}")
def malformed_tree(context, program):
    expect_value_error(context, lambda: empirical.roundtrip_program(json.loads(program)))


@when("классифицировано исключение {kind} с сообщением {message}")
def classify_ghost(context, kind, message):
    context.empirical_ghost = empirical.is_ghost(kind, message)


@then("признак неизвестной ссылки равен {expected}")
def ghost_result(context, expected):
    assert context.empirical_ghost is (expected == "да")


@when("оценщик серии {series:d} проверяет временный артефакт {kind} с содержимым {source}")
def evaluate_artifact(context, series, kind, source):
    directory = temporary_directory(context)
    artifact = directory / ("solution.py" if kind == "python" else "program.json")
    if source != "отсутствует":
        artifact.write_text(source, encoding="utf-8")
    context.empirical_outcome = empirical.evaluate_artifact(series, kind, artifact, directory)["outcome"]


@when('с эталоном [["A",1],["B",NaN]] сопоставлен результат {rows} со столбцами {columns}')
def compare(context, rows, columns):
    expected = pd.DataFrame([["A", 1], ["B", math.nan]], columns=["region", "v"])
    actual = pd.DataFrame(json.loads(rows), columns=json.loads(columns))
    context.empirical_outcome = empirical.compare_tables(expected, actual)


@then("исход сопоставления равен {expected}")
def comparison(context, expected):
    assert context.empirical_outcome == expected


@when('упорядоченный результат {rows} сопоставлен с {reference}')
def compare_order(context, rows, reference):
    expected = pd.DataFrame(json.loads(reference), columns=["region", "v"])
    actual = pd.DataFrame(json.loads(rows), columns=["region", "v"])
    context.empirical_outcome = empirical.compare_tables(expected, actual, ordered=True)


@when("значение {value:f} сопоставлено с единицей при одном десятичном знаке")
def compare_tolerance(context, value):
    expected = pd.DataFrame([["A", 1]], columns=["region", "v"])
    actual = pd.DataFrame([["A", value]], columns=["region", "v"])
    context.empirical_outcome = empirical.compare_tables(expected, actual, decimals=1)


def temporary_directory(context):
    directory = tempfile.TemporaryDirectory(prefix="disser-bdd-measure-")
    context.add_cleanup(directory.cleanup)
    return Path(directory.name)


def measurement_log(directory, rows):
    results = directory / "results"
    results.mkdir()
    (results / "runs_k.jsonl").write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")


@when("компактность рассчитана по временному журналу с шестью разными состояниями артефактов")
def invalid_artifact_report(context):
    directory = temporary_directory(context)
    cases = [
        ("missing", "K_C_dsl", None),
        ("invalid", "K_C_dsl", "{bad"),
        ("unknown_table", "K_C_dsl", '{"steps":[],"output":{"table":"unknown"}}'),
        ("unknown_field", "K_C_dsl", '{"steps":[],"output":{"table":"accidents"},"unknown":1}'),
        ("invalid_python", "K_B_glossary", "def solve(:"),
        ("valid_python", "K_A_none", "def solve(a, p):\n    return a\n"),
    ]
    rows = [{"run_id": name, "condition": condition, "outcome": "wrong_values"} for name, condition, _ in cases]
    measurement_log(directory, rows)
    for name, condition, source in cases:
        if source is None:
            continue
        filename = "program.json" if condition == "K_C_dsl" else "solution.py"
        path = directory / "results/artifacts_k" / name / filename
        path.parent.mkdir(parents=True)
        path.write_text(source, encoding="utf-8")
    context.empirical_report = empirical.compactness_report(directory)


@then("четыре DSL записи содержат по одному missing, invalid_json, encoded и unrepresentable_ast")
def invalid_artifact_counts(context):
    row = context.empirical_report["conditions"]["K_C_dsl"]
    assert (row["records"], row["measured_originals"], row["encoded"]) == (4, 3, 1)
    assert row["statuses"] == {"missing": 1, "invalid_json": 1, "encoded": 1, "unrepresentable_ast": 1}
    assert row["semantic_error_artifacts"] == 1


@then("невалидный Python остаётся измеренным, а десять отсутствующих эталонов учтены явно")
def invalid_python_count(context):
    report = context.empirical_report
    row = report["conditions"]["K_B_glossary"]
    assert row["measured_originals"] == 1
    assert row["statuses"] == {"invalid_python": 1}
    assert report["reference_summary"]["statuses"] == {"missing": 10}
    assert report["reference_summary"]["compact_median"] is None


@when("компактность запрошена для ошибочного журнала {kind}")
def invalid_log(context, kind):
    directory = temporary_directory(context)
    row = {"run_id": "same", "condition": "K_C_dsl"}
    rows = [row, row] if kind == "duplicate_run_id" else [{**row, "condition": "unknown"}]
    measurement_log(directory, rows)
    expect_value_error(context, lambda: empirical.compactness_report(directory))


@when("полный глоссарий подготовлен во временном каталоге вне experiment")
def staging(context):
    directory = tempfile.TemporaryDirectory(prefix="disser-bdd-glossary-")
    context.add_cleanup(directory.cleanup)
    context.empirical_stage = Path(directory.name) / "control"
    empirical.prepare_control(context.empirical_stage)


@then("манифест имеет статус prepared; no AI results и проверка контрольных сумм проходит")
def staging_manifest(context):
    manifest = json.loads((context.empirical_stage / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "prepared; no AI results"
    assert manifest["protocol"] == "full-glossary-control-v1"
    assert empirical.verify_control(context.empirical_stage) == context.empirical_stage


@then("в стенде глоссарий совпадает с GLOSSARY_FULL.md, а эталоны сохранены")
def staging_inputs(context):
    stage = context.empirical_stage
    assert (stage / "GLOSSARY.md").read_bytes() == (empirical.EXPERIMENT / "GLOSSARY_FULL.md").read_bytes()
    references = sorted((stage / "reference_programs_k").glob("*.json"))
    assert len(references) == 10
    for path in references:
        assert path.read_bytes() == (empirical.EXPERIMENT / "reference_programs_k" / path.name).read_bytes()


@then("каталог не содержит результатов или запроса исполнения")
def no_execution(context):
    assert not (context.empirical_stage / "results").exists()
    assert not (context.empirical_stage / "execution.json").exists()


@when("для нового контроля выбран исходный каталог experiment")
def source_protection(context):
    expect_value_error(context, lambda: empirical.verify_control(empirical.EXPERIMENT))


@when("глоссарий изменён только во временном стенде")
def corrupt_staging(context):
    (context.empirical_stage / "GLOSSARY.md").write_text("Изменённый вход", encoding="utf-8")


@then("проверка стенда отвергает изменение с указанием GLOSSARY.md")
def staging_corruption(context):
    expect_value_error(context, lambda: empirical.verify_control(context.empirical_stage))
    assert "GLOSSARY.md" in str(context.empirical_error)


@when("прочитан узел исследования {identifier}")
def study_node(context, identifier):
    context.empirical_node = empirical.study_node(identifier)


@then("его статус равен {status}, исполнение равно {execution}, режим равен {mode}")
def study_status(context, status, execution, mode):
    node = context.empirical_node
    assert (node["status"], node["execution"], node["mode"]) == (status, execution, mode)


@then("перечень планируемых метрик равен {metrics}")
def planned_metrics(context, metrics):
    assert context.empirical_node["planned_metrics"] == json.loads(metrics)
    assert context.empirical_node["status"] == "план"
    assert context.empirical_node["execution"] == "not_run"


@when("прочитан документ {relative}")
def document(context, relative):
    context.empirical_document = (empirical.ROOT / relative).read_text(encoding="utf-8")


@then("документ содержит оговорку {text}")
def document_contract(context, text):
    assert text in context.empirical_document

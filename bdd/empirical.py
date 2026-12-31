"""Тонкие адаптеры к опубликованному стенду; исторические данные не изменяются."""

import json
import math
from pathlib import Path
from unittest.mock import patch

import adsl
import adsl_k
import adsl_k_text
import analyze
import evaluate
import evaluate_k
import full_glossary_run
import measure_compactness
import pandas as pd
from tasks import TASKS, Task
from tasks_k import TASKS_K

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiment"
ARS_WEIGHTS = (0.20, 0.30, 0.25, 0.15, 0.10)


def ars_score(components):
    """Эталонная арифметика обзорной формулы, не воспроизведение внешнего исследования."""
    if len(components) != len(ARS_WEIGHTS):
        raise ValueError("ARS имеет пять компонент")
    if any(not math.isfinite(value) or not 0 <= value <= 1 for value in components):
        raise ValueError("Компоненты ARS находятся в пределах от 0 до 1")
    return 100 * sum(weight * value for weight, value in zip(ARS_WEIGHTS, components, strict=True))


def wilson_interval(successes, count):
    return analyze.wilson(successes, count)


def mcnemar_probability(first, second):
    return analyze.mcnemar_exact(first, second)


def historical_summary(series):
    config = analyze.SERIES[series]
    return analyze.summarize(analyze.load(config["file"]), config["conditions"], config["pairs"])


def saved_sensitivity(variant):
    result = json.loads((EXPERIMENT / "results/sensitivity_k.json").read_text(encoding="utf-8"))
    return result if variant == "one" else result["both"]


def compactness_report(directory=EXPERIMENT):
    return measure_compactness.build_report(directory)


def reference_case(series, identifier, dataset):
    tasks = TASKS if series == 1 else TASKS_K
    directory = "reference_programs" if series == 1 else "reference_programs_k"
    task = next(task for task in tasks if task.id == identifier)
    program = json.loads((EXPERIMENT / directory / f"{identifier}.json").read_text(encoding="utf-8"))
    if isinstance(dataset, str):
        directory = EXPERIMENT / "data" / dataset
        dataset = tuple(pd.read_csv(directory / name) for name in ("accidents.csv", "population.csv"))
    return {"series": series, "task": task, "program": program, "data": dataset,
            "expected": task.reference(*dataset)[list(task.columns)].reset_index(drop=True)}


def check_program(program, series):
    return (adsl if series == 1 else adsl_k).check(program)


def execute_case(case, text=False):
    program = roundtrip_program(case["program"]) if text else case["program"]
    interpreter = adsl if case["series"] == 1 else adsl_k
    return interpreter.run(program, *case["data"])[list(case["task"].columns)]


def parse_text(source):
    return adsl_k_text.parse_program(source)


def roundtrip_program(program):
    return parse_text(adsl_k_text.format_program(program))


def check_text(source):
    return adsl_k.check(parse_text(source))


def run_text(source, accidents, population):
    return adsl_k.run(parse_text(source), accidents, population)


def small_dataset():
    """Входной пример; ожидаемые численные ответы находятся отдельно в feature."""
    fatal = adsl_k.FATAL
    rows = [
        ["A", 2022, 1, "X", fatal, 10, 2, 8],
        ["A", 2022, 6, "Y", "тяжёлое", 30, 0, 0],
        ["A", 2023, 1, "X", fatal, 20, 4, 6],
        ["A", 2023, 6, "Y", "тяжёлое", 20, 0, 10],
        ["B", 2022, 1, "X", "тяжёлое", 20, 0, 0],
        ["B", 2022, 6, "Y", "тяжёлое", 20, 0, 0],
        ["B", 2023, 1, "X", "тяжёлое", 10, 0, 0],
        ["B", 2023, 6, "Y", "тяжёлое", 30, 0, 0],
        ["C", 2023, 1, "X", fatal, 50, 10, 10],
    ]
    population = [["A", 2022, 1_000_000], ["A", 2023, 2_000_000],
                  ["B", 2022, 1_000_000], ["B", 2023, 1_000_000], ["D", 2023, 1_000_000]]
    return (pd.DataFrame(rows, columns=["region", "year", "month", "category", "severity", "accidents", "dead", "injured"]),
            pd.DataFrame(population, columns=["region", "year", "population"]))


def is_ghost(kind, message):
    return evaluate._ghost(kind, message)


def compare_tables(expected, actual, ordered=False, decimals=None):
    task = Task("oracle", "Проверка классификации", ("region", "v"), lambda acc, pop: expected,
                sort=ordered, decimals=decimals)
    return evaluate.compare(task, expected, actual)


def evaluate_artifact(series, kind, artifact, directory):
    task = TASKS[0] if series == 1 else TASKS_K[0]
    evaluator = evaluate.evaluate if series == 1 else evaluate_k.evaluate_k
    return evaluator(task, kind, artifact, directory)


def prepare_control(directory):
    # Даже регрессия CLI не должна разрешить вызов агента из BDD.
    with patch.object(full_glossary_run, "execute_series", side_effect=AssertionError("Запуск ИИ запрещён")):
        full_glossary_run.main(["--directory", str(directory)])


def verify_control(directory):
    return full_glossary_run.verify_series(directory)


def study_node(identifier):
    model = json.loads((ROOT / "specs/dissertation/model.json").read_text(encoding="utf-8"))
    return next(node for node in model["nodes"] if node["id"] == identifier)

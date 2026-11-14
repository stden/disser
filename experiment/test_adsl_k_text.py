"""Проверки самостоятельного текстового синтаксиса ADSL-K."""

import json
import math
from pathlib import Path
import subprocess
import sys

import pandas as pd
import pytest

import adsl_k
import adsl_k_text as language

HERE = Path(__file__).parent
REFERENCES = sorted((HERE / "reference_programs_k").glob("*.json"))



@pytest.mark.parametrize("path", REFERENCES, ids=lambda path: path.stem)
def test_reference_ast_roundtrip(path):
    program = json.loads(path.read_text(encoding="utf-8"))
    assert language.parse_program(language.format_program(program)) == program


@pytest.mark.parametrize("dataset", ["sample", "holdout"])
@pytest.mark.parametrize("path", REFERENCES, ids=lambda path: path.stem)
def test_reference_execution_is_unchanged(path, dataset):
    program = json.loads(path.read_text(encoding="utf-8"))
    data = HERE / "data" / dataset
    accidents = pd.read_csv(data / "accidents.csv")
    population = pd.read_csv(data / "population.csv")
    translated = language.parse_program(language.format_program(program))
    pd.testing.assert_frame_equal(
        adsl_k.run(translated, accidents, population),
        adsl_k.run(program, accidents, population),
    )


def test_independent_text_program_uses_knowledge_and_ordered_derivations():
    program = language.parse_program('''
# Предметное множество сохраняется в AST, а не раскрывается в числа.
a = filter accidents where year == 2023 and month in_set "summer"
g = group a by (region) aggregate dead = sum(dead), injured = sum(injured)
m = metric g severity column risk
d = derive m doubled = (risk * 2), adjusted = (doubled + 1)
output d (region, adjusted) sort (adjusted desc, region asc) limit 3
''')
    assert program["steps"][0] == {"filter": {
        "table": "accidents", "where": [
            {"col": "year", "op": "==", "value": 2023},
            {"col": "month", "op": "in_set", "value": "summer"},
        ], "as": "a",
    }}
    assert list(program["steps"][-1]["derive"]["cols"]) == ["doubled", "adjusted"]
    assert program["steps"][-1]["derive"]["cols"]["adjusted"] == {
        "op": "+", "args": [{"col": "doubled"}, 1],
    }
    assert adsl_k.check(program) == []


@pytest.mark.parametrize("optional", [False, True])
def test_absent_and_explicit_empty_optional_fields_remain_distinct(optional):
    group = {"table": "accidents", "agg": {"dead": ["sum", "dead"]}, "as": "g"}
    join = {"left": "g", "right": "population", "as": "j", "how": "cross"}
    window = {"fn": "sum", "col": "dead"}
    output = {"table": "w"}
    if optional:
        group["by"] = []
        join["on"] = []
        window.update(partition=[], order=[])
        output.update(columns=[], sort=[], limit=0)
    program = {"steps": [
        {"group": group}, {"join": join},
        {"window": {"table": "j", "cols": {"total": window}, "as": "w"}},
    ], "output": output}
    assert language.parse_program(language.format_program(program)) == program


def test_literals_quoted_names_and_nested_expressions_are_lossless():
    program = language.parse_program('''
a = filter accidents where category in ["A # and \\"B\\"", "строка\\nдва", null, true, -2.5, 1e-9]
b = derive a "сложное имя" = if((dead > 0), round((dead / 3), 2), -0.0), missing = NaN, infinite = -Infinity, label = "dead", copied = column("сложное имя")
s = select b (region, dead as renamed, column("label"))
output s
''')
    again = language.parse_program(language.format_program(program))
    assert math.isnan(again["steps"][1]["derive"]["cols"]["missing"])
    assert again["steps"][1]["derive"]["cols"]["infinite"] == -math.inf
    assert math.copysign(1, again["steps"][1]["derive"]["cols"]["сложное имя"]["args"][2]) == -1
    assert again["steps"][1]["derive"]["cols"]["copied"] == {"col": "сложное имя"}
    assert again["steps"][2]["select"]["columns"] == ["region", {"col": "dead", "as": "renamed"}, {"col": "label"}]
    assert json.dumps(again, ensure_ascii=False, sort_keys=True) == json.dumps(program, ensure_ascii=False, sort_keys=True)


@pytest.mark.parametrize("source", [
    "", "output accidents\noutput population", "output accidents\na = select accidents (year)",
    "a = python accidents\noutput a", "a = filter accidents where year = 2023\noutput a",
    "a = derive accidents x = __import__(\"os\")\noutput a",
    "a = derive accidents x = dead +\noutput a", "a = derive accidents x = (dead * injured\noutput a",
    "a = derive accidents x = 1, x = 2\noutput a", "output accidents sort (year sideways)",
    "output accidents limit 2 trailing", "output accidents (year,)" ,
    "a = filter accidents where year == {\"x\": 1}\noutput a",
])
def test_invalid_text_is_rejected_with_location(source):
    with pytest.raises(language.TextSyntaxError, match="строка"):
        language.parse_program(source)


@pytest.mark.parametrize("program", [
    {"steps": [], "output": {"table": "accidents"}, "unknown": 1},
    {"steps": [{"derive": {"table": "accidents", "cols": {"x": {"col": "dead", "extra": 1}}, "as": "d"}}], "output": {"table": "d"}},
])
def test_formatter_rejects_unrepresented_fields(program):
    with pytest.raises(ValueError):
        language.format_program(program)


def test_cli_json_text_check_run(tmp_path):
    script = HERE / "adsl_k_text.py"
    source = HERE / "reference_programs_k" / "E02.json"
    encoded = subprocess.run([sys.executable, str(script), "from-json", str(source)], capture_output=True, text=True)
    assert encoded.returncode == 0, encoded.stderr
    text_path = tmp_path / "program.adslk"
    text_path.write_text(encoded.stdout, encoding="utf-8")
    decoded = subprocess.run([sys.executable, str(script), "to-json", str(text_path)], capture_output=True, text=True)
    assert decoded.returncode == 0, decoded.stderr
    assert json.loads(decoded.stdout) == json.loads(source.read_text(encoding="utf-8"))
    checked = subprocess.run([sys.executable, str(script), "check", str(text_path)], capture_output=True, text=True)
    assert checked.returncode == 0, checked.stderr
    actual = subprocess.run([sys.executable, str(script), "run", str(text_path), str(HERE / "data" / "sample")], capture_output=True, text=True)
    assert actual.returncode == 0, actual.stderr
    expected = adsl_k.run(json.loads(source.read_text()), pd.read_csv(HERE / "data/sample/accidents.csv"), pd.read_csv(HERE / "data/sample/population.csv"))
    assert actual.stdout == expected.to_csv(index=False)


def test_cli_rejects_semantic_errors_without_traceback(tmp_path):
    source = tmp_path / "bad.adslk"
    source.write_text("output unknown\n", encoding="utf-8")
    result = subprocess.run([sys.executable, str(HERE / "adsl_k_text.py"), "check", str(source)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "не определена таблица" in result.stderr
    assert "Traceback" not in result.stderr


def test_infix_precedence_and_left_associativity_are_explicit_in_ast():
    program = language.parse_program("a = derive accidents x = dead + injured * 2, y = dead - injured - 1\noutput a\n")
    assert program["steps"][0]["derive"]["cols"] == {
        "x": {"op": "+", "args": [{"col": "dead"}, {"op": "*", "args": [{"col": "injured"}, 2]}]},
        "y": {"op": "-", "args": [{"op": "-", "args": [{"col": "dead"}, {"col": "injured"}]}, 1]},
    }
    assert language.parse_program(language.format_program(program)) == program


def test_zero_denominator_and_literal_nan_keep_missing_values():
    program = language.parse_program("a = derive accidents ratio = (dead / injured), missing = NaN\noutput a (ratio, missing)\n")
    accidents = pd.DataFrame({"dead": [0, 3], "injured": [0, 2]})
    actual = adsl_k.run(language.parse_program(language.format_program(program)), accidents, pd.DataFrame())
    pd.testing.assert_frame_equal(actual, pd.DataFrame({"ratio": [math.nan, 1.5], "missing": [math.nan, math.nan]}))


@pytest.mark.parametrize("limit", [None, -2])
def test_legacy_output_limits_preserve_existing_interpreter_semantics(limit):
    program = {"steps": [], "output": {"table": "accidents", "columns": ["dead"], "limit": limit}}
    translated = language.parse_program(language.format_program(program))
    assert translated == program
    accidents = pd.DataFrame({"dead": [1, 2, 3]})
    pd.testing.assert_frame_equal(adsl_k.run(translated, accidents, pd.DataFrame()), adsl_k.run(program, accidents, pd.DataFrame()))


def test_empty_window_mapping_preserves_the_existing_noop():
    program = {"steps": [{"window": {"table": "accidents", "cols": {}, "as": "w"}}], "output": {"table": "w"}}
    assert language.parse_program(language.format_program(program)) == program


@pytest.mark.parametrize("program", [
    {"steps": [["derive"]], "output": {"table": "accidents"}},
    {"steps": [{"derive": {"table": "accidents", "cols": [], "as": "d"}}], "output": {"table": "d"}},
    {"steps": [{"window": {"table": "accidents", "cols": [], "as": "w"}}], "output": {"table": "w"}},
    {"steps": [{"group": {"table": "accidents", "agg": [], "as": "g"}}], "output": {"table": "g"}},
])
def test_formatter_reports_malformed_mapping_nodes_as_value_errors(program):
    with pytest.raises(ValueError, match="AST"):
        language.format_program(program)

"""Учёт всех сохранённых артефактов при последующем перекодировании."""

import json
from pathlib import Path

import measure_compactness as module

from harness import lexical_tokens


HERE = Path(__file__).parent


def save_fixture(root, rows, artifacts):
    results = root / "results"
    results.mkdir()
    (results / "runs_k.jsonl").write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    (root / "reference_programs_k").mkdir()
    for run_id, name, text in artifacts:
        path = results / "artifacts_k" / run_id / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def test_measurement_includes_historical_failures_and_uses_existing_counter(tmp_path):
    program = {"steps": [], "output": {"table": "accidents"}}
    source = json.dumps(program, indent=2)
    rows = [
        {"run_id": "dsl", "condition": "K_C_dsl", "outcome": "wrong_values", "review_tokens": lexical_tokens(source)},
        {"run_id": "python", "condition": "K_A_none", "outcome": "wrong_rows"},
    ]
    save_fixture(tmp_path, rows, [("dsl", "program.json", source), ("python", "solution.py", "def solve(a, p):\n    return a\n")])
    report = module.build_report(tmp_path)
    assert report["conditions"]["K_C_dsl"]["records"] == 1
    assert report["conditions"]["K_C_dsl"]["encoded"] == 1
    assert report["conditions"]["K_C_dsl"]["original_median"] == lexical_tokens(source)
    record = next(row for row in report["artifacts"] if row["run_id"] == "dsl")
    assert record["historical_outcome"] == "wrong_values"
    assert record["compact_tokens"] == lexical_tokens(record["compact_text"])
    assert "post-hoc" in report["method"]


def test_missing_and_invalid_artifacts_remain_in_denominators(tmp_path):
    rows = [
        {"run_id": "missing", "condition": "K_C_dsl", "outcome": "error"},
        {"run_id": "invalid", "condition": "K_C_dsl", "outcome": "error"},
        {"run_id": "unknown_table", "condition": "K_C_dsl", "outcome": "error"},
        {"run_id": "invalid_python", "condition": "K_B_glossary", "outcome": "error"},
    ]
    invalid_ast = json.dumps({"steps": [], "output": {"table": "unknown"}})
    save_fixture(tmp_path, rows, [("invalid", "program.json", "{bad"), ("unknown_table", "program.json", invalid_ast), ("invalid_python", "solution.py", "def solve(:")])
    report = module.build_report(tmp_path)
    stats = report["conditions"]["K_C_dsl"]
    assert stats["records"] == 3
    assert stats["measured_originals"] == 2
    assert stats["encoded"] == 1
    assert stats["statuses"] == {"missing": 1, "invalid_json": 1, "encoded": 1}
    unknown = next(row for row in report["artifacts"] if row["run_id"] == "unknown_table")
    assert unknown["validation_errors"]
    assert report["conditions"]["K_B_glossary"]["measured_originals"] == 1
    assert report["conditions"]["K_B_glossary"]["statuses"] == {"invalid_python": 1}


def test_saved_dataset_report_contains_all_120_runs_and_10_references():
    report = module.build_report(HERE)
    assert len(report["artifacts"]) == 120
    assert len(report["references"]) == 10
    assert {name: stats["records"] for name, stats in report["conditions"].items()} == {
        "K_A_none": 40, "K_B_glossary": 40, "K_C_dsl": 40,
    }
    assert report["conditions"]["K_C_dsl"]["encoded"] == 40
    assert any(row["condition"] == "K_C_dsl" and row["historical_outcome"] != "pass" for row in report["artifacts"])
    assert module.render_markdown(report) == module.render_markdown(module.build_report(HERE))


def test_missing_references_are_reported_explicitly(tmp_path):
    save_fixture(tmp_path, [], [])
    report = module.build_report(tmp_path)
    assert report["reference_summary"]["records"] == 10
    assert report["reference_summary"]["statuses"] == {"missing": 10}


def test_malformed_ast_is_counted_without_aborting_report(tmp_path):
    programs = {
        "bad_step": {"steps": [["derive"]], "output": {"table": "accidents"}},
        "bad_cols": {"steps": [{"derive": {"table": "accidents", "cols": [], "as": "d"}}], "output": {"table": "d"}},
        "valid": {"steps": [], "output": {"table": "accidents"}},
    }
    rows = [{"run_id": name, "condition": "K_C_dsl", "outcome": "error"} for name in programs]
    artifacts = [(name, "program.json", json.dumps(program)) for name, program in programs.items()]
    save_fixture(tmp_path, rows, artifacts)
    report = module.build_report(tmp_path)
    stats = report["conditions"]["K_C_dsl"]
    assert stats["records"] == stats["measured_originals"] == 3
    assert stats["statuses"] == {"unrepresentable_ast": 2, "encoded": 1}
    assert stats["encoded"] == 1
    assert all("AST" in record["error"] for record in report["artifacts"] if record["status"] == "unrepresentable_ast")

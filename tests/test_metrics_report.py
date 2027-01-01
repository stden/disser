"""Тесты расширенных метрик и автоматического расчёта tools/metrics_report.py."""

import json
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import metrics_report  # noqa: E402
from tools.thesis_dsl import metrics as thesis_metrics  # noqa: E402


def test_extended_metrics_real_repository_values() -> None:
    data = metrics_report.build_metrics_report(ROOT)

    s2_dsl = data["operational"]["series2"]["K_C_dsl"]
    s2_none = data["operational"]["series2"]["K_A_none"]
    assert s2_dsl["pass_at_2_pct"] >= s2_dsl["pass_both_pct"]
    assert s2_dsl["consistency_gap_pp"] == round(s2_dsl["pass_at_2_pct"] - s2_dsl["pass_both_pct"], 1)
    assert sum(s2_dsl["outcome_counts"].values()) == s2_dsl["n"]
    assert set(s2_dsl["by_model"]) == {"haiku", "sonnet"}
    assert sum(item["n"] for item in s2_none["by_model"].values()) == s2_none["n"]

    eff = data["effect_sizes"]["s2_dsl_vs_none"]
    assert eff["risk_diff_pp"] == 75.0
    assert eff["relative_risk"] is not None and eff["relative_risk"] > 4.0
    assert eff["cohens_h"] > 1.5

    lex = data["lexical_efficiency"]
    assert lex["json_to_text_ratio"] > 4.0
    assert lex["ref_json_to_text_ratio"] > 4.0
    assert lex["python_to_text_ratio"] > 2.5
    assert lex["glossary_python_to_text_ratio"] > 2.5

    qual = data["quality"]
    assert qual["protected_artifacts"] == 41
    assert data["verification"]["mutations_total"] == 20
    assert data["verification"]["mutations_detected"] == 20
    assert qual["hypotheses_tested"] == 5
    assert qual["hypotheses_planned"] == 7
    assert qual["hypotheses_total"] == 12
    assert qual["pytest_files"] >= 1
    assert qual["pytest_functions"] >= 1
    assert qual["bdd_features"] >= 1
    assert qual["bdd_scenarios"] >= 1
    assert sum(qual["model_nodes_by_status"].values()) >= 1
    assert "environment" not in data["compactness"]


def test_metrics_edge_cases(tmp_path: Path) -> None:
    zero_base = thesis_metrics._pair_effect({"rate": 0.5}, {"rate": 0.0})
    assert zero_base["relative_risk"] is None
    assert zero_base["risk_diff_pp"] == 50.0

    zero_compact = {
        "conditions": {
            "K_C_dsl": {"original_median": 100.0, "compact_median": 0.0},
            "K_A_none": {"original_median": 50.0},
            "K_B_glossary": {"original_median": 60.0},
        },
        "reference_summary": {"original_median": 100.0, "compact_median": 0.0},
    }
    lex_zero = thesis_metrics._lexical_efficiency(zero_compact)
    assert lex_zero == {
        "json_to_text_ratio": 0.0,
        "ref_json_to_text_ratio": 0.0,
        "python_to_text_ratio": 0.0,
        "glossary_python_to_text_ratio": 0.0,
    }

    empty_qual = thesis_metrics._quality_metrics(tmp_path)
    assert empty_qual["pytest_files"] == 0
    assert empty_qual["bdd_features"] == 0
    assert empty_qual["protected_artifacts"] == 0
    assert empty_qual["hypotheses_total"] == 0
    assert empty_qual["model_nodes_by_status"] == {}

    empty_rows = [
        {"task": "E01", "model": "haiku", "outcome": "wrong_rows", "wall_s": 1.0, "cost_usd": 0.1},
        {"task": "E01", "model": "haiku", "outcome": "wrong_values", "wall_s": 2.0, "cost_usd": 0.2},
    ]
    cond = thesis_metrics._operational_condition(empty_rows)
    assert cond["cost_per_pass_usd"] == 0.0
    assert cond["pass_any"] == 0
    assert cond["by_model"]["haiku"]["cost_per_pass_usd"] == 0.0


def test_metrics_report_cli_and_markdown_rendering(tmp_path: Path, capsys) -> None:
    data = metrics_report.build_metrics_report(ROOT)
    data_zero_rr = json.loads(json.dumps(data))
    data_zero_rr["effect_sizes"]["s2_dsl_vs_none"]["relative_risk"] = None
    rendered = metrics_report.render_markdown(data_zero_rr)
    assert "# Сводка автоматически рассчитываемых метрик диссертации" in rendered
    assert "| Серия 2: `K_C_dsl` vs `K_A_none` | +75.0 | — |" in rendered
    assert "Коэффициент сжатия AST агента" in rendered
    assert "Мутационная проверка BDD" in rendered

    rc = metrics_report.main(["--format", "markdown"])
    assert rc == 0
    out_text = capsys.readouterr().out
    assert "Точность, воспроизводимость повторов" in out_text

    json_out = tmp_path / "nested" / "metrics.json"
    rc_json = metrics_report.main(["--format", "json", "--output", str(json_out)])
    assert rc_json == 0
    parsed = json.loads(json_out.read_text(encoding="utf-8"))
    assert parsed["total_runs"] == data["total_runs"]

    original_path = list(sys.path)
    filtered_path = [entry for entry in sys.path if entry != str(ROOT)]
    with (
        patch.object(sys, "path", filtered_path),
        patch.object(sys, "argv", ["metrics_report.py", "--format", "json"]),
    ):
        try:
            runpy.run_path(str(ROOT / "tools/metrics_report.py"), run_name="__main__")
        except SystemExit as exc:
            assert exc.code == 0
        else:  # pragma: no cover
            raise AssertionError("Expected SystemExit(0)")
    assert sys.path == original_path
    stdout_json = capsys.readouterr().out
    assert json.loads(stdout_json)["quality"]["hypotheses_total"] == 12

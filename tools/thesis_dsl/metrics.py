"""Чтение и расчёт исторических показателей без записи результатов."""

import importlib
import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .pilot import PILOT

EXPERIMENT_CODE = Path(__file__).resolve().parents[2] / "experiment"
CONFIDENCE_PERCENT = 95


def _analysis_modules():
    """Существующие скрипты импортируют соседей как модули верхнего уровня."""
    previous_path = sys.path.copy()
    try:
        sys.path.insert(0, str(EXPERIMENT_CODE))
        return importlib.import_module("analyze"), importlib.import_module("measure_compactness")
    finally:
        sys.path[:] = previous_path


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _summarize_series(rows: list[dict], config, summarize):
    return summarize(rows, config["conditions"], config["pairs"])


def _sign_pair(by_task: dict, first: str, second: str) -> dict:
    wins = losses = 0
    for entry in by_task.values():
        a = int(entry[first].split("/")[0])
        b = int(entry[second].split("/")[0])
        if a > b:
            wins += 1
        elif a < b:
            losses += 1
    n_diff = wins + losses
    ties = len(by_task) - n_diff
    k = min(wins, losses)
    p_sign = 1.0 if n_diff == 0 else min(1.0, 2 * sum(
        math.comb(n_diff, i) for i in range(k + 1)
    ) / (2 ** n_diff))
    return {"wins": wins, "losses": losses, "ties": ties, "n_tasks": len(by_task), "p_sign": p_sign}


def _series2_robustness(second: dict) -> dict:
    by_task = second["by_task"]
    p_raw = second["pairs"]["K_C_dsl vs K_B_glossary"]["p_mcnemar"]
    return {
        "bonferroni_dsl_vs_glossary_p": min(1.0, len(second["pairs"]) * p_raw),
        "sign_glossary_vs_none": _sign_pair(by_task, "K_B_glossary", "K_A_none"),
        "sign_dsl_vs_none": _sign_pair(by_task, "K_C_dsl", "K_A_none"),
        "sign_dsl_vs_glossary": _sign_pair(by_task, "K_C_dsl", "K_B_glossary"),
    }


def _operational_condition(rows: list[dict]) -> dict:
    passes = sum(row["outcome"] == "pass" for row in rows)
    walls = [row["wall_s"] for row in rows if row.get("wall_s") is not None]
    turns = [row["num_turns"] for row in rows if row.get("num_turns") is not None]
    costs = [row["cost_usd"] for row in rows if row.get("cost_usd") is not None]
    outs = [row["output_tokens"] for row in rows if row.get("output_tokens") is not None]
    total_cost = sum(costs)

    pairs: dict[tuple[str, str], list[bool]] = defaultdict(list)
    for row in rows:
        pairs[(row["task"], row["model"])].append(row["outcome"] == "pass")
    full_pairs = [outcomes for outcomes in pairs.values() if len(outcomes) == 2]
    pair_count = len(full_pairs)
    repeat_agree = sum(outcomes[0] == outcomes[1] for outcomes in full_pairs)
    pass_any = sum(outcomes[0] or outcomes[1] for outcomes in full_pairs)
    pass_at_2_pct = round(100.0 * pass_any / pair_count, 1) if pair_count else 0.0
    pass_both = sum(outcomes[0] and outcomes[1] for outcomes in full_pairs)
    pass_both_pct = round(100.0 * pass_both / pair_count, 1) if pair_count else 0.0
    outcome_counts = dict(sorted(Counter(row["outcome"] for row in rows).items()))

    model_rows: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        model_rows[row["model"]].append(row)
    by_model = {}
    for model_name, m_rows in sorted(model_rows.items()):
        m_n = len(m_rows)
        m_pass = sum(r["outcome"] == "pass" for r in m_rows)
        m_walls = [r["wall_s"] for r in m_rows if r.get("wall_s") is not None]
        m_cost = sum(r["cost_usd"] for r in m_rows if r.get("cost_usd") is not None)
        by_model[model_name] = {
            "n": m_n,
            "pass": m_pass,
            "rate_pct": round(100.0 * m_pass / m_n, 1),
            "median_wall_s": round(statistics.median(m_walls), 1) if m_walls else 0.0,
            "cost_per_pass_usd": round(m_cost / m_pass, 3) if m_pass else 0.0,
        }

    entry: dict = {
        "n": len(rows),
        "pass": passes,
        "median_wall_s": round(statistics.median(walls), 1) if walls else 0.0,
        "median_turns": round(statistics.median(turns), 1) if turns else 0.0,
        "median_cost_usd": round(statistics.median(costs), 3) if costs else 0.0,
        "total_cost_usd": round(total_cost, 2),
        "cost_per_pass_usd": round(total_cost / passes, 3) if passes else 0.0,
        "pair_count": pair_count,
        "repeat_agree": repeat_agree,
        "repeat_agreement_pct": round(100.0 * repeat_agree / pair_count, 1) if pair_count else 0.0,
        "pass_any": pass_any,
        "pass_at_2_pct": pass_at_2_pct,
        "pass_both": pass_both,
        "pass_both_pct": pass_both_pct,
        "consistency_gap_pp": round(pass_at_2_pct - pass_both_pct, 1),
        "wrong_rows": outcome_counts.get("wrong_rows", 0),
        "wrong_values": outcome_counts.get("wrong_values", 0),
        "outcome_counts": outcome_counts,
        "by_model": by_model,
    }
    if outs:
        entry["median_output_tokens"] = round(statistics.median(outs))
    return entry


def _operational_metrics(rows1: list[dict], conds1: list[str], rows2: list[dict], conds2: list[str]) -> dict:
    op1 = {cond: _operational_condition([r for r in rows1 if r["condition"] == cond]) for cond in conds1}
    op2 = {cond: _operational_condition([r for r in rows2 if r["condition"] == cond]) for cond in conds2}

    def _ratio(num: float, den: float, digits: int = 1) -> float:
        return round(num / den, digits) if den else 0.0

    ratios = {
        "s1_spec_vs_python_wall": _ratio(op1["B_spec"]["median_wall_s"], op1["A_python"]["median_wall_s"]),
        "s1_spec_vs_python_cost_per_pass": _ratio(
            op1["B_spec"]["cost_per_pass_usd"], op1["A_python"]["cost_per_pass_usd"], digits=2
        ),
        "s1_spec_vs_python_output_tokens": _ratio(
            op1["B_spec"].get("median_output_tokens", 0), op1["A_python"].get("median_output_tokens", 0)
        ),
        "s2_none_vs_dsl_cost_per_pass": _ratio(
            op2["K_A_none"]["cost_per_pass_usd"], op2["K_C_dsl"]["cost_per_pass_usd"]
        ),
        "s2_none_vs_glossary_cost_per_pass": _ratio(
            op2["K_A_none"]["cost_per_pass_usd"], op2["K_B_glossary"]["cost_per_pass_usd"]
        ),
    }
    return {"series1": op1, "series2": op2, "ratios": ratios}


def _pair_effect(a: dict, b: dict) -> dict:
    p_a, p_b = a["rate"], b["rate"]
    return {
        "risk_diff_pp": round(100.0 * (p_a - p_b), 1),
        "relative_risk": round(p_a / p_b, 2) if p_b > 0 else None,
        "cohens_h": round(2.0 * (math.asin(math.sqrt(p_a)) - math.asin(math.sqrt(p_b))), 2),
    }


def _effect_sizes(first: dict, second: dict) -> dict:
    c1 = first["by_condition"]
    c2 = second["by_condition"]
    return {
        "s1_dsl_vs_python": _pair_effect(c1["C_dsl"], c1["A_python"]),
        "s1_spec_vs_python": _pair_effect(c1["B_spec"], c1["A_python"]),
        "s2_dsl_vs_none": _pair_effect(c2["K_C_dsl"], c2["K_A_none"]),
        "s2_glossary_vs_none": _pair_effect(c2["K_B_glossary"], c2["K_A_none"]),
        "s2_dsl_vs_glossary": _pair_effect(c2["K_C_dsl"], c2["K_B_glossary"]),
    }


def _lexical_efficiency(compactness: dict) -> dict:
    dsl_orig = compactness["conditions"]["K_C_dsl"]["original_median"]
    dsl_comp = compactness["conditions"]["K_C_dsl"]["compact_median"]
    ref_orig = compactness["reference_summary"]["original_median"]
    ref_comp = compactness["reference_summary"]["compact_median"]
    py_none = compactness["conditions"]["K_A_none"]["original_median"]
    py_gloss = compactness["conditions"]["K_B_glossary"]["original_median"]

    def _safe_ratio(num: float, den: float) -> float:
        return round(num / den, 2) if den else 0.0

    return {
        "json_to_text_ratio": _safe_ratio(dsl_orig, dsl_comp),
        "ref_json_to_text_ratio": _safe_ratio(ref_orig, ref_comp),
        "python_to_text_ratio": _safe_ratio(py_none, dsl_comp),
        "glossary_python_to_text_ratio": _safe_ratio(py_gloss, dsl_comp),
    }


def _quality_metrics(root: Path) -> dict:
    tests_dir = root / "tests"
    test_files = sorted(tests_dir.glob("test_*.py")) if tests_dir.is_dir() else []
    pytest_functions = sum(
        len(re.findall(r"^def test_", path.read_text(encoding="utf-8"), re.M))
        for path in test_files
    )

    features_dir = root / "features"
    feature_files = sorted(features_dir.glob("*.feature")) if features_dir.is_dir() else []
    bdd_scenarios = sum(
        len(re.findall(r"^\s*(?:Сценарий|Структура сценария):", path.read_text(encoding="utf-8"), re.M))
        for path in feature_files
    )

    manifest_path = root / "docs" / "progress" / "defense-protected-2026-11-14.sha256"
    protected_artifacts = (
        sum(1 for line in manifest_path.read_text(encoding="utf-8").splitlines() if line.strip())
        if manifest_path.is_file()
        else 0
    )

    readme_path = root / "experiment" / "README.md"
    if readme_path.is_file():
        before, _, after = readme_path.read_text(encoding="utf-8").partition("## Программа дальнейших проверок")
        tested = set(re.findall(r"\bH(\d+)\b", before))
        planned = set(re.findall(r"\bH(\d+)\b", after)) - tested
    else:
        tested, planned = set(), set()

    model_path = root / "specs" / "dissertation" / "model.json"
    model = _read_json(model_path) if model_path.is_file() else {}
    status_counts = dict(sorted(Counter(node["status"] for node in model.get("nodes", ()) if "status" in node).items()))

    return {
        "pytest_files": len(test_files),
        "pytest_functions": pytest_functions,
        "bdd_features": len(feature_files),
        "bdd_scenarios": bdd_scenarios,
        "protected_artifacts": protected_artifacts,
        "hypotheses_tested": len(tested),
        "hypotheses_planned": len(planned),
        "hypotheses_total": len(tested | planned),
        "model_nodes_by_status": status_counts,
    }


def _pilot_metrics() -> dict:
    return {metric.key: metric.count for metric in PILOT.metrics}


def _verification_metrics(root: Path) -> dict:
    lean_dir = root / "lean" / "Disser"
    lean_files = sorted(lean_dir.rglob("*.lean")) if lean_dir.is_dir() else []
    lean_lines = 0
    lean_theorems = 0
    lean_guards = 0
    for path in lean_files:
        text = path.read_text(encoding="utf-8")
        lean_lines += len(text.splitlines())
        lean_theorems += len(re.findall(r"^(?:theorem|lemma)\s+", text, re.M))
        lean_guards += len(re.findall(r"^#guard\b", text, re.M))
    audit_path = lean_dir / "AxiomAudit.lean"
    lean_audited = len(re.findall(r"^#print axioms\b", audit_path.read_text(encoding="utf-8"), re.M)) if audit_path.is_file() else 0

    cov_path = root / "bdd" / "coverage.json"
    bdd_items = len(_read_json(cov_path)) if cov_path.is_file() else 0

    mut_path = root / "bdd" / "mutation-report.json"
    mut = _read_json(mut_path) if mut_path.is_file() else {}

    model_path = root / "specs" / "dissertation" / "model.json"
    model = _read_json(model_path) if model_path.is_file() else {}
    return {
        "lean_modules": len(lean_files),
        "lean_lines": lean_lines,
        "lean_theorems": lean_theorems,
        "lean_guards": lean_guards,
        "lean_audited": lean_audited,
        "bdd_items": bdd_items,
        "mutations_detected": mut.get("detected", 0),
        "mutations_total": mut.get("total", 0),
        "model_nodes": len(model.get("nodes", ())),
        "model_metrics": len(model.get("metrics", ())),
    }


def load_metrics(root: Path) -> dict:
    """Пересчитать исторические журналы и перекодировать сохранённые AST в памяти."""
    root = Path(root)
    analyze, compactness = _analysis_modules()
    experiment = root / "experiment"
    rows1 = _read_jsonl(experiment / "results" / analyze.SERIES[1]["file"])
    rows2 = _read_jsonl(experiment / "results" / analyze.SERIES[2]["file"])
    first = _summarize_series(rows1, analyze.SERIES[1], analyze.summarize)
    second = _summarize_series(rows2, analyze.SERIES[2], analyze.summarize)
    compactness_report = {
        key: value
        for key, value in compactness.build_report(experiment).items()
        if key != "environment"
    }
    return {
        "confidence_pct": CONFIDENCE_PERCENT,
        "total_runs": first["n_runs"] + second["n_runs"],
        "series1": first,
        "series2": second,
        "series2_robustness": _series2_robustness(second),
        "effect_sizes": _effect_sizes(first, second),
        "operational": _operational_metrics(
            rows1, analyze.SERIES[1]["conditions"], rows2, analyze.SERIES[2]["conditions"]
        ),
        "lexical_efficiency": _lexical_efficiency(compactness_report),
        "pilot": _pilot_metrics(),
        "verification": _verification_metrics(root),
        "quality": _quality_metrics(root),
        "compactness": compactness_report,
        "sensitivity": _read_json(experiment / "results" / "sensitivity_k.json"),
        "stats": _read_json(root / "typst" / "stats.json"),
    }

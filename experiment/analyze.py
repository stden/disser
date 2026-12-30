#!/usr/bin/env python3
"""Анализ результатов эксперимента по плану из README.md.

Выход: results/summary.json, results/summary.md и копия сводки для схем диссертации
(typst/figures/exp_summary.json).
"""

from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
RESULTS = HERE / "results"
FIG_DATA = HERE.parent / "typst" / "figures" / "exp_summary.json"
SERIES = {
    1: {"file": "runs.jsonl", "conditions": ("A_python", "B_spec", "C_dsl"),
        "pairs": (("C_dsl", "A_python"), ("C_dsl", "B_spec"), ("B_spec", "A_python"))},
    2: {"file": "runs_k.jsonl", "conditions": ("K_A_none", "K_B_glossary", "K_C_dsl"),
        "pairs": (("K_B_glossary", "K_A_none"), ("K_C_dsl", "K_A_none"), ("K_C_dsl", "K_B_glossary"))},
}
CONDITIONS = SERIES[1]["conditions"]
OUTCOMES = ("pass", "wrong_values", "wrong_rows", "wrong_columns", "ghost_ref", "crash", "invalid", "no_artifact")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def mcnemar_exact(b: int, c: int) -> float:
    """Двусторонний точный критерий Мак-Немара по числу расхождений b (только X верно) и c (только Y верно)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def load(name: str) -> list[dict]:
    return [json.loads(ln) for ln in (RESULTS / name).read_text(encoding="utf-8").splitlines() if ln.strip()]


def summarize(runs: list[dict], conditions=CONDITIONS, pairs=SERIES[1]["pairs"]) -> dict:
    out: dict = {"n_runs": len(runs), "by_condition": {}, "by_condition_model": {}, "pairs": {}, "by_task": {}}
    groups = defaultdict(list)
    for r in runs:
        groups[r["condition"]].append(r)
        groups[(r["condition"], r["model"])].append(r)
    for key, rs in groups.items():
        k = sum(r["outcome"] == "pass" for r in rs)
        lo, hi = wilson(k, len(rs))
        rec = {
            "n": len(rs), "pass": k, "rate": k / len(rs), "ci": [lo, hi],
            "outcomes": {o: c for o, c in Counter(r["outcome"] for r in rs).items()},
            "ghost_ref": sum(r["outcome"] == "ghost_ref" for r in rs),
            "review_tokens_median": median(r["review_tokens"] for r in rs),
            "review_lines_median": median(r["review_lines"] for r in rs),
            "cost_median": median(r["cost_usd"] or 0 for r in rs),
            "cost_total": sum(r["cost_usd"] or 0 for r in rs),
            "turns_median": median(r["num_turns"] or 0 for r in rs),
        }
        if isinstance(key, tuple):
            out["by_condition_model"][f"{key[0]}|{key[1]}"] = rec
        else:
            out["by_condition"][key] = rec
    index = {(r["task"], r["model"], r["rep"], r["condition"]): r["outcome"] == "pass" for r in runs}
    units = {(t, m, rep) for (t, m, rep, _c) in index}
    for x, y in pairs:
        b = c = n = 0
        for u in units:
            if (*u, x) in index and (*u, y) in index:
                n += 1
                b += index[(*u, x)] and not index[(*u, y)]
                c += index[(*u, y)] and not index[(*u, x)]
        out["pairs"][f"{x} vs {y}"] = {"n_pairs": n, "only_first": b, "only_second": c, "p_mcnemar": mcnemar_exact(b, c)}
    for t in sorted({r["task"] for r in runs}):
        out["by_task"][t] = {c: f"{sum(r['outcome'] == 'pass' for r in runs if r['task'] == t and r['condition'] == c)}/"
                                f"{sum(1 for r in runs if r['task'] == t and r['condition'] == c)}" for c in conditions}
    out["conditions"] = list(conditions)
    return out


def to_markdown(s: dict) -> str:
    conds = s["conditions"]
    lines = [f"# Сводка эксперимента ({s['n_runs']} прогонов)", "",
             "| Условие | Модель | n | Решено | Доля, % | 95 % ДИ | ghost_ref | Лексемы (медиана) | Стоимость, $ (медиана) | Ходы (медиана) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for key, r in sorted(s["by_condition_model"].items()):
        cond, model = key.split("|")
        lines.append(f"| {cond} | {model} | {r['n']} | {r['pass']} | {100 * r['pass'] / r['n']:.1f} | {r['ci'][0]:.2f}–{r['ci'][1]:.2f} | "
                     f"{r['ghost_ref']} | {r['review_tokens_median']:.0f} | {r['cost_median']:.3f} | {r['turns_median']:.0f} |")
    for cond, r in s["by_condition"].items():
        lines.append(f"| **{cond}** | все | {r['n']} | {r['pass']} | {100 * r['pass'] / r['n']:.1f} | {r['ci'][0]:.2f}–{r['ci'][1]:.2f} | "
                     f"{r['ghost_ref']} | {r['review_tokens_median']:.0f} | {r['cost_median']:.3f} | {r['turns_median']:.0f} |")
    lines += ["", "## Парные сравнения (точный критерий Мак-Немара)", ""]
    for k, p in s["pairs"].items():
        lines.append(f"- {k}: пар {p['n_pairs']}, верно только в первом {p['only_first']}, только во втором {p['only_second']}, p = {p['p_mcnemar']:.3f}")
    lines += ["", "## Исходы по условиям", ""]
    for cond, r in s["by_condition"].items():
        lines.append(f"- {cond}: " + ", ".join(f"{o} {r['outcomes'].get(o, 0)}" for o in OUTCOMES if r["outcomes"].get(o)))
    lines += ["", "## По задачам (решено / прогонов)", "", "| Задача | " + " | ".join(conds) + " |", "|---|---|---|---|"]
    for t, row in s["by_task"].items():
        lines.append(f"| {t} | " + " | ".join(row[c] for c in conds) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--series", type=int, default=1, choices=(1, 2))
    n = ap.parse_args().series
    cfg = SERIES[n]
    s = summarize(load(cfg["file"]), cfg["conditions"], cfg["pairs"])
    suffix = "" if n == 1 else "_k"
    (RESULTS / f"summary{suffix}.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (RESULTS / f"summary{suffix}.md").write_text(to_markdown(s), encoding="utf-8")
    FIG_DATA.with_name(f"exp_summary{suffix}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    print(to_markdown(s))


if __name__ == "__main__":
    main()

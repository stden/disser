#!/usr/bin/env python3
"""Анализ чувствительности серии 2 к неоднозначности «регион без записей о ДТП».

После прогона выяснилось, что README данных («сочетания без ДТП в таблице отсутствуют»)
допускает вторую трактовку: регион с данными о населении, но без единой записи о ДТП,
можно считать регионом с нулём ДТП и включать в результат. Эталон основного анализа
такие регионы исключает. Здесь каждое сохранённое решение повторно исполняется на скрытых
данных и засчитывается, если совпадает с эталоном при *любой* из двух трактовок.
Основной (предрегистрированный) результат не меняется; это дополнительный анализ.

При повторном разборе неудач (2026-10-03) найдено второе незаписанное соглашение: если показатель
равен нулю в оба сравниваемых года, изменение не определено; эталон сохраняет такой регион
с пустым значением, а решение может его исключить. Поэтому сводка содержит два варианта:
by_condition/pairs — с первой неоднозначностью (как в основном тексте раздела 4.4),
both — с обеими.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import tasks_k
from analyze import mcnemar_exact, wilson
from evaluate import HOLDOUT, compare, execute
from evaluate_k import _RUNNER_K, HERE
from tasks import Task

RES = HERE / "results"


def _per_pop_zero(acc, pop, year, num, months=None):
    """Вторая трактовка: отсутствие записей о ДТП означает ноль."""
    a = acc[acc.year == year]
    if months:
        a = a[a.month.isin(months)]
    g = a.groupby("region", as_index=False)[num].sum()
    p = pop[(pop.year == year) & (pop.population > 0)][["region", "population"]]
    m = p.merge(g, on="region", how="left").fillna({num: 0})
    m["value"] = m[num] / m.population * 100_000
    return m


def alt_reference(task_id: str, acc, pop):
    orig = tasks_k._per_pop
    tasks_k._per_pop = _per_pop_zero
    try:
        return next(t for t in tasks_k.TASKS_K if t.id == task_id).reference(acc, pop)
    finally:
        tasks_k._per_pop = orig


def without_undefined_change(ref: pd.DataFrame) -> pd.DataFrame:
    """Вторая трактовка: регион с неопределённым изменением (0 → 0) в результат не входит."""
    return ref.dropna(subset=["change_pct"]) if "change_pct" in ref.columns else ref


def run_artifact(cond: str, folder: Path, workdir: Path) -> pd.DataFrame | None:
    import subprocess
    import sys
    if cond == "K_C_dsl":
        art = folder / "program.json"
        if not art.exists():
            return None
        out = workdir / "_r.csv"
        proc = subprocess.run([sys.executable, "-c", _RUNNER_K, str(art), str(HOLDOUT), str(out), str(HERE)],
                              capture_output=True, text=True, timeout=120)
        ok = proc.stdout.strip() and json.loads(proc.stdout.strip().splitlines()[-1]).get("ok")
        return pd.read_csv(out) if ok else None
    art = folder / "solution.py"
    if not art.exists():
        return None
    df, info = execute("python", art, workdir)
    return df


def summarize(runs: list[dict], lenient: dict[str, bool]) -> dict:
    """Доли решённых по условиям и парные сравнения (точный критерий Мак-Немара)."""
    out: dict[str, dict[str, Any]] = {"by_condition": {}, "pairs": {}}
    for c in ("K_A_none", "K_B_glossary", "K_C_dsl"):
        rs = [r for r in runs if r["condition"] == c]
        k = sum(lenient[r["run_id"]] for r in rs)
        out["by_condition"][c] = {"n": len(rs), "pass": k, "rate": k / len(rs), "ci": wilson(k, len(rs))}
    idx = {(r["task"], r["model"], r["rep"], r["condition"]): lenient[r["run_id"]] for r in runs}
    units = {(t, m, rep) for (t, m, rep, _c) in idx}
    for x, y in (("K_B_glossary", "K_A_none"), ("K_C_dsl", "K_A_none"), ("K_C_dsl", "K_B_glossary")):
        only_x = sum(idx[(*u, x)] and not idx[(*u, y)] for u in units)
        only_y = sum(idx[(*u, y)] and not idx[(*u, x)] for u in units)
        out["pairs"][f"{x} vs {y}"] = {"only_first": only_x, "only_second": only_y, "p_mcnemar": mcnemar_exact(only_x, only_y)}
    return out


def main() -> None:
    acc, pop = pd.read_csv(HOLDOUT / "accidents.csv"), pd.read_csv(HOLDOUT / "population.csv")
    tasks = {t.id: t for t in tasks_k.TASKS_K}
    runs = [json.loads(line) for line in (RES / "runs_k.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    workdir = RES / "_sens_tmp"
    workdir.mkdir(exist_ok=True)
    first, both = {}, {}
    for r in runs:
        t: Task = tasks[r["task"]]
        got = run_artifact(r["condition"], RES / "artifacts_k" / r["run_id"], workdir)
        refs = [t.reference(acc, pop), alt_reference(t.id, acc, pop)]
        def passes(refs_list: list[pd.DataFrame], *, _t: Task = t, _got: pd.DataFrame | None = got) -> bool:
            return _got is not None and any(compare(_t, ref, _got) == "pass" for ref in refs_list)
        first[r["run_id"]] = passes(refs)
        both[r["run_id"]] = passes(refs + [without_undefined_change(ref) for ref in refs])
    out = summarize(runs, first)
    out["both"] = summarize(runs, both)
    (RES / "sensitivity_k.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

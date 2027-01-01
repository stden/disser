"""Проверка решения агента на скрытых данных (holdout) и классификация исходов.

Исходы:
- ``pass``           — результат совпал с эталоном;
- ``no_artifact``    — агент не создал требуемый файл;
- ``invalid``        — программа ADSL не прошла валидатор на скрытых данных;
- ``ghost_ref``      — обращение к несуществующему столбцу/таблице (KeyError и аналоги);
- ``crash``          — иное исключение при исполнении;
- ``wrong_columns``  — нет требуемых выходных столбцов;
- ``wrong_rows``     — не совпало число строк;
- ``wrong_values``   — не совпали значения или порядок строк.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tasks import Task

HERE = Path(__file__).parent
HOLDOUT = HERE / "data" / "holdout"

# Исполнение кода агента — в отдельном процессе с ограничением времени.
_RUNNER = r"""
import importlib.util, json, sys, traceback
import pandas as pd
kind, artifact, data, out = sys.argv[1:5]
acc = pd.read_csv(f"{data}/accidents.csv"); pop = pd.read_csv(f"{data}/population.csv")
try:
    if kind == "python":
        spec = importlib.util.spec_from_file_location("solution", artifact)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        df = mod.solve(acc, pop)
    else:
        sys.path.insert(0, sys.argv[5])
        import adsl
        df = adsl.run(json.load(open(artifact, encoding="utf-8")), acc, pop)
    pd.DataFrame(df).to_csv(out, index=False)
    print(json.dumps({"ok": True}))
except Exception as e:
    name = type(e).__name__
    print(json.dumps({"ok": False, "type": name, "msg": str(e)[:500]}))
"""


def _ghost(err_type: str, msg: str) -> bool:
    return err_type in {"KeyError", "AttributeError"} or "not in index" in msg or "не существует" in msg or "не определена" in msg


def execute(kind: str, artifact: Path, workdir: Path) -> tuple[pd.DataFrame | None, dict]:
    out = workdir / "_holdout_result.csv"
    try:
        proc = subprocess.run([sys.executable, "-c", _RUNNER, kind, str(artifact), str(HOLDOUT), str(out), str(HERE)],
                              capture_output=True, text=True, timeout=120)
        info = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else {"ok": False, "type": "NoOutput", "msg": proc.stderr[-500:]}
    except subprocess.TimeoutExpired:
        return None, {"ok": False, "type": "Timeout", "msg": "превышено время исполнения"}
    if not info.get("ok"):
        return None, info
    return pd.read_csv(out), info


def compare(task: Task, ref: pd.DataFrame, got: pd.DataFrame) -> str:
    cols = list(task.columns)
    if any(c not in got.columns for c in cols):
        return "wrong_columns"
    ref, got = ref[cols].reset_index(drop=True), got[cols].reset_index(drop=True)
    if len(ref) != len(got):
        return "wrong_rows"
    if not task.sort:
        ref = ref.sort_values(cols, kind="mergesort").reset_index(drop=True)
        got = got.sort_values(cols, kind="mergesort").reset_index(drop=True)
    tol = 10 ** -task.decimals * 1.0001 if task.decimals is not None else 1e-6
    for c in cols:
        r, g = ref[c], got[c]
        if pd.api.types.is_numeric_dtype(r):
            g = pd.to_numeric(g, errors="coerce")
            ok = np.isclose(r.astype(float), g.astype(float), rtol=1e-9, atol=tol, equal_nan=True)
            if not ok.all():
                return "wrong_values"
        elif not (r.astype(str).values == g.astype(str).values).all():
            return "wrong_values"
    return "pass"


def evaluate(task: Task, kind: str, artifact: Path, workdir: Path) -> dict:
    """Оценить артефакт ('python' — solution.py, 'dsl' — program.json) на скрытых данных."""
    if not artifact.exists():
        return {"outcome": "no_artifact"}
    if kind == "dsl":
        sys.path.insert(0, str(HERE))
        import adsl
        try:
            errors = adsl.check(json.loads(artifact.read_text(encoding="utf-8")))
        except json.JSONDecodeError as e:
            return {"outcome": "invalid", "detail": f"JSON: {e}"}
        if errors:
            return {"outcome": "ghost_ref" if any(_ghost("", m) for m in errors) else "invalid", "detail": errors[:3]}
    got, info = execute(kind, artifact, workdir)
    if got is None:
        return {"outcome": "ghost_ref" if _ghost(info.get("type", ""), info.get("msg", "")) else "crash",
                "detail": f"{info.get('type')}: {info.get('msg')}"}
    acc, pop = pd.read_csv(HOLDOUT / "accidents.csv"), pd.read_csv(HOLDOUT / "population.csv")
    return {"outcome": compare(task, task.reference(acc, pop), got)}

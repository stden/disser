"""Проверка решений второй серии: как ``evaluate``, но программы исполняет ADSL-K."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

import adsl_k
from evaluate import HERE, HOLDOUT, _ghost, compare
from tasks import Task

_RUNNER_K = r"""
import json, sys
import pandas as pd
artifact, data, out, here = sys.argv[1:5]
sys.path.insert(0, here)
import adsl_k
acc = pd.read_csv(f"{data}/accidents.csv"); pop = pd.read_csv(f"{data}/population.csv")
try:
    adsl_k.run(json.load(open(artifact, encoding="utf-8")), acc, pop).to_csv(out, index=False)
    print(json.dumps({"ok": True}))
except Exception as e:
    print(json.dumps({"ok": False, "type": type(e).__name__, "msg": str(e)[:500]}))
"""


def evaluate_k(task: Task, kind: str, artifact: Path, workdir: Path) -> dict:
    if kind == "python":
        from evaluate import evaluate
        return evaluate(task, "python", artifact, workdir)
    if not artifact.exists():
        return {"outcome": "no_artifact"}
    try:
        errors = adsl_k.check(json.loads(artifact.read_text(encoding="utf-8")))
    except json.JSONDecodeError as e:
        return {"outcome": "invalid", "detail": f"JSON: {e}"}
    if errors:
        return {"outcome": "ghost_ref" if any(_ghost("", m) for m in errors) else "invalid", "detail": errors[:3]}
    out = workdir / "_holdout_result.csv"
    try:
        proc = subprocess.run([sys.executable, "-c", _RUNNER_K, str(artifact), str(HOLDOUT), str(out), str(HERE)],
                              capture_output=True, text=True, timeout=120)
        info = json.loads(proc.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, IndexError, json.JSONDecodeError):
        return {"outcome": "crash", "detail": "runner failed"}
    if not info.get("ok"):
        return {"outcome": "ghost_ref" if _ghost(info.get("type", ""), info.get("msg", "")) else "crash",
                "detail": f"{info.get('type')}: {info.get('msg')}"}
    acc, pop = pd.read_csv(HOLDOUT / "accidents.csv"), pd.read_csv(HOLDOUT / "population.csv")
    return {"outcome": compare(task, task.reference(acc, pop), pd.read_csv(out))}

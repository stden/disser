#!/usr/bin/env python3
"""Стенд второй серии: где находится предметное знание эксперта.

Условия (одинаковая краткая формулировка задачи):
- ``K_A_none``     — знания нет: агент пишет Python, опираясь только на формулировку;
- ``K_B_glossary`` — знание в тексте: агент получает глоссарий GLOSSARY.md и пишет Python;
- ``K_C_dsl``      — знание в языке: агент пишет программу на ADSL-K (ADSL_K.md), где те же
  определения встроены в конструкции языка и применяются валидатором и интерпретатором.

    python3 harness_k.py run [--jobs 6] [--models haiku,sonnet] [--reps 2]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evaluate_k import evaluate_k
from harness import (
    MAX_TURNS,
    MODELS,
    PREAMBLE,
    README,
    TIMEOUT_S,
    TOOLS,
    lexical_tokens,
)
from tasks_k import TASKS_K

HERE = Path(__file__).parent
RESULTS = HERE / "results" / "runs_k.jsonl"
RUNS_DIR = HERE / "results" / "artifacts_k"
CONDITIONS = ("K_A_none", "K_B_glossary", "K_C_dsl")
LOCK = threading.Lock()

CONDITION_TEXT = {
    "K_A_none": "Реализуй решение в файле solution.py: функция solve(accidents, population), принимающая два "
                "pandas.DataFrame и возвращающая pandas.DataFrame с результатом. Проверяй решение запуском python3 "
                "на образце данных. Когда решение готово, заверши работу.",
    "K_B_glossary": "Определения эксперта, которым должно следовать решение, приведены в глоссарии GLOSSARY.md. "
                    "Реализуй решение в файле solution.py: функция solve(accidents, population), принимающая два "
                    "pandas.DataFrame и возвращающая pandas.DataFrame с результатом. Проверяй решение запуском python3 "
                    "на образце данных. Когда решение готово, заверши работу.",
    "K_C_dsl": "Реши задачу программой на языке ADSL-K (описание, включая определения эксперта, — ADSL_K.md) в файле "
               "program.json. Писать решение на Python нельзя: результатом считается только program.json. Проверяй "
               "программу командой python3 adsl_k.py check program.json и исполняй её командой "
               "python3 adsl_k.py run program.json на образце данных. Когда решение готово, заверши работу.",
}
ARTIFACT = {"K_A_none": "solution.py", "K_B_glossary": "solution.py", "K_C_dsl": "program.json"}


def prepare(workdir: Path, condition: str) -> None:
    for f in ("accidents.csv", "population.csv"):
        shutil.copy(HERE / "data" / "sample" / f, workdir / f)
    (workdir / "README.md").write_text(README, encoding="utf-8")
    if condition == "K_B_glossary":
        shutil.copy(HERE / "GLOSSARY.md", workdir / "GLOSSARY.md")
    if condition == "K_C_dsl":
        for f in ("adsl.py", "adsl_check.py", "adsl_run.py", "adsl_k.py", "ADSL_K.md"):
            shutil.copy(HERE / f, workdir / f)


def run_one(task, condition: str, model: str, rep: int) -> dict:
    run_id = f"{task.id}-{condition}-{model}-{rep}"
    with tempfile.TemporaryDirectory(prefix="adslk-exp-") as tmp:
        workdir = Path(tmp)
        prepare(workdir, condition)
        prompt = PREAMBLE.format(text=task.text, cols=", ".join(task.columns)) + CONDITION_TEXT[condition]
        cmd = ["claude", "-p", prompt, "--model", MODELS[model], "--output-format", "json",
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               "--max-turns", str(MAX_TURNS), "--allowedTools", TOOLS]
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=TIMEOUT_S, stdin=subprocess.DEVNULL)
            meta = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"is_error": True}
        except subprocess.TimeoutExpired:
            meta = {"is_error": True, "result": "timeout"}
        artifact = workdir / ARTIFACT[condition]
        ev = evaluate_k(task, "dsl" if condition == "K_C_dsl" else "python", artifact, workdir)
        text = artifact.read_text(encoding="utf-8", errors="replace") if artifact.exists() else ""
        keep = RUNS_DIR / run_id
        keep.mkdir(parents=True, exist_ok=True)
        if text:
            (keep / ARTIFACT[condition]).write_text(text, encoding="utf-8")
        return {
            "run_id": run_id, "task": task.id, "condition": condition, "model": model, "rep": rep, **ev,
            "review_tokens": lexical_tokens(text), "review_lines": sum(1 for ln in text.splitlines() if ln.strip()),
            "cost_usd": meta.get("total_cost_usd"), "num_turns": meta.get("num_turns"),
            "agent_error": bool(meta.get("is_error")), "subtype": meta.get("subtype"),
            "wall_s": round(time.time() - t0, 1),
        }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--models", default="haiku,sonnet")
    ap.add_argument("--reps", type=int, default=2)
    args = ap.parse_args()
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if RESULTS.exists():
        done = {json.loads(ln)["run_id"] for ln in RESULTS.read_text(encoding="utf-8").splitlines() if ln.strip()}
    plan = [(t, c, m, r) for r in range(1, args.reps + 1) for m in args.models.split(",") for t in TASKS_K for c in CONDITIONS
            if f"{t.id}-{c}-{m}-{r}" not in done]
    print(f"к выполнению: {len(plan)} прогонов", flush=True)

    def work(p):
        rec = run_one(*p)
        with LOCK, RESULTS.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{rec['run_id']}: {rec['outcome']} cost={rec['cost_usd']}", flush=True)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(work, plan))


if __name__ == "__main__":
    main()

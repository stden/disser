#!/usr/bin/env python3
"""Стенд эксперимента: агент Claude Code решает задачи эксперта в трёх условиях.

Условия (одинаковая формулировка задачи, различается целевой артефакт и средство проверки):
- ``A_python`` — агент сразу пишет решение на Python (solution.py);
- ``B_spec``   — агент сначала пишет спецификацию в Markdown (EARS + интерфейс), затем Python;
- ``C_dsl``    — агент пишет программу на ADSL (program.json) с валидатором и интерпретатором.

Каждый прогон — отдельный каталог с образцом данных; агент запускается без
пользовательских настроек (``--setting-sources project``), с инструментами,
ограниченными каталогом и командами python3. Результат проверяется на скрытых
данных (``evaluate.py``). Прогоны идемпотентны: готовые записи в results/runs.jsonl
пропускаются.

    python3 harness.py run [--jobs 6] [--models haiku,sonnet] [--reps 2] [--tasks T01,T02]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evaluate import evaluate
from tasks import TASKS

HERE = Path(__file__).parent
RESULTS = HERE / "results" / "runs.jsonl"
RUNS_DIR = HERE / "results" / "artifacts"
MODELS = {"haiku": "claude-haiku-4-5-20251001", "sonnet": "claude-sonnet-5-5"}
CONDITIONS = ("A_python", "B_spec", "C_dsl")
TOOLS = "Read,Write,Edit,Glob,Grep,Bash(python3:*),Bash(ls:*),Bash(head:*),Bash(cat:*)"
MAX_TURNS = 30
TIMEOUT_S = 900
LOCK = threading.Lock()

README = """# Данные

accidents.csv — ДТП, одна строка на сочетание «регион — год — месяц — категория — степень тяжести»:
region (регион), year (год), month (месяц 1–12), category (категория ДТП), severity (степень тяжести:
«лёгкий вред», «тяжёлый вред», «со смертельным исходом»), accidents (число ДТП), dead (погибло),
injured (ранено). Сочетания без ДТП в таблице отсутствуют.

population.csv — население: region, year, population. По некоторым регионам за отдельные годы
данных о населении может не быть.
"""

PREAMBLE = """Ты — ИИ-ассистент программиста и реализуешь расчёт по заданию эксперта-аналитика ДТП.
В текущем каталоге — образец данных (accidents.csv, population.csv), их схема описана в README.md.
Готовое решение будет проверено автоматически на других данных той же схемы (другие регионы и годы),
поэтому не подгоняй ответ под образец и не зашивай конкретные значения. Работай только в текущем каталоге.

Задание эксперта:
«{text}»

Требуемые выходные столбцы (именно с такими именами): {cols}.

"""

CONDITION_TEXT = {
    "A_python": "Реализуй решение в файле solution.py: функция solve(accidents, population), принимающая два "
                "pandas.DataFrame и возвращающая pandas.DataFrame с результатом. Проверяй решение запуском python3 "
                "на образце данных. Когда решение готово, заверши работу.",
    "B_spec": "Работай в два шага. Шаг 1: составь спецификацию spec.md — требования в нотации EARS (WHEN … THE SYSTEM "
              "SHALL …; IF … THEN THE SYSTEM SHALL …), включая обработку пропусков и граничных случаев, и интерфейс "
              "(входы, выходные столбцы, порядок строк, округление). Шаг 2: реализуй solution.py строго по spec.md — "
              "функция solve(accidents, population), принимающая два pandas.DataFrame и возвращающая pandas.DataFrame. "
              "Проверяй решение запуском python3 на образце данных. Когда решение готово, заверши работу.",
    "C_dsl": "Реши задачу программой на языке ADSL (описание — ADSL.md) в файле program.json. Писать решение на Python "
             "нельзя: результатом считается только program.json. Проверяй программу командой "
             "python3 adsl.py check program.json и исполняй её командой python3 adsl.py run program.json на образце "
             "данных. Когда решение готово, заверши работу.",
}

ARTIFACTS = {"A_python": ["solution.py"], "B_spec": ["spec.md", "solution.py"], "C_dsl": ["program.json"]}


def lexical_tokens(text: str) -> int:
    """Число лексем (слова, числа, знаки) — грубая независимая от языка мера объёма для рецензирования."""
    return len(re.findall(r"\w+|[^\w\s]", text))


def prepare(workdir: Path, condition: str) -> None:
    for f in ("accidents.csv", "population.csv"):
        shutil.copy(HERE / "data" / "sample" / f, workdir / f)
    (workdir / "README.md").write_text(README, encoding="utf-8")
    if condition == "C_dsl":
        for f in ("adsl.py", "adsl_check.py", "adsl_run.py"):
            shutil.copy(HERE / f, workdir / f)
        shutil.copy(HERE / "ADSL.md", workdir / "ADSL.md")


def run_one(task, condition: str, model: str, rep: int) -> dict:
    run_id = f"{task.id}-{condition}-{model}-{rep}"
    with tempfile.TemporaryDirectory(prefix="adsl-exp-") as tmp:
        workdir = Path(tmp)
        prepare(workdir, condition)
        prompt = PREAMBLE.format(text=task.text, cols=", ".join(task.columns)) + CONDITION_TEXT[condition]
        cmd = ["claude", "-p", prompt, "--model", MODELS[model], "--output-format", "json",
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               "--max-turns", str(MAX_TURNS), "--allowedTools", TOOLS]
        t0 = time.time()
        try:
            proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=TIMEOUT_S, stdin=subprocess.DEVNULL)
            meta = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"is_error": True, "result": proc.stderr[-300:]}
        except subprocess.TimeoutExpired:
            meta = {"is_error": True, "result": "timeout"}
        wall = time.time() - t0
        kind = "dsl" if condition == "C_dsl" else "python"
        artifact = workdir / ("program.json" if kind == "dsl" else "solution.py")
        ev = evaluate(task, kind, artifact, workdir)
        texts = {f: (workdir / f).read_text(encoding="utf-8", errors="replace") for f in ARTIFACTS[condition] if (workdir / f).exists()}
        keep = RUNS_DIR / run_id
        keep.mkdir(parents=True, exist_ok=True)
        for f, t in texts.items():
            (keep / f).write_text(t, encoding="utf-8")
        usage = meta.get("usage") or {}
        return {
            "run_id": run_id, "task": task.id, "condition": condition, "model": model, "rep": rep,
            **ev,
            "review_tokens": sum(lexical_tokens(t) for t in texts.values()),
            "review_lines": sum(sum(1 for ln in t.splitlines() if ln.strip()) for t in texts.values()),
            "cost_usd": meta.get("total_cost_usd"), "num_turns": meta.get("num_turns"),
            "agent_error": bool(meta.get("is_error")), "subtype": meta.get("subtype"),
            "output_tokens": usage.get("output_tokens"), "wall_s": round(wall, 1),
        }


def done_ids() -> set[str]:
    if not RESULTS.exists():
        return set()
    return {json.loads(ln)["run_id"] for ln in RESULTS.read_text(encoding="utf-8").splitlines() if ln.strip()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--models", default="haiku,sonnet")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    args = ap.parse_args()
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    tasks = [t for t in TASKS if not args.tasks or t.id in args.tasks.split(",")]
    plan = [(t, c, m, r) for r in range(1, args.reps + 1) for m in args.models.split(",")
            for t in tasks for c in args.conditions.split(",")]
    done = done_ids()
    plan = [p for p in plan if f"{p[0].id}-{p[1]}-{p[2]}-{p[3]}" not in done]
    print(f"к выполнению: {len(plan)} прогонов", flush=True)

    def work(p):
        rec = run_one(*p)
        with LOCK, RESULTS.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{rec['run_id']}: {rec['outcome']} cost={rec['cost_usd']} turns={rec['num_turns']}", flush=True)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(work, plan))


if __name__ == "__main__":
    main()

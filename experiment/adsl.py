#!/usr/bin/env python3
"""ADSL — экспериментальный декларативный язык аналитики ДТП (по мотивам data_dsl пилота).

Программа — JSON-объект:
    {"steps": [ {<операция>: {...}}, ... ],
     "output": {"table": ..., "columns": [...], "sort": [[col, "asc"|"desc"], ...], "limit": N}}

Исходные таблицы: ``accidents`` и ``population`` (схема — ``SCHEMA``).
Язык разделён на модули: `adsl_check` (валидатор), `adsl_run` (интерпретатор), этот файл — интерфейс. Модуль даёт валидатор (статическая проверка имён таблиц, столбцов и типов на каждом
шаге — до исполнения) и интерпретатор на pandas.

    python3 adsl.py check program.json                  # только проверка
    python3 adsl.py run program.json [каталог_данных]   # проверка + исполнение, вывод CSV
"""


from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

from adsl_check import SCHEMA, ADSLError, check  # noqa: F401 — публичный интерфейс
from adsl_run import run


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in {"check", "run"}:
        print(__doc__)
        return 2
    program = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    errors = check(program)
    if errors:
        print("ОШИБКИ:\n" + "\n".join(f"- {e}" for e in errors))
        return 1
    if argv[0] == "check":
        print("OK: программа корректна")
        return 0
    data = Path(argv[2]) if len(argv) > 2 else Path(".")
    df = run(program, pd.read_csv(data / "accidents.csv"), pd.read_csv(data / "population.csv"))
    print(df.to_csv(index=False), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

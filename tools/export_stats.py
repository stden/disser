#!/usr/bin/env python3
"""Сводные числа диссертации для автореферата: typst/stats.json.

Страницы, рисунки и таблицы берутся из собранного документа (typst query по метке
<disser-stats> в typst/disser.typ), число источников — из списка литературы тем же
разбором, что в линтере. Файл хранится в git, чтобы автореферат собирался и без
предварительной сборки диссертации; ./scripts/build_typst.sh обновляет его при каждой сборке.

Запуск:  python3 tools/export_stats.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_typst import PARTS, ROOT, parse_bib_entries  # noqa: E402

ENTRY = ROOT / "typst" / "disser.typ"
OUT = ROOT / "typst" / "stats.json"


def query_document() -> dict:
    """Числа, которые диссертация сама публикует в метаданных <disser-stats>."""
    command = ["typst", "eval", "query(<disser-stats>).first().value", "--root", str(ROOT), "--in", str(ENTRY)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"typst query завершился с ошибкой:\n{result.stderr}")
    return json.loads(result.stdout)


def count_sources() -> int:
    return len(parse_bib_entries((PARTS / "bibliography.typ").read_text(encoding="utf-8")))


def main() -> None:
    stats = query_document() | {"sources": count_sources()}
    OUT.write_text(json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"OK: {OUT.relative_to(ROOT)} {stats}")


if __name__ == "__main__":
    main()

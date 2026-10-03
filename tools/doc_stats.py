#!/usr/bin/env python3
"""Статистика Typst-версии диссертации: объём по главам и подразделам.

Порядок файлов берётся из обёрток typst/parts/sectionN.typ (#include) —
единственного источника истины о структуре (DRY).

Запуск:  python3 tools/doc_stats.py [--details]
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "typst" / "parts"
PDF = ROOT / "build" / "dissertation-typst.pdf"

INCLUDE = re.compile(r'#include "([^"]+)"')


def strip_comments(text: str) -> str:
    return re.sub(r"(?<![:\\])//.*", "", text)


def part_stats(path: Path) -> tuple[str, int, int]:
    """(заголовок, знаки без пробелов, слова) для файла подраздела."""
    text = strip_comments(path.read_text(encoding="utf-8"))
    m = re.search(r"^==\s+(.+)$", text, re.MULTILINE)
    title = m.group(1).strip() if m else path.stem
    prose = re.sub(r"\s+", " ", text)
    chars = len(prose.replace(" ", ""))
    words = len(prose.split())
    return title, chars, words


def chapter_files(wrapper: Path) -> list[Path]:
    text = wrapper.read_text(encoding="utf-8")
    return [wrapper.parent / rel for rel in INCLUDE.findall(text)]


def pdf_pages() -> int | None:
    if not PDF.exists():
        return None
    counts = re.findall(rb"/Count (\d+)", PDF.read_bytes())
    return max(int(c) for c in counts) if counts else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true", help="показать подразделы")
    args = parser.parse_args()

    grand_chars = grand_words = 0
    for n in (1, 2, 3, 4):
        wrapper = PARTS / f"section{n}.typ"
        files = chapter_files(wrapper)
        ch_chars = ch_words = 0
        rows = []
        for f in files:
            title, chars, words = part_stats(f)
            ch_chars += chars
            ch_words += words
            rows.append((f.name, title, chars, words))
        grand_chars += ch_chars
        grand_words += ch_words
        print(f"Глава {n}: {len(files)} подразделов, {ch_chars:,} знаков, {ch_words:,} слов".replace(",", " "))
        if args.details:
            for name, title, chars, words in rows:
                print(f"    {name:32} {chars:>7} зн.  {title[:52]}")

    for extra in ("introduction.typ", "conclusion.typ", "bibliography.typ"):
        path = PARTS / extra
        if path.exists():
            _, chars, words = part_stats(path)
            grand_chars += chars
            grand_words += words
            print(f"{extra:22} {chars:,} знаков".replace(",", " "))

    print(f"\nВсего: {grand_chars:,} знаков (без пробелов), {grand_words:,} слов".replace(",", " "))
    pages = pdf_pages()
    if pages:
        print(f"PDF: {pages} страниц ({PDF.relative_to(ROOT)})")


if __name__ == "__main__":
    main()

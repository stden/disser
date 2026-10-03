#!/usr/bin/env python3
"""Препроцессор Typst-файлов для pandoc (его Typst-парсер отстаёт от Typst 0.14).

Замены:
  - chevron.l / chevron.r -> литералы ⟨ ⟩;
  - table.header(...)     -> содержимое без обёртки (ячейки шапки);
  - table.cell(...)[X]    -> [X] (объединение ячеек теряется — допустимо для DOCX).

Запуск:
  python3 tools/pandoc_preprocess.py <директория>            — правка .typ на месте
  python3 tools/pandoc_preprocess.py --flatten <entry> <out> — развернуть #include
    в один файл (pandoc 3.1.x не разворачивает включения сам)

Правит файлы на месте — применять только к временной копии.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def unwrap_call(text: str, name: str) -> str:
    """Заменяет вызов name(...) его аргументами, учитывая вложенные скобки."""
    result = []
    pos = 0
    while True:
        start = text.find(name + "(", pos)
        if start == -1:
            result.append(text[pos:])
            break
        result.append(text[pos:start])
        i = start + len(name) + 1
        depth = 1
        while i < len(text) and depth:
            depth += {"(": 1, ")": -1}.get(text[i], 0)
            i += 1
        result.append(text[start + len(name) + 1 : i - 1])
        pos = i
    return "".join(result)


def drop_call_args(text: str, name: str) -> str:
    """Удаляет name(...) целиком, оставляя следующий за ним блок [содержимое]."""
    result = []
    pos = 0
    while True:
        start = text.find(name + "(", pos)
        if start == -1:
            result.append(text[pos:])
            break
        result.append(text[pos:start])
        i = start + len(name) + 1
        depth = 1
        while i < len(text) and depth:
            depth += {"(": 1, ")": -1}.get(text[i], 0)
            i += 1
        pos = i
    return "".join(result)


def preprocess(text: str) -> str:
    text = text.replace("chevron.l", "⟨").replace("chevron.r", "⟩")
    text = unwrap_call(text, "table.header")
    text = drop_call_args(text, "table.cell")
    # развёртка оставляет «запятая после запятой» на месте закрывающей скобки
    text = re.sub(r",(\s*),", r",\1", text)
    return text


def flatten(path: Path) -> str:
    """Рекурсивно подставляет содержимое #include "..." (пути — от включающего файла)."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        m = re.match(r'\s*#include "([^"]+)"', line)
        out.append(flatten(path.parent / m.group(1)) + "\n" if m else line)
    return "".join(out)


def main() -> None:
    if sys.argv[1] == "--flatten":
        entry, out = Path(sys.argv[2]), Path(sys.argv[3])
        out.write_text(flatten(entry), encoding="utf-8")
        return
    root = Path(sys.argv[1])
    for path in root.rglob("*.typ"):
        path.write_text(preprocess(path.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()

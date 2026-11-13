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
  python3 tools/pandoc_preprocess.py --docx <entry> <out.docx> <figures_dir> — собрать DOCX
    по фрагментам: каждый фрагмент между #include переводится в AST pandoc отдельно,
    затем AST склеиваются (парсер Typst в pandoc 3.1 сверхлинеен на больших файлах:
    глава целиком — более минуты, по фрагментам — доли секунды)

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


def segments(path: Path) -> list[tuple[Path, str]]:
    """Фрагменты документа в порядке следования — пары (каталог файла, текст): #include
    разворачивается рекурсивно, текст между включениями образует отдельный фрагмент.
    Каталог нужен, чтобы относительные пути (например, json("../stats.json")) читались, как в Typst."""
    out, buf = [], []
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        m = re.match(r'\s*#include "([^"]+)"', line)
        if m:
            if "".join(buf).strip():
                out.append((path.parent, "".join(buf)))
            buf = []
            out.extend(segments(path.parent / m.group(1)))
        else:
            buf.append(line)
    if "".join(buf).strip():
        out.append((path.parent, "".join(buf)))
    return out


def build_docx(entry: Path, out: Path, figures: Path) -> None:
    """DOCX из фрагментов: схемы подставляются растровыми копиями (Word ненадёжно показывает SVG)."""
    import json
    import subprocess
    blocks, meta, api = [], {}, None
    for directory, text in segments(entry):
        text = re.sub(r"(\.\./){1,2}figures/([a-z0-9-]+)\.svg", lambda m: str(figures.resolve() / f"{m.group(2)}.png"), text)
        ast = json.loads(subprocess.run(["pandoc", "-f", "typst", "-t", "json"], input=text, capture_output=True,
                                        text=True, check=True, cwd=directory).stdout)
        api = api or ast["pandoc-api-version"]
        meta = meta or ast["meta"]
        blocks.extend(ast["blocks"])
    doc = json.dumps({"pandoc-api-version": api, "meta": meta, "blocks": blocks})
    subprocess.run(["pandoc", "-f", "json", "-o", str(out)], input=doc, text=True, check=True)


def main() -> None:
    if sys.argv[1] == "--docx":
        build_docx(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
        return
    if sys.argv[1] == "--flatten":
        entry, out = Path(sys.argv[2]), Path(sys.argv[3])
        out.write_text(flatten(entry), encoding="utf-8")
        return
    root = Path(sys.argv[1])
    for path in root.rglob("*.typ"):
        path.write_text(preprocess(path.read_text(encoding="utf-8")), encoding="utf-8")


if __name__ == "__main__":
    main()

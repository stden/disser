#!/usr/bin/env python3
"""Линтер согласованности Typst-версии диссертации.

Проверки:
  - остатки LaTeX-разметки после конвертации;
  - TODO/FIXME, попадающие в PDF (не в комментариях);
  - устаревшие символы Typst (angle.l/angle.r);
  - дефис вместо тире в прозе;
  - список сокращений против фактического употребления;
  - библиография: алфавитный порядок, упоминание авторов в тексте.
Построчные проверки применяются и к частям автореферата (typst/autoref/).

Запуск:  python3 tools/check_typst.py [--strict]
Код возврата: 0 — чисто или только предупреждения; 1 — есть ошибки
(при --strict предупреждения тоже считаются ошибками).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "typst" / "parts"
AUTOREF = ROOT / "typst" / "autoref"

# Сокращения, не требующие расшифровки в списке сокращений
ABBREV_WHITELIST = {
    "РФ", "США", "СССР", "НАТО", "ГОСТ", "УДК", "ВАК", "IBM", "SQL",
    "CSV", "PDF", "PNG", "URL", "API", "HTML", "CSS", "XML", "JSON",
    "YAML", "UML", "CACM", "ACM", "IEEE", "MIT", "ГИБДД", "ДТП",
    "COBOL", "HARD",  # имя языка и имя подмножества эталонного набора
}

LATEX_REMNANTS = re.compile(r"\\(textbf|textit|item\b|begin\{|section\{|cite\b)|<<|>>")
DEPRECATED = re.compile(r"\bangle\.[lr]\b")
CAPS_TOKEN = re.compile(r"\b[А-ЯЁA-Z]{2,10}\b")


def strip_comments(text: str) -> str:
    """Убирает строчные комментарии Typst, сохраняя https:// и \\//."""
    return re.sub(r"(?<![:\\])//.*", "", text)


def typ_files() -> list[Path]:
    return sorted(PARTS.rglob("*.typ"))


def autoref_files() -> list[Path]:
    """Части автореферата: проверяются теми же построчными правилами, но в корпус
    для списка сокращений и упоминаний литературы не входят (это корпус диссертации)."""
    return sorted(AUTOREF.glob("*.typ"))


def check_latex_remnants(path: Path, text: str) -> list[tuple[str, str]]:
    findings = []
    for i, line in enumerate(strip_comments(text).splitlines(), 1):
        if LATEX_REMNANTS.search(line):
            findings.append(("error", f"{path.name}:{i}: остатки LaTeX: {line.strip()[:60]}"))
    return findings


def check_todo(path: Path, text: str) -> list[tuple[str, str]]:
    findings = []
    for i, line in enumerate(strip_comments(text).splitlines(), 1):
        if re.search(r"\b(TODO|FIXME)\b", line):
            findings.append(("error", f"{path.name}:{i}: TODO попадает в PDF: {line.strip()[:60]}"))
    return findings


def check_deprecated(path: Path, text: str) -> list[tuple[str, str]]:
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        if DEPRECATED.search(line):
            findings.append(("warn", f"{path.name}:{i}: устаревший символ angle.* (нужен chevron.*)"))
    return findings


def check_dash(path: Path, text: str) -> list[tuple[str, str]]:
    """Дефис с пробелами вместо тире; маркеры списков и код в `...` не считаются."""
    findings = []
    for i, line in enumerate(strip_comments(text).splitlines(), 1):
        prose = strip_inline_code(line)
        if prose.lstrip().startswith(("- ", "+ ")):
            prose = prose.lstrip()[2:]
        if " - " in prose:
            findings.append(("warn", f"{path.name}:{i}: дефис вместо тире: {line.strip()[:60]}"))
    return findings


def strip_inline_code(text):
    text = re.sub(r"`+[^`]*`+", " ", text, flags=re.S)
    while match := re.search(r"#\(", text):
        depth, cursor, quoted, escaped = 1, match.end(), False, False
        while cursor < len(text) and depth:
            char = text[cursor]
            if char == '"' and not escaped:
                quoted = not quoted
            if not quoted:
                depth += (char == "(") - (char == ")")
            escaped = char == "\\" and not escaped
            cursor += 1
        text = text[:match.start()] + " " + text[cursor:]
    return text


def abbreviation_counts(corpus, declared):
    corpus = strip_inline_code(corpus)
    corpus = re.sub(r"\b[A-Z][A-Z0-9_-]*\.(?:md|py|json|yml|yaml|feature|typ)\b", " ", corpus)
    corpus = re.sub(r"(?<=[A-Z])\s*/\s*(?=[A-Z])", "/", corpus)
    for abbreviation in sorted(declared, key=len, reverse=True):
        if "-" in abbreviation or "/" in abbreviation:
            corpus = re.sub(rf"\b{re.escape(abbreviation)}\b", " ", corpus)
    return Counter(CAPS_TOKEN.findall(corpus))


def parse_abbreviations(text: str) -> list[str]:
    """Извлекает сокращения из abbreviations.typ (строки «АББР — расшифровка»)."""
    abbrs = []
    for line in strip_comments(text).splitlines():
        m = re.match(r"([А-ЯЁA-Z][А-ЯЁA-Z/-]{1,12}) — ", line.strip())
        if m:
            abbrs.append(m.group(1))
    return abbrs


def check_abbreviations(corpus: str) -> list[tuple[str, str]]:
    abbr_file = PARTS / "abbreviations.typ"
    if not abbr_file.exists():
        return [("error", "нет файла abbreviations.typ")]
    declared = parse_abbreviations(abbr_file.read_text(encoding="utf-8"))
    findings = []
    for abbr in declared:
        # употребление ищем вне списка сокращений
        if len(re.findall(rf"\b{re.escape(abbr)}\b", corpus)) == 0:
            findings.append(("warn", f"abbreviations.typ: «{abbr}» не употребляется в тексте"))
    frequent = {token for token, count in abbreviation_counts(corpus, declared).items() if count >= 3}
    for token in sorted(frequent - set(declared) - ABBREV_WHITELIST):
        findings.append(("warn", f"«{token}» употребляется ≥3 раз, но нет в списке сокращений"))
    return findings


def parse_bib_entries(text: str) -> list[str]:
    return [ln.strip()[2:] for ln in strip_comments(text).splitlines() if ln.strip().startswith("+ ")]


def _sort_key(s: str) -> str:
    """Ключ сравнения без диакритики (Böhm сортируется как Bohm)."""
    decomposed = unicodedata.normalize("NFD", s.casefold())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def check_bib_order(entries: list[str]) -> list[tuple[str, str]]:
    """Кириллический блок, затем латинский; внутри блоков — алфавитный порядок."""
    def is_cyr(s: str) -> bool:
        return bool(re.match(r"[А-ЯЁ]", s))

    findings = []
    cyr = [e for e in entries if is_cyr(e)]
    lat = [e for e in entries if not is_cyr(e)]
    if entries != cyr + lat:
        findings.append(("error", "bibliography.typ: латинские записи вперемешку с кириллическими"))
    for block, name in ((cyr, "кириллица"), (lat, "латиница")):
        for a, b in zip(block, block[1:], strict=False):
            if _sort_key(a) > _sort_key(b):
                findings.append(("warn", f"bibliography.typ: нарушен порядок ({name}): «{b[:40]}…» после «{a[:40]}…»"))
    return findings


def check_bib_mentions(entries: list[str], corpus: str) -> list[tuple[str, str]]:
    """Первая фамилия кириллической записи должна упоминаться в тексте.

    Латинские записи пропускаются: в тексте авторы обычно даны в русской
    транскрипции («Брукс» при записи «Brooks»), сравнение алфавитов
    дало бы сплошные ложные срабатывания.
    """
    findings = []
    for e in entries:
        surname = re.split(r"[ ,.]", e, maxsplit=1)[0]
        if not re.match(r"[А-ЯЁ]", surname):
            continue
        if len(surname) >= 3 and surname not in corpus:
            findings.append(("warn", f"bibliography.typ: «{surname}» не упоминается в тексте глав"))
    return findings


def check_bib_count(intro: str, entries: list[str], generated_count: int | None = None) -> list[tuple[str, str]]:
    """Число источников, заявленное во введении, должно совпадать со списком литературы."""
    m = re.search(r"списка литературы \((\d+) наименовани", intro)
    if not m and "#metrics.stats.sources наименовани" in intro:
        if generated_count is None:
            return [("error", "Не прочитан источник генерируемого числа библиографии")]
        stated = generated_count
    elif not m:
        return [("warn", "introduction.typ: не найдено указание числа источников («(N наименований)»)")]
    else:
        stated = int(m.group(1))
    if stated != len(entries):
        return [("error", f"introduction.typ: заявлено {stated} источников, в списке литературы {len(entries)}")]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="предупреждения считать ошибками")
    args = parser.parse_args()

    files = typ_files()
    bib_file = PARTS / "bibliography.typ"
    corpus = "\n".join(
        strip_comments(f.read_text(encoding="utf-8"))
        for f in files
        if f.name not in ("abbreviations.typ", "bibliography.typ")
    )

    findings: list[tuple[str, str]] = []
    for f in files + autoref_files():
        text = f.read_text(encoding="utf-8")
        findings += check_latex_remnants(f, text)
        findings += check_todo(f, text)
        findings += check_deprecated(f, text)
        if f.name != "bibliography.typ":
            findings += check_dash(f, text)
    findings += check_abbreviations(corpus)
    if bib_file.exists():
        entries = parse_bib_entries(bib_file.read_text(encoding="utf-8"))
        findings += check_bib_order(entries)
        findings += check_bib_mentions(entries, corpus)
        intro = PARTS / "introduction.typ"
        if intro.exists():
            metrics_path = ROOT / "generated/metrics.json"
            count = json.loads(metrics_path.read_text())["stats"]["sources"] if metrics_path.exists() else None
            findings += check_bib_count(intro.read_text(encoding="utf-8"), entries, count)
    else:
        findings.append(("error", "нет файла bibliography.typ"))

    errors = [m for lvl, m in findings if lvl == "error"]
    warns = [m for lvl, m in findings if lvl == "warn"]
    for m in errors:
        print(f"ОШИБКА  {m}")
    for m in warns:
        print(f"предупр {m}")
    print(f"\nИтого: {len(errors)} ошибок, {len(warns)} предупреждений, файлов: {len(files) + len(autoref_files())}")
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())

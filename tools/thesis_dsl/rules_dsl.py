"""Декларативный реестр обязательных проверок и точный журнал их срабатываний.

Структура вёрстки поступает из Typst. Регулярные выражения ниже ищут только
лексические запреты в тексте; они не восстанавливают структуру документа.
Граница записи проверяется протоколом генерации, не является ОС-песочницей.
"""

import hashlib
import re
import subprocess
import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Violation:
    rule: str
    source: str
    message: str
    evidence: str = ""


REGISTRY: dict[str, Callable[..., Any]] = {}
TONE_PHRASES = ("адресная сверка исходников", "адресной сверки исходников", "при данной сверке", "в диспетчере отсутствует")
NUMERIC_LITERAL = re.compile(r"\d+(?:[.,]\d+)?[\s~]*(?:%|\\%|процент)|\bp\s*(?:=|<|>)\s*\d+(?:[.,]\d+)?", re.I)
MANUAL_REFERENCE = re.compile(r"(?:рисун(?:ок|к(?:а|е|у|ом|и|ов|ам|ами|ах))|рис\.|таблиц(?:а|е|у|ы|ей|ам|ами|ах)|табл\.)[\s~]*[А-ЯA-Z]?\.?\d+(?:\.\d+)*", re.I)
LAYOUT_PERCENTAGE = re.compile(r"\b(?:width|height|x|y|scale|inset|size|basis|gutter|spacing|radius)\s*:\s*\d+(?:[.,]\d+)?%")
MEDIAN_LITERAL = re.compile(r"\d+(?:[.,]\d+)?\s+(?:лексем[а-яё]*|токен[а-яё]*)|медиан[а-яё]*\s*[:—=]?\s*\d+(?:[.,]\d+)?", re.I)


def rule(identifier):
    def register(check):
        if identifier in REGISTRY:
            raise ValueError(f"Повторный идентификатор правила: {identifier}")
        REGISTRY[identifier] = check
        return check
    return register


def evaluate(context, selected=None):
    journal = []
    for identifier in REGISTRY if selected is None else selected:
        for violation in REGISTRY[identifier](context):
            if not isinstance(violation, Violation) or violation.rule != identifier:
                raise ValueError(f"Некорректная запись журнала правила {identifier}")
            journal.append(violation)
    return tuple(journal)


def _texts(context):
    return sorted(context.get("texts", {}).items())


@rule("projection-drift")
def projection_drift(context):
    root = Path(context.get("root", "."))
    for relative, expected in sorted(context.get("expected", {}).items()):
        path = root / relative
        if not path.is_file() or path.read_bytes() != expected:
            yield Violation("projection-drift", relative, "Проекция отсутствует или расходится с Python-источником",
                            "missing" if not path.is_file() else hashlib.sha256(path.read_bytes()).hexdigest())


@rule("protected-rules")
def protected_rules(context):
    root = Path(context.get("root", "."))
    manifest = context.get("manifest", {})
    if context.get("require_manifest") and not manifest.get("protected"):
        yield Violation("protected-rules", "generated/manifest.json", "Отсутствует исходный хеш правил")
    for relative, expected in sorted(manifest.get("protected", {}).items()):
        path = root / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        if actual != expected:
            yield Violation("protected-rules", relative, "Правила изменены вне отдельного обновления защищённого контура",
                            f"expected={expected}; actual={actual}")


@rule("managed-files")
def managed_files(context):
    expected = set(context.get("expected", {}))
    root = Path(context.get("root", "."))
    if not expected:
        return
    for path in sorted((root / "generated").rglob("*")):
        if path.is_file() and path.relative_to(root).as_posix() not in expected and not path.name.startswith("manifest"):
            yield Violation("managed-files", path.relative_to(root).as_posix(), "В каталоге проекций есть незарегистрированный файл")


@rule("author-tone")
def author_tone(context):
    for source, text in _texts(context):
        for phrase in TONE_PHRASES:
            if phrase in text.casefold():
                yield Violation("author-tone", source, "Ревизорский оборот требует авторской формулировки", phrase)


@rule("numeric-literals")
def numeric_literals(context):
    sources = context.get("numeric_sources", ())
    for source, text in _texts(context):
        if source not in sources:
            continue
        searchable = LAYOUT_PERCENTAGE.sub(lambda match: " " * len(match.group()), text)
        for match in NUMERIC_LITERAL.finditer(searchable):
            yield Violation("numeric-literals", source, "Расчётное число эксперимента записано вручную",
                            f"строка {text.count(chr(10), 0, match.start()) + 1}: {match.group()}")
        for match in MEDIAN_LITERAL.finditer(searchable):
            yield Violation("numeric-literals", source, "Медиана или объём лексем записаны вручную",
                            f"строка {text.count(chr(10), 0, match.start()) + 1}: {match.group()}")


def _label(value):
    return str(value or "").strip("<>")


@rule("typed-references")
def typed_references(context):
    for source, text in _texts(context):
        for match in MANUAL_REFERENCE.finditer(text):
            yield Violation("typed-references", source, "Отсылка к рисунку или таблице должна использовать метку Typst", match.group())
    for target, layout in sorted(context.get("layouts", {}).items()):
        labels = {_label(figure.get("label")) for figure in layout.get("figures", ())}
        for figure in layout.get("figures", ()):
            label = _label(figure.get("label"))
            expected_kind = "image" if label.startswith("fig:") else "table" if label.startswith("tab:") else None
            if expected_kind is not None and figure.get("kind") != expected_kind:
                yield Violation("typed-references", target, "Тип метки не соответствует типу объекта", label)
        for reference in layout.get("refs", ()):
            label = _label(reference.get("target"))
            if label.startswith(("fig:", "tab:")) and label not in labels:
                yield Violation("typed-references", target, "Метка ссылки не принадлежит рисунку или таблице", label)


@rule("layout-coverage")
def layout_coverage(context):
    for target, layout in sorted(context.get("layouts", {}).items()):
        refs = {_label(reference.get("target")) for reference in layout.get("refs", ())}
        for figure in layout.get("figures", ()):
            label = _label(figure.get("label"))
            if not label or label not in refs:
                yield Violation("layout-coverage", target, "Рисунок или таблица не имеет текстовой отсылки", label or "без метки")
        if target == "abstract" and layout.get("pages", 0) > 20:
            yield Violation("layout-coverage", target, "Автореферат превышает 20 страниц", str(layout["pages"]))
    for source in context.get("uncited_sources", ()):
        yield Violation("layout-coverage", "bibliography", "Источник не упомянут в основном тексте", str(source))
    for abbreviation in context.get("missing_abbreviations", ()):
        yield Violation("layout-coverage", "abbreviations", "Употреблённое сокращение не определено", abbreviation)
    for expected, actual in context.get("bibliography_counts", ()):
        if expected != actual:
            yield Violation("layout-coverage", "bibliography", "Счётчик литературы не совпадает с запросом Typst", f"expected={expected}; actual={actual}")


@rule("document-counters")
def document_counters(context):
    layout = context.get("layouts", {}).get("dissertation")
    stats = context.get("document_stats")
    if layout is None or stats is None:
        return
    actual = {"pages": layout["pages"],
              "figures": sum(figure.get("kind") == "image" for figure in layout["figures"]),
              "tables": sum(figure.get("kind") == "table" for figure in layout["figures"])}
    for key, value in actual.items():
        if stats.get(key) != value:
            yield Violation("document-counters", "typst/stats.json", "Счётчик должен быть обновлён из скомпилированной рукописи", f"{key}: stored={stats.get(key)}, actual={value}")


@rule("scientific-status")
def scientific_status(context):
    for node in context.get("model_nodes", ()):
        status, execution = node.get("status"), node.get("execution")
        contradiction = status == "план" and (execution == "completed" or bool(node.get("metric_refs")))
        contradiction |= status == "измерено" and execution == "not_run"
        if contradiction:
            yield Violation("scientific-status", "specs/dissertation/model.json", "План и выполненное измерение имеют несовместимые статусы", node["id"])


@rule("passport-identity")
def passport_identity(context):
    canonical = context.get("passport_blocks", {})
    for target, layout in sorted(context.get("layouts", {}).items()):
        seen = set()
        for item in layout.get("metadata", ()):
            if not isinstance(item, dict) or item.get("thesis_dsl") != "passport":
                continue
            block = item.get("block")
            seen.add(block)
            if block not in canonical or item.get("text") != canonical[block]:
                yield Violation("passport-identity", target, "Формулировка паспорта не совпадает с канонической", str(block))
        if context.get("require_passport"):
            for block in ("goal-tasks", "novelty", "positions"):
                if block not in seen:
                    yield Violation("passport-identity", target, "Нет исполняемой отметки общего блока паспорта", block)
        visible = context.get("visible_passport", {}).get(target, {})
        for block in ("goal-tasks", "novelty", "positions"):
            if block in visible and not visible[block]:
                yield Violation("passport-identity", target, "Видимый текст PDF расходится с независимым рендером паспорта", block)


@rule("bibliography-coverage")
def bibliography_coverage(context):
    audit = context.get("bibliography_audit", {})
    for error in audit.get("errors", ()):
        yield Violation("bibliography-coverage", "typst/parts/bibliography.typ", "Нарушена типизированная связь источника и ссылки", error)
    if audit and audit["entries"] != audit["catalogue_entries"]:
        yield Violation("bibliography-coverage", "typst/parts/bibliography.typ", "Число видимых записей расходится с каталогом", str(audit))


def _geometry_boxes(item):
    bounds = item.get("bounds", ())
    if len(bounds) == 4 and all(isinstance(value, (int, float)) for value in bounds):
        left, top, right, bottom = bounds
        return [(left, top, right - left, bottom - top)]
    return [bound["box"] for bound in bounds if "box" in bound]


def png_padding(path):
    """Эвристика: фон углов белый, ImageMagick fuzz 3%, не семантика подписей."""
    result = subprocess.run(["convert", str(path), "-background", "white", "-alpha", "remove", "-fuzz", "3%",
                             "-format", "%@ %w %h", "info:"], capture_output=True, text=True, check=True)
    match = re.fullmatch(r"(\d+)x(\d+)\+(\d+)\+(\d+) (\d+) (\d+)", result.stdout.strip())
    if match is None:
        raise ValueError("Не получена ограничивающая рамка PNG")
    width, height, left, top, canvas_width, canvas_height = map(int, match.groups())
    return min(left, top, canvas_width-left-width, canvas_height-top-height)


@rule("figure-geometry")
def figure_geometry(context):
    for report in context.get("geometry", ()):
        for item in report.get("figures", report.get("items", ())):
            padding = item["padding"]
            boxes = _geometry_boxes(item)
            outside = any(x < padding-0.75 or y < padding-0.75
                          or x+width > item["width"]-padding+0.75
                          or y+height > item["height"]-padding+0.75
                          for x, y, width, height in boxes)
            if not boxes or outside:
                yield Violation("figure-geometry", report.get("_directory", "geometry"),
                                "Расчётные границы не сохраняют заданное внутреннее поле", item["name"])
            directory = report.get("_directory")
            if directory:
                yield from _check_figure_files(Path(directory), item)


def _check_figure_files(directory, item):
    for key in ("svg", "png"):
        path = directory / item[key]
        if not path.is_file():
            yield Violation("figure-geometry", str(path), "Нет графической проекции", item["name"])
    svg, png = directory / item["svg"], directory / item["png"]
    if svg.is_file():
        try:
            document = ET.parse(svg).getroot()
            viewport = list(map(float, document.get("viewBox", "").split()))
            if len(viewport) != 4 or abs(viewport[2] - item["width"]) > 0.01 or abs(viewport[3] - item["height"]) > 0.01:
                yield Violation("figure-geometry", str(svg), "viewBox SVG не совпадает с расчётным холстом", repr(viewport))
        except ET.ParseError as error:
            yield Violation("figure-geometry", str(svg), "Некорректный XML SVG", str(error))
    if png.is_file():
        try:
            margin = png_padding(png)
            if margin < 2:
                yield Violation("figure-geometry", str(png), "Эвристика PNG обнаружила касание края", f"минимальное поле {margin} px")
        except (ValueError, subprocess.CalledProcessError) as error:
            yield Violation("figure-geometry", str(png), "Эвристическая проверка PNG не завершилась", str(error))


@rule("figure-page-geometry")
def figure_page_geometry(context):
    for path in context.get("figure_pages", ()):
        try:
            margin = png_padding(path)
            if margin < 2:
                yield Violation("figure-page-geometry", str(path), "Эвристика страницы обнаружила касание графики края", str(margin))
        except (ValueError, subprocess.CalledProcessError) as error:
            yield Violation("figure-page-geometry", str(path), "Не выполнена эвристическая проверка страницы", str(error))

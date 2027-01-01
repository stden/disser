"""Векторные проекции реестра. Старые SVG не читаются; PNG строит Typst."""

import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import replace
from html import escape
from math import isfinite
from pathlib import Path

from .illustrations_data import (
    CO_DESIGN_BREAKS,
    CO_DESIGN_CELLS,
    CO_DESIGN_HEADINGS,
    CO_DESIGN_LEGEND,
    CO_DESIGN_ROLES,
    COMPACT_NODE_LABELS,
    COMPACT_NODE_VIEWS,
    CONDITION_SHORT_LABELS,
    CONDITIONS,
    EVIDENCE_COLUMN_LABELS,
    EXPERIMENT_HEADERS,
    EXPERIMENT_LABELS,
    EXPERIMENT_NOTE_TEMPLATE,
    EXPERIMENT_PANEL_TITLES,
    EXPERIMENT_RECODING_NOTE,
    HEATMAP_NOTE,
    ILLUSTRATIONS,
    MAP_AXES,
    MODEL_LEFT,
    MODEL_RIGHT,
    MODEL_TRACES,
    PROFILES,
    RESEARCH_ADDITIONS,
    RESEARCH_COLUMNS,
    RESEARCH_HEADINGS,
    RESEARCH_INTRO,
    RESEARCH_NOTE,
    RESEARCH_ROWS,
    Chart,
    ChartRow,
    Diagram,
    Edge,
    Layer,
    Node,
    Panel,
    Profile,
)

__all__ = (
    "ILLUSTRATIONS",
    "PROFILES",
    "Node",
    "Layer",
    "Edge",
    "Diagram",
    "Chart",
    "ChartRow",
    "Panel",
    "Profile",
    "build_registry",
    "render_svg",
    "render_illustrations",
    "validate_illustration",
)

INK = "#202020"
GRID = "#d0d0d0"
ACCENT = "#9e2930"
FONT = "Times New Roman"


def validate_illustration(item):
    if not item.name or not item.title:
        raise ValueError("Нужны имя и заголовок")
    if isinstance(item, Diagram):
        identifiers = set()
        for layer in item.layers:
            for node in layer.nodes:
                if not node.id or node.id in identifiers:
                    raise ValueError(f"Повторный или пустой узел: {node.id}")
                identifiers.add(node.id)
        for edge in item.edges:
            for endpoint in (edge.source, edge.target):
                if endpoint not in identifiers:
                    raise ValueError(f"Неизвестная ссылка: {endpoint}")
        return
    kinds = {
        "bar",
        "range",
        "interval",
        "stacked",
        "heatmap",
        "evidence",
        "scatter",
        "timeline",
    }
    for panel in item.panels:
        if panel.kind not in kinds:
            raise ValueError(f"Неизвестный вид графика: {panel.kind}")
        for row in panel.rows:
            if not row.values or any(
                type(v) not in {int, float} or not isfinite(v) for v in row.values
            ):
                raise ValueError(f"Неконечное значение: {row.label}")
            if panel.kind in {"heatmap", "evidence"} and len(row.values) != len(
                panel.columns
            ):
                raise ValueError(f"Число столбцов: {row.label}")
            _validate_row(panel, row)


def _validate_row(panel, row):
    if panel.unit == "%" and not all(0 <= value <= 100 for value in row.values):
        raise ValueError(f"Значение вне процентной шкалы: {row.label}")
    arities = {"bar": 1, "range": 2, "interval": 3, "scatter": 3, "timeline": 2}
    if panel.kind in arities and len(row.values) != arities[panel.kind]:
        raise ValueError(f"Число координат: {row.label}")
    if panel.kind == "range" and row.values[0] > row.values[1]:
        raise ValueError(f"Обратный диапазон: {row.label}")
    if panel.kind == "interval" and not row.values[1] <= row.values[0] <= row.values[2]:
        raise ValueError(f"Оценка вне интервала: {row.label}")
    if panel.kind == "stacked" and (min(row.values) < 0 or sum(row.values) <= 0):
        raise ValueError(f"Недопустимая доля: {row.label}")
    if panel.kind == "heatmap" and not all(value in range(5) for value in row.values):
        raise ValueError(f"Число успехов вне 0–4: {row.label}")
    if panel.kind == "evidence" and not all(
        value in {-1, 0, 1, 2} for value in row.values
    ):
        raise ValueError(f"Неизвестный статус обоснования: {row.label}")


def _width(text, size):
    """Консервативная оценка ширины Times New Roman с запасом для кириллицы."""
    total = 0
    for ch in text:
        if ch in " ilIjtfr1.,:;!|()[]'’":
            total += 0.36
        elif ch in "ЖШЩЮМФДЦЫW@%&шщжюы":
            total += 1.02
        else:
            total += 0.76 if ch.isupper() else 0.65
    return total * size


def _wrap(text, width, size):
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split():
            pieces = _split_word(word, width, size)
            for piece in pieces:
                candidate = f"{line} {piece}".strip()
                if line and _width(candidate, size) > width:
                    lines.append(line)
                    line = piece
                else:
                    line = candidate
        lines.append(line)
    return lines


def _split_word(word, width, size):
    pieces = []
    while _width(word, size) > width and len(word) > 3:
        cut = 1
        while cut < len(word) and _width(word[: cut + 1] + "-", size) <= width:
            cut += 1
        cut = min(cut, len(word) - 3)
        pieces.append(word[:cut] + "-")
        word = word[cut:]
    pieces.append(word)
    return pieces


def _text(parts, box, label, size, bold=False):
    x, y, width = box
    lines = _wrap(label, width, size)
    height = size * 1.24
    for index, line in enumerate(lines):
        top = y + index * height
        bounds = f"{x:g} {top:g} {_width(line, size):g} {height:g}"
        parts.append(
            f'<text x="{x:g}" y="{top + size:g}" font-size="{size:g}" font-weight="{700 if bold else 400}" data-bounds="{bounds}">{_formula(line)}</text>'
        )
    return len(lines) * height


def _formula(text):
    """Индексы формул остаются текстом SVG, доступным поиску и копированию."""
    text = escape(text)
    sub = '<tspan baseline-shift="sub" font-size="65%">{}</tspan>'
    for symbol in ("Affη", "Dη", "Pη", "Sη"):
        text = text.replace(symbol, symbol[:-1] + sub.format("η"))
    text = re.sub(
        r"(Amb|Reach|L|G|Φ|Ψ|δ|σ|M)_([A-Za-z]+)",
        lambda match: match[1] + sub.format(match[2]),
        text,
    )
    text = re.sub(
        r"([DMТT])_\(([^)]+)\)", lambda match: match[1] + sub.format(match[2]), text
    )
    return text


def _rect(parts, box, fill="#fff", stroke=GRID):
    x, y, width, height = box
    parts.append(
        f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" rx="5" data-bounds="{x:g} {y:g} {width:g} {height:g}"/>'
    )


def _diagram(parts, item, profile, y):
    """Компактная обзорная сетка; подробные тексты остаются в данных."""
    padding = profile.padding
    size = min(profile.font_size, 22 if profile.name == "dissertation" else 19)
    nodes = [node for layer in item.layers for node in layer.nodes]
    columns = min(3, len(nodes))
    width = (profile.width - 2 * padding - 18 * (columns - 1)) / columns
    boxes = {}
    for offset in range(0, len(nodes), columns):
        row = nodes[offset : offset + columns]
        bodies = [node.text for node in row]
        height = max(
            len(_wrap(node.title, width - 20, size)) * size * 1.24
            + len(_wrap(body, width - 20, size * 0.86)) * size * 1.0664
            + 28
            for node, body in zip(row, bodies, strict=True)
        )
        for index, (node, body) in enumerate(zip(row, bodies, strict=True)):
            x = padding + index * (width + 18)
            _card(
                parts,
                (x, y, width, height),
                Node(node.id, node.title, body, node.role),
                size,
            )
            boxes[node.id] = (x, y, width, height)
        y += height + 20
    _connections(parts, item.edges, boxes)
    return y


def _card(parts, box, node, size):
    x, y, width, _ = box
    _rect(parts, box, stroke=ACCENT if node.role == "accent" else GRID)
    heading = _text(parts, (x + 10, y + 8, width - 20), node.title, size, True)
    if node.text:
        _text(parts, (x + 10, y + 14 + heading, width - 20), node.text, size * 0.86)


def _layered_view(parts, item, profile, y):
    padding = profile.padding
    size = 20 if profile.name == "dissertation" else 17
    width = profile.width - 2 * padding
    for layer in item.layers:
        y += _text(parts, (padding, y, width), layer.title, size * 0.9, True) + 8
        columns = 4 if layer == item.layers[0] else 3
        cell = (width - 14 * (columns - 1)) / columns
        for offset in range(0, len(layer.nodes), columns):
            row = layer.nodes[offset : offset + columns]
            viewed = [_compact_node(node) for node in row]
            height = max(
                len(_wrap(node.title, cell - 20, size)) * size * 1.24
                + len(_wrap(node.text, cell - 20, size * 0.86)) * size * 1.0664
                + 28
                for node in viewed
            )
            for index, node in enumerate(viewed):
                _card(
                    parts, (padding + index * (cell + 14), y, cell, height), node, size
                )
            y += height + 14
    return y


def _compact_node(node):
    if node.id in COMPACT_NODE_VIEWS:
        view = COMPACT_NODE_VIEWS[node.id]
        return replace(node, title=view.title, text=view.text)
    if node.id == "spec":
        return replace(node, title=COMPACT_NODE_LABELS[node.id], text=node.text)
    return replace(node, text=COMPACT_NODE_LABELS.get(node.id, node.text))


def _connections(parts, edges, boxes):
    paths = []
    for edge in edges:
        first, second = boxes[edge.source], boxes[edge.target]
        if first[1] == second[1]:
            direction = 1 if first[0] < second[0] else -1
            x1 = first[0] + (first[2] if direction == 1 else 0)
            x2 = second[0] + (0 if direction == 1 else second[2])
            middle = first[1] + first[3] / 2
            points = f"{x1:g},{middle:g} {x2:g},{middle:g}"
        else:
            x1, y1 = first[0] + first[2] / 2, first[1] + first[3]
            x2, y2 = second[0] + second[2] / 2, second[1]
            middle = (y1 + y2) / 2
            points = f"{x1:g},{y1:g} {x1:g},{middle:g} {x2:g},{middle:g} {x2:g},{y2:g}"
        paths.append(
            f'<polyline points="{points}" fill="none" stroke="#888" stroke-width="1.2" marker-end="url(#arrow)"/>'
        )
    parts[:0] = paths


def _model_view(parts, item, profile, y):
    padding = profile.padding
    size = 23 if profile.name == "dissertation" else 21
    width = (profile.width - 2 * padding - 32) / 2
    left = MODEL_LEFT
    right = MODEL_RIGHT
    ends = []
    boxes = {}
    for column, nodes in enumerate((left, right)):
        cy = y
        for node in nodes:
            height = (
                len(_wrap(node.title, width - 20, size)) * size * 1.24
                + len(_wrap(node.text, width - 20, size * 0.86)) * size * 1.0664
                + 28
            )
            x = padding + column * (width + 32)
            _card(parts, (x, cy, width, height), node, size)
            boxes[node.id] = (x, cy, width, height)
            cy += height + 28
        ends.append(cy)
    for edge in MODEL_TRACES:
        upper, lower, label = edge.target, edge.source, edge.label
        first, second = boxes[upper], boxes[lower]
        x = first[0] + first[2] / 2
        top = first[1] + first[3]
        parts.append(
            f'<line x1="{x:g}" y1="{second[1]:g}" x2="{x:g}" y2="{top + 1:g}" stroke="#888" marker-end="url(#arrow)"/>'
        )
        _text(parts, (x + 12, top + 3, width / 2 - 18), label, size * 0.72)
    return max(ends)


def _codesign_view(parts, item, profile, y):
    padding = profile.padding
    size = 21 if profile.name == "dissertation" else 19
    width = profile.width - 2 * padding
    role_width = width * 0.20
    cell = (width - role_width) / 5
    headings = CO_DESIGN_HEADINGS[profile.name]
    header = (
        max(len(_wrap(label, cell - 10, size * 0.85)) for label in headings)
        * size
        * 1.054
        + 12
    )
    for index, label in enumerate(headings):
        _text(
            parts,
            (padding + role_width + index * cell + 5, y, cell - 10),
            label,
            size * 0.85,
            True,
        )
    y += header
    roles = CO_DESIGN_ROLES[profile.name]
    labels = CO_DESIGN_CELLS
    if profile.name == "abstract":
        breaks = CO_DESIGN_BREAKS
        labels = tuple(
            tuple(breaks.get(label, label) for label in row) for row in labels
        )
    row_height = (
        max(
            max(len(_wrap(label, cell - 10, size * 0.84)) for label in row)
            for row in labels
        )
        * size
        * 1.042
        + 24
    )
    for role, row in zip(roles, labels, strict=True):
        _text(parts, (padding + 5, y + 10, role_width - 10), role, size * 0.84, True)
        for index, label in enumerate(row):
            x = padding + role_width + index * cell
            _rect(parts, (x, y, cell, row_height))
            _text(parts, (x + 5, y + 10, cell - 10), label, size * 0.84)
        y += row_height
    if profile.name == "abstract":
        y += 8 + _text(parts, (padding, y + 8, width), CO_DESIGN_LEGEND, size * 0.76)
    return y + 14


def _research_view(parts, item, profile, y):
    padding = profile.padding
    size = 22 if profile.name == "dissertation" else 19
    width = profile.width - 2 * padding
    gap = 18
    cell = (width - 2 * gap) / 3
    y += _text(parts, (padding, y, width), RESEARCH_INTRO[0], size * 0.86) + 4
    y += _text(parts, (padding, y, width), RESEARCH_INTRO[1], size * 0.86) + 12
    titles = RESEARCH_COLUMNS
    for index, title in enumerate(titles):
        _text(parts, (padding + index * (cell + gap), y, cell), title, size, True)
    y += size * 1.6
    rows = RESEARCH_ROWS
    row_height = (
        max(len(_wrap(label, cell - 20, size * 0.92)) for row in rows for label in row)
        * size
        * 1.1408
        + 24
    )
    for row in rows:
        for index, label in enumerate(row):
            x = padding + index * (cell + gap)
            _rect(parts, (x, y, cell, row_height), "#fff", GRID)
            _text(parts, (x + 10, y + 10, cell - 20), label, size * 0.92, True)
            if index < 2:
                middle = y + row_height / 2
                parts.append(
                    f'<line x1="{x + cell:g}" y1="{middle:g}" x2="{x + cell + gap - 2:g}" y2="{middle:g}" stroke="#888" marker-end="url(#arrow)"/>'
                )
        y += row_height + 12
    detail = RESEARCH_NOTE
    y += _text(parts, (padding, y, width), detail, size * 0.82) + 10
    return y


def _experiment_view(parts, item, profile, y):
    padding = profile.padding
    size = 22 if profile.name == "dissertation" else 20
    width = profile.width - 2 * padding
    label_width = width * 0.36
    plot_width = (width - label_width - 36) / 2
    rate_x = padding + label_width + 12
    token_x = rate_x + plot_width + 24
    labels = EXPERIMENT_LABELS
    _text(parts, (rate_x, y, plot_width), EXPERIMENT_HEADERS[0], size * 0.86, True)
    _text(parts, (token_x, y, plot_width), EXPERIMENT_HEADERS[1], size * 0.86, True)
    y += size * 2.7
    maximum = max(row.values[0] for row in item.panels[1].rows)
    for index, tokens in enumerate(item.panels[1].rows):
        posthoc = index == 6
        if posthoc:
            parts.append(
                f'<line x1="{padding:g}" y1="{y:g}" x2="{profile.width - padding:g}" y2="{y:g}" stroke="{GRID}"/>'
            )
            y += 12
        label_height = _text(
            parts, (padding, y, label_width), labels[index], size * 0.91
        )
        if not posthoc:
            rate, low, high = item.panels[0].rows[index].values
            _text(parts, (rate_x, y, plot_width), f"{_number(rate)} %", size * 0.87)
            middle = y + size * 1.6
            x1, x2 = rate_x + low / 100 * plot_width, rate_x + high / 100 * plot_width
            parts.append(
                f'<line x1="{x1:g}" y1="{middle:g}" x2="{x2:g}" y2="{middle:g}" stroke="{INK}" stroke-width="2"/>'
            )
            x = rate_x + rate / 100 * plot_width
            parts.append(f'<circle cx="{x:g}" cy="{middle:g}" r="4" fill="{ACCENT}"/>')
        else:
            _text(parts, (rate_x, y, plot_width), "—", size * 0.87)
        _text(parts, (token_x, y, plot_width), _number(tokens.values[0]), size * 0.87)
        _rect(
            parts,
            (token_x, y + size * 1.4, tokens.values[0] / maximum * plot_width, 10),
            ACCENT if posthoc else INK,
            "none",
        )
        y += max(label_height, size * 1.4 + 10) + 13
    note = EXPERIMENT_RECODING_NOTE
    y += _text(parts, (padding, y, width), note, size * 0.76) + 6
    return y


def _number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _bars(parts, panel, profile, y):
    padding = profile.padding
    size = 20 if profile.name == "dissertation" else 16
    width = profile.width - 2 * padding
    stacked = panel.kind == "stacked"
    label_width = width * 0.35 if stacked else width * 0.40
    plot_width = width * (0.30 if stacked else 0.36)
    plot_x = padding + label_width + 10
    detail_x = plot_x + plot_width + 12
    detail_width = profile.width - padding - detail_x
    maximum = (
        100
        if panel.unit == "%"
        else max(sum(row.values) if stacked else max(row.values) for row in panel.rows)
    )
    maximum = maximum or 1
    for row in panel.rows:
        label = (
            row.label.replace(": Claude Code", " · CC")
            .replace(": mini-swe-agent", " · MSA")
            .replace(": Codex", " · Codex")
        )
        label_height = _text(
            parts, (padding, y, label_width - 8), label, size * 0.91, True
        )
        annotation = row.annotation.replace("Формальная семантика; ", "✓ · ").replace(
            "Нет формальной семантики; читают все", "— · все"
        )
        if stacked:
            value = annotation
        elif panel.kind == "interval":
            value = f"{_number(row.values[0])} %"
        elif panel.kind == "range":
            value = f"{_number(row.values[0])}–{_number(row.values[1])} {panel.unit}"
        else:
            value = f"{_number(row.values[0])} {panel.unit}"
        detail_height = (
            _text(parts, (detail_x, y, detail_width), value, size * 0.82)
            if value
            else 0
        )
        height = max(label_height, detail_height, size * 1.3)
        middle = y + height / 2
        if stacked:
            x = plot_x
            for index, part in enumerate(row.values):
                segment = part / maximum * plot_width
                if segment:
                    _rect(
                        parts,
                        (x, middle - 8, segment, 16),
                        (INK, "#999", ACCENT)[index % 3],
                        "none",
                    )
                x += segment
        elif panel.kind in {"range", "interval"}:
            low, high = row.values[-2:]
            x1, x2 = (
                plot_x + low / maximum * plot_width,
                plot_x + high / maximum * plot_width,
            )
            parts.append(
                f'<line x1="{x1:g}" y1="{middle:g}" x2="{x2:g}" y2="{middle:g}" stroke="{INK}" stroke-width="3"/>'
            )
            for x in (x1, x2):
                parts.append(
                    f'<circle cx="{x:g}" cy="{middle:g}" r="3" fill="{ACCENT}"/>'
                )
        else:
            _rect(
                parts,
                (plot_x, middle - 8, row.values[0] / maximum * plot_width, 16),
                INK,
                "none",
            )
        y += height + 10
    if stacked:
        y += _text(parts, (padding, y, width), " · ".join(panel.columns), size * 0.8)
    elif panel.kind == "range" and panel.columns:
        y += _text(
            parts,
            (padding, y, width),
            "Левый конец: " + panel.columns[0] + "; правый: " + panel.columns[1],
            size * 0.8,
        )
        y += _text(
            parts,
            (padding, y, width),
            "CC — Claude Code; MSA — mini-swe-agent",
            size * 0.75,
        )
    return y + 8


def _matrix(parts, panel, profile, y):
    padding = profile.padding
    size = 20 if profile.name == "dissertation" else 17
    width = profile.width - 2 * padding
    label_width = width * (0.35 if panel.kind == "evidence" else 0.27)
    cell = (width - label_width) / len(panel.columns)
    short = EVIDENCE_COLUMN_LABELS
    headings = [short.get(label, label) for label in panel.columns]
    header = (
        max(len(_wrap(label, cell - 6, size * 0.78)) for label in headings)
        * size
        * 0.9672
        + 10
    )
    for index, label in enumerate(headings):
        _text(
            parts,
            (padding + label_width + index * cell + 3, y, cell - 6),
            label,
            size * 0.78,
            True,
        )
    y += header
    for row in panel.rows:
        label = row.label
        height = max(
            len(_wrap(label, label_width - 10, size * 0.86)) * size * 1.0664 + 8,
            size * 1.6,
        )
        _text(parts, (padding, y + 4, label_width - 10), label, size * 0.86)
        for index, value in enumerate(row.values):
            x = padding + label_width + index * cell
            fill = (
                ("#fff", "#ddd", "#aaa", "#777", "#383838")[int(value)]
                if panel.kind == "heatmap"
                else "#fff"
            )
            _rect(parts, (x, y, cell - 2, height - 4), fill)
            mark = (
                _number(value)
                if panel.kind == "heatmap"
                else {2: "●", 1: "◐", 0: "—", -1: "○"}[value]
            )
            color = "#fff" if panel.kind == "heatmap" and value >= 3 else INK
            parts.append(
                f'<text x="{x + cell / 2:g}" y="{y + height / 2 + size * 0.3:g}" text-anchor="middle" font-size="{size:g}" fill="{color}">{mark}</text>'
            )
        y += height + 5
    return y + 10


def _scatter(parts, panel, profile, y):
    padding = profile.padding
    size = 20 if profile.name == "dissertation" else 16
    width = profile.width - 2 * padding
    height = width * 0.31
    _rect(parts, (padding, y, width, height))
    for index in range(1, 4):
        x = padding + width * index / 4
        parts.append(
            f'<line x1="{x:g}" y1="{y:g}" x2="{x:g}" y2="{y + height:g}" stroke="{GRID}"/>'
        )
    for index, row in enumerate(panel.rows, 1):
        x = padding + (row.values[0] + 0.2) / 4.1 * width
        cy = y + height - (row.values[1] + 0.4) / 5 * height
        color = ACCENT if row.values[2] == 2 else INK
        parts.append(
            f'<circle cx="{x:g}" cy="{cy:g}" r="{size * 0.55:g}" fill="#fff" stroke="{color}"/>'
        )
        parts.append(
            f'<text x="{x:g}" y="{cy + size * 0.22:g}" font-size="{size * 0.64:g}" text-anchor="middle">{index}</text>'
        )
    y += height + 10
    y += _text(parts, (padding, y, width), MAP_AXES, size * 0.9) + 10
    cell = (width - 20) / 2
    for offset in range(0, len(panel.rows), 2):
        row = panel.rows[offset : offset + 2]
        height = (
            max(
                len(_wrap(f"{offset + i + 1}. {r.label}", cell, size * 0.86))
                for i, r in enumerate(row)
            )
            * size
            * 1.0664
            + 5
        )
        for index, value in enumerate(row):
            _text(
                parts,
                (padding + index * (cell + 20), y, cell),
                f"{offset + index + 1}. {value.label}",
                size * 0.86,
            )
        y += height
    return y


def _timeline(parts, panel, profile, y):
    padding = profile.padding
    size = 20 if profile.name == "dissertation" else 17
    width = (profile.width - 2 * padding - 24) / 2
    ends = []
    for lane, title in enumerate(panel.columns):
        x = padding + lane * (width + 24)
        cy = y + _text(parts, (x, y, width), title, size, True) + 12
        start = cy
        for row in sorted(
            (row for row in panel.rows if row.values[1] == lane),
            key=lambda row: row.values[0],
        ):
            _text(parts, (x, cy, 52), str(int(row.values[0])), size * 0.8, True)
            parts.append(
                f'<circle cx="{x + 59:g}" cy="{cy + size * 0.55:g}" r="4" fill="{INK if lane == 0 else ACCENT}"/>'
            )
            cy += _text(parts, (x + 72, cy, width - 72), row.label, size * 0.86) + 12
        parts.insert(
            0,
            f'<line x1="{x + 59:g}" y1="{start:g}" x2="{x + 59:g}" y2="{cy - 12:g}" stroke="{GRID}"/>',
        )
        ends.append(cy)
    return max(ends)


def render_svg(item, profile):
    validate_illustration(item)
    parts = []
    width = profile.width - 2 * profile.padding
    y = profile.padding
    title_size = profile.font_size * (1.12 if profile.name == "dissertation" else 1.0)
    y += _text(parts, (profile.padding, y, width), item.title, title_size, True) + 18
    if isinstance(item, Diagram):
        renderers = {
            "model-m": _model_view,
            "research-structure": _research_view,
            "co-design": _codesign_view,
            "llm-approaches": _layered_view,
            "transformations": _layered_view,
        }
        y = renderers.get(item.name, _diagram)(parts, item, profile, y)
    elif item.name == "exp-results":
        y = _experiment_view(parts, item, profile, y)
    else:
        renderers = {
            "heatmap": _matrix,
            "evidence": _matrix,
            "scatter": _scatter,
            "timeline": _timeline,
        }
        for panel in item.panels:
            y += (
                _text(
                    parts,
                    (profile.padding, y, width),
                    panel.title,
                    profile.font_size * 0.9,
                    True,
                )
                + 10
            )
            y = renderers.get(panel.kind, _bars)(parts, panel, profile, y) + 10
    if item.note and item.name not in {
        "model-m",
        "co-design",
        "research-structure",
        "exp-results",
    }:
        note = item.note
        y += (
            _text(parts, (profile.padding, y, width), note, profile.font_size * 0.72)
            + 12
        )
    height = y + profile.padding
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{profile.width}" height="{height:g}" viewBox="0 0 {profile.width} {height:g}" data-profile="{profile.name}" role="img">'
        f'<title>{escape(item.title)}</title><defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6" fill="#757575"/></marker></defs>'
        f'<rect width="100%" height="100%" fill="white"/><g font-family="{FONT}, serif" fill="{INK}">'
        + "".join(parts)
        + "</g></svg>\n"
    )


def _research_structure(root):
    from .passport import PASSPORT
    from .traces import load_trace_graph

    graph = load_trace_graph(root)
    goal = Node(PASSPORT.goal.id, "Цель", PASSPORT.goal.text)
    tasks = tuple(
        Node(item.id, f"Задача {i}", item.text)
        for i, item in enumerate(PASSPORT.tasks, 1)
    )
    chapters = tuple(Node(n.id, n.label) for n in graph.nodes if n.kind == "chapter")
    positions = tuple(
        Node(item.id, f"Положение {i}", item.text)
        for i, item in enumerate(PASSPORT.positions, 1)
    )
    lemmas = tuple(
        Node(n.id, n.label, role="accent") for n in graph.nodes if n.kind == "lemma"
    )
    layers = (
        Layer("goal", RESEARCH_HEADINGS["goal"], (goal,)),
        Layer("tasks", RESEARCH_HEADINGS["tasks"], tasks),
        Layer("chapters", RESEARCH_HEADINGS["chapters"], chapters),
        Layer("proof", RESEARCH_HEADINGS["proof"], lemmas),
        Layer("positions", RESEARCH_HEADINGS["positions"], positions),
        Layer("methods", RESEARCH_HEADINGS["methods"], RESEARCH_ADDITIONS),
    )
    identifiers = {n.id for layer in layers for n in layer.nodes}
    edges = tuple(
        Edge(e.source, e.target)
        for e in graph.edges
        if e.source in identifiers and e.target in identifiers
    )
    return layers, edges


def _experiment_panels(metrics):
    success, tokens = [], []
    for index, (key, label) in enumerate(CONDITIONS):
        stats = metrics["series1" if index < 3 else "series2"]["by_condition"][key]
        success.append(
            ChartRow(
                label,
                (stats["rate"] * 100, stats["ci"][0] * 100, stats["ci"][1] * 100),
                f"{stats['pass']}/{stats['n']}",
            )
        )
        tokens.append(ChartRow(label, (stats["review_tokens_median"],)))
    compact = metrics["compactness"]["conditions"]["K_C_dsl"]
    tokens.append(
        ChartRow(
            "ADSL-K: текстовое перекодирование",
            (compact["compact_median"],),
            f"{compact['records']} сохранённых программ; post-hoc",
        )
    )
    return (
        Panel(EXPERIMENT_PANEL_TITLES[0], "interval", tuple(success), unit="%"),
        Panel(EXPERIMENT_PANEL_TITLES[1], "bar", tuple(tokens), unit="лексем"),
    )


def _heatmap_panels(metrics):
    panels = []
    short = CONDITION_SHORT_LABELS
    for number in (1, 2):
        series = metrics[f"series{number}"]
        tasks = tuple(sorted(series["by_task"]))
        conditions = CONDITIONS[:3] if number == 1 else CONDITIONS[3:]
        rows = tuple(
            ChartRow(
                short[key],
                tuple(int(series["by_task"][t][key].split("/")[0]) for t in tasks),
            )
            for key, label in conditions
        )
        panels.append(
            Panel(
                f"Серия {number}: правильные решения из четырёх", "heatmap", rows, tasks
            )
        )
    return tuple(panels)


def build_registry(root):
    """Разрешить ссылки на паспорт и живые данные; прежние сводки не менять."""
    from .metrics import load_metrics

    root = Path(root)
    metrics = load_metrics(root)
    registry = []
    for item in ILLUSTRATIONS:
        if item.binding == "research_structure":
            layers, edges = _research_structure(root)
            item = replace(item, layers=layers, edges=edges)
        elif item.binding == "experiment_results":
            compact = metrics["compactness"]["conditions"]["K_C_dsl"]
            sensitivity = metrics["sensitivity"]["both"]["by_condition"]
            counts = "; ".join(
                f"{sensitivity[key]['pass']}/{sensitivity[key]['n']}"
                for key, _ in CONDITIONS[3:]
            )
            note = EXPERIMENT_NOTE_TEMPLATE.format(
                total=metrics["total_runs"],
                records=compact["records"],
                median=compact["compact_median"],
                counts=counts,
            )
            item = replace(item, panels=_experiment_panels(metrics), note=note)
        elif item.binding == "experiment_heatmap":
            item = replace(item, panels=_heatmap_panels(metrics), note=HEATMAP_NOTE)
        elif item.binding == "experiment_design":
            text = f"Полных: {len(metrics['series1']['by_task'])}; кратких: {len(metrics['series2']['by_task'])}"
            layers = tuple(
                replace(
                    layer,
                    nodes=tuple(
                        replace(node, text=text) if node.id == "task" else node
                        for node in layer.nodes
                    ),
                )
                for layer in item.layers
            )
            item = replace(
                item,
                layers=layers,
                note=f"Число прогонов двух серий: {metrics['total_runs']}. Протоколы зафиксированы до запуска.",
            )
        validate_illustration(item)
        registry.append(item)
    return tuple(registry)


def render_illustrations(root, output_dir):
    """Создать SVG и PNG каждой схемы отдельно для dissertation/abstract."""
    output_dir = Path(output_dir)
    outputs = []
    registry = build_registry(root)
    geometries = []
    for profile in PROFILES:
        destination = output_dir / profile.name
        destination.mkdir(parents=True, exist_ok=True)
        records = []
        for item in registry:
            svg = destination / f"{item.name}.svg"
            document = render_svg(item, profile)
            svg.write_text(document, encoding="utf-8")
            tree = ET.fromstring(document)
            viewport = [float(value) for value in tree.attrib["viewBox"].split()]
            bounds = [
                {
                    "kind": element.tag.split("}")[-1],
                    "box": [
                        float(value) for value in element.attrib["data-bounds"].split()
                    ],
                }
                for element in tree.iter()
                if "data-bounds" in element.attrib
            ]
            records.append(
                {
                    "name": item.name,
                    "svg": svg.name,
                    "png": svg.with_suffix(".png").name,
                    "width": viewport[2],
                    "height": viewport[3],
                    "padding": profile.padding,
                    "bounds": bounds,
                }
            )
            outputs.append(svg)
        geometry = destination / "geometry.json"
        geometry.write_text(
            json.dumps(
                {
                    "profile": profile.name,
                    "font_size": profile.font_size,
                    "measurement": "layout_bounds_conservative_text_estimate",
                    "figures": records,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        geometries.append(geometry)
    with tempfile.TemporaryDirectory(prefix="thesis-figures-") as directory:
        wrapper = Path(directory) / "figure.typ"
        for svg in tuple(outputs):
            escaped = str(svg.resolve()).replace("\\", "\\\\").replace('"', '\\"')
            wrapper.write_text(
                '#set page(width: auto, height: auto, margin: 0pt)\n#image("'
                + escaped
                + '")\n',
                encoding="utf-8",
            )
            png = svg.with_suffix(".png")
            subprocess.run(
                [
                    "typst",
                    "compile",
                    "--root",
                    "/",
                    "--format",
                    "png",
                    "--ppi",
                    "180",
                    str(wrapper),
                    str(png),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            outputs.append(png)
    return outputs + geometries

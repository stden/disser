#!/usr/bin/env python3
"""Generate vector diagrams, compile the A4 Typst deck, and render previews."""

import argparse
import hashlib
import html
import json
import re
import struct
import subprocess
import sys
import textwrap
import xml.etree.ElementTree as ET
from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from math import atan2, cos, pi, sin
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY))

from tools.thesis_dsl.education import COMPETENCY_ROWS  # noqa: E402
from tools.thesis_dsl.loyalty import BASE_RULE, bonus, boundary_rows  # noqa: E402
from tools.thesis_dsl.metrics import load_metrics  # noqa: E402
from tools.thesis_dsl.passport import METADATA, PASSPORT  # noqa: E402
from tools.thesis_dsl.pilot import PILOT  # noqa: E402

ROOT = REPOSITORY / "presentation"
NAVY = "#142D45"
TEAL = "#137D82"
CORAL = "#D75C4A"
GRAY = "#526678"
LINE = "#D4DEE3"
PALE = "#EEF3F4"
MINT = "#E3F1EE"
ROSE = "#F9EAE5"
WHITE = "#FFFFFF"
FONT = "Arial"
MATH_FONT = "Times New Roman"
SVG_PADDING = 28
VIEWBOX = f"{-SVG_PADDING} {-SVG_PADDING} {1200 + 2 * SVG_PADDING} {550 + 2 * SVG_PADDING}"
DATA_SOURCES = (
    "experiment/results/runs.jsonl",
    "experiment/results/runs_k.jsonl",
    "experiment/results/sensitivity_k.json",
    "experiment/derived/compactness.json",
    "tools/thesis_dsl/passport.py",
    "tools/thesis_dsl/pilot.py",
    "tools/thesis_dsl/education.py",
)
METRICS = load_metrics(REPOSITORY)


def percentage(rate):
    return int((Decimal(str(rate)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def number(value):
    return f"{value:g}".replace(".", ",")


def text(parts, at, content, style=None):
    settings = {"size": 27, "fill": NAVY, "weight": 400, "anchor": "start"}
    settings.update(style or {})
    lines = content.split("\n")
    spans = "".join(
        f'<tspan x="{at[0]}" dy="{0 if i == 0 else settings["size"] * 1.25}">{html.escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )
    symbols = [
        ("Lᴅ", "L", "D"), ("Lᴘ", "L", "P"), ("Lₛ", "L", "S"),
        ("Dη", "D", "η"), ("Pη", "P", "η"), ("Sη", "S", "η"),
        ("Affη", "Aff", "η"), ("Iₖ", "I", "k"), ("Oₖ", "O", "k"),
        ("preₖ", "pre", "k"), ("postₖ", "post", "k"),
        ("stopₖ", "stop", "k"), ("Aₖ", "A", "k"), ("Nₖ", "N", "k"),
        ("σ₀", "σ", "0"), ("σ₁", "σ", "1"),
        ("Φ_D", "Φ", "D"), ("Φ_P", "Φ", "P"), ("Φ_S", "Φ", "S"), ("Φ_hard", "Φ", "hard"),
    ]
    for symbol, base, subscript in symbols:
        spans = spans.replace(symbol,
            f'<tspan font-family="{MATH_FONT}" font-style="italic">{base}'
            f'<tspan baseline-shift="sub" font-size="65%">{subscript}</tspan></tspan>')
    family = settings.get("font", MATH_FONT if content in ("δ", "a", "b", "c", "d", "T − 1", "T", "T + 1") else FONT)

    parts.append(
        f'<text x="{at[0]}" y="{at[1]}" font-family="{family}" '
        f'font-size="{settings["size"]}" font-weight="{settings["weight"]}" '
        f'fill="{settings["fill"]}" text-anchor="{settings["anchor"]}">{spans}</text>'
    )


def rect(parts, box, fill, stroke=None, radius=18):
    x, y, width, height = box
    parts.append(
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke or fill}" stroke-width="2"/>'
    )


def circle(parts, at, radius, fill, stroke=None):
    parts.append(
        f'<circle cx="{at[0]}" cy="{at[1]}" r="{radius}" fill="{fill}" '
        f'stroke="{stroke or fill}" stroke-width="3"/>'
    )


def path(parts, points, color=LINE, dashed=False, width=4):
    pairs = " ".join(f"{x},{y}" for x, y in points)
    parts.append(
        f'<polyline points="{pairs}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" '
        f'stroke-dasharray="{"10 9" if dashed else "none"}"/>'
    )


def arrow(parts, points, color=NAVY, dashed=False, width=4):
    path(parts, points, color, dashed, width)
    x, y = points[-1]
    before_x, before_y = points[-2]
    angle = atan2(y - before_y, x - before_x)
    wings = [(x - 15 * cos(angle + offset), y - 15 * sin(angle + offset)) for offset in (-pi / 7, pi / 7)]
    points_attr = " ".join(f"{px:.1f},{py:.1f}" for px, py in [(x, y), *wings])
    parts.append(f'<polygon points="{points_attr}" fill="{color}"/>')


def card(parts, box, title, caption, color=TEAL):
    x, y, width, height = box
    rect(parts, box, WHITE, LINE)
    rect(parts, (x, y, 7, height), color, radius=3)
    text(parts, (x + 27, y + 43), title, {"size": 30, "weight": 700, "fill": color})
    if caption:
        text(parts, (x + 27, y + 83), caption, {"size": 23, "fill": GRAY})


def label(parts, at, content, color=TEAL, size=23):
    text(parts, at, content, {"fill": color, "size": size, "weight": 700})


def person(parts, at, color=TEAL):
    x, y = at
    circle(parts, (x, y - 21), 23, "none", color)
    parts.append(f'<path d="M {x-43},{y+47} Q {x-43},{y+5} {x},{y+5} Q {x+43},{y+5} {x+43},{y+47}" fill="none" stroke="{color}" stroke-width="6"/>')


def document(parts, box, color=TEAL):
    x, y, width, height = box
    rect(parts, box, WHITE, color, 10)
    for offset, length in [(25, 0.64), (45, 0.75), (65, 0.54)]:
        path(parts, [(x + 17, y + offset), (x + width * length, y + offset)], color, width=4)


def slide_01():
    p = []
    for center, fill in [((170, 195), MINT), ((600, 195), ROSE), ((1030, 195), PALE)]:
        circle(p, center, 115, fill)
    person(p, (170, 185), TEAL)
    for at in [(560, 170), (640, 170), (600, 225)]:
        circle(p, at, 13, CORAL)
    path(p, [(560, 170), (640, 170), (600, 225), (560, 170)], CORAL, width=5)
    rect(p, (961, 143, 138, 100), WHITE, NAVY, 12)
    text(p, (1030, 208), "</>", {"size": 51, "fill": NAVY, "weight": 700, "anchor": "middle"})
    arrow(p, [(300, 195), (465, 195)], TEAL, width=6)
    arrow(p, [(735, 195), (900, 195)], CORAL, width=6)
    for x, title, caption in [(170, "Эксперт", "Предметный смысл"), (600, "Общее знание", "Модель и язык"), (1030, "Программа", "Проверяемый артефакт")]:
        text(p, (x, 350), title, {"size": 34, "weight": 700, "anchor": "middle"})
        text(p, (x, 390), caption, {"size": 24, "fill": GRAY, "anchor": "middle"})
    rect(p, (120, 450, 960, 64), PALE)
    text(p, (600, 491), "Согласовать смысл  →  задать границы  →  проверить результат", {"size": 26, "anchor": "middle"})
    return p


def slide_02():
    p = []
    card(p, (15, 70, 450, 270), "Предметное правило", "«За покупку свыше порога\nначисляется повышенный\nбонус»", TEAL)
    card(p, (735, 70, 450, 270), "Реализация", "if amount >= threshold:\n    rate = high_rate", NAVY)
    text(p, (600, 224), "?", {"size": 120, "fill": CORAL, "weight": 700, "anchor": "middle"})
    path(p, [(492, 115), (545, 365), (655, 115), (708, 365)], CORAL, True, 3)
    for x, title in [(15, "Термины"), (425, "Граничные случаи"), (835, "Скрытые соглашения")]:
        rect(p, (x, 420, 350, 80), ROSE)
        text(p, (x + 175, 469), title, {"size": 26, "weight": 700, "anchor": "middle", "fill": CORAL})
    return p


def slide_03():
    p = []
    path(p, [(255, 130), (945, 130), (600, 435), (255, 130)], LINE, width=4)
    card(p, (10, 35, 390, 170), "Эксперт", "Значения понятий\nГраничные решения", TEAL)
    card(p, (800, 35, 390, 170), "Программист", "Конструкции и типы\nИсполнение и проверки", NAVY)
    card(p, (410, 350, 390, 170), "ИИ-ассистент", "Предложения и генерация\nПоиск несоответствий", CORAL)
    rect(p, (440, 123, 320, 146), MINT, TEAL)
    text(p, (600, 182), "Общая модель", {"size": 34, "weight": 700, "anchor": "middle"})
    text(p, (600, 225), "Смысл · связи · версии", {"size": 23, "anchor": "middle", "fill": GRAY})
    arrow(p, [(400, 130), (440, 180)], TEAL)
    arrow(p, [(800, 130), (760, 180)], NAVY)
    arrow(p, [(600, 350), (600, 269)], CORAL, True)
    label(p, (60, 292), "Принимает предметные решения", TEAL, 22)
    label(p, (807, 292), "Формализует решения", NAVY, 22)
    return p


def slide_04():
    p = []
    text(p, (600, 35), "M = ⟨Lᴅ, Lᴘ, Lₛ, Φ, Ψ⟩", {"font": MATH_FONT, "size": 37, "weight": 700, "anchor": "middle"})
    levels = [
        (65, "Lᴅ", "Предметные понятия", "Клиент · покупка · политика", MINT, TEAL),
        (165, "Lᴘ", "Сценарии P и навыки K", "Цели · условия · контракты действий", ROSE, CORAL),
        (265, "Lₛ", "Программные конструкции", "Типы · шаблоны · интерпретаторы", PALE, NAVY),
        (365, "Art", "Программные артефакты", "Код · тесты · документация", MINT, TEAL),
    ]
    for y, code, title, caption, fill, color in levels:
        rect(p, (105, y, 880, 85), fill)
        text(p, (140, y + 58), code, {"font": MATH_FONT, "size": 40, "weight": 700, "fill": color})
        text(p, (295, y + 34), title, {"size": 29, "weight": 700})
        text(p, (295, y + 67), caption, {"size": 22, "fill": GRAY})
    for y, symbol in [(150, "Φ_D"), (250, "Φ_P"), (350, "Φ_S")]:
        arrow(p, [(550, y + 15), (550, y)], TEAL, width=3)
        text(p, (1030, y + 14), symbol, {"font": MATH_FONT, "size": 28, "fill": TEAL})
    rect(p, (105, 475, 1000, 60), NAVY)
    text(p, (605, 515), "Lᴘ = P ∪ K,  P ∩ K = ∅   ·   Ψ: версии и происхождение", {"font": MATH_FONT, "size": 29, "fill": WHITE, "anchor": "middle"})
    return p


def slide_05():
    p = []
    text(p, (600, 50), "k = ⟨p, Iₖ, Oₖ, preₖ, Aₖ, postₖ, stopₖ⟩", {"font": MATH_FONT, "size": 36, "weight": 700, "anchor": "middle"})
    card(p, (10, 176, 230, 156), "Вход Iₖ", "Сценарий p\nТипы и версии", TEAL)
    rect(p, (315, 118, 560, 270), PALE, LINE)
    steps = [(340, "pre", "Запуск"), (518, "A", "Действия"), (696, "post", "Приёмка")]
    for x, symbol, caption in steps:
        circle(p, (x + 65, 217), 53, WHITE, TEAL if symbol != "post" else CORAL)
        text(p, (x + 65, 229), symbol, {"size": 34, "weight": 700, "anchor": "middle"})
        text(p, (x + 65, 313), caption, {"size": 23, "anchor": "middle"})
    arrow(p, [(240, 250), (315, 250)], TEAL)
    arrow(p, [(875, 250), (950, 250)], TEAL)
    card(p, (950, 176, 240, 156), "Выход Oₖ", "Артефакты\nПротокол", CORAL)
    path(p, [(595, 388), (595, 435)], GRAY, width=3)
    rect(p, (245, 435, 710, 90), ROSE)
    text(p, (600, 471), "stopₖ: конечный бюджет попыток Nₖ", {"size": 28, "weight": 700, "anchor": "middle"})
    text(p, (600, 507), "Вопрос эксперту при содержательном пробеле", {"size": 24, "anchor": "middle", "fill": GRAY})
    return p


def slide_06():
    p = []
    rule = BASE_RULE
    rows = boundary_rows(rule)
    strict = [row.expected for row in rows]
    inclusive_rule = replace(rule, threshold=rule.threshold-1)
    inclusive = [bonus(row.amount, inclusive_rule) for row in rows]
    parameters = (("T", rule.threshold), ("q₀", rule.base_rate),
                  ("q₁", rule.high_rate), ("Q", rule.denominator))
    for x, (symbol, value) in zip((35, 340, 645, 950), parameters, strict=True):
        content = f"{symbol} = {value:,}".replace(",", " ")
        rect(p, (x, 5, 215, 58), PALE)
        text(p, (x + 107, 43), content, {"font": MATH_FONT, "size": 25, "weight": 700, "anchor": "middle"})
    text(p, (600, 91), "Контрольные расчётные точки T − 1, T, T + 1", {"size": 21, "anchor": "middle", "fill": GRAY})
    xcoords = [210, 580, 950]
    lower, higher = strict[1], inclusive[1]
    ycoords = {value: 376 - (value-lower)*226/max(1, higher-lower)
               for value in {*strict, *inclusive}}
    rect(p, (505, 95, 150, 350), ROSE)
    for value, ypos in [(lower, 376), (higher, 150)]:
        path(p, [(130, ypos), (1035, ypos)], LINE, True, 2)
        text(p, (105, ypos + 9), str(value), {"size": 24, "fill": GRAY, "anchor": "end"})
    arrow(p, [(130, 425), (1075, 425)], GRAY, width=3)
    arrow(p, [(130, 425), (130, 93)], GRAY, width=3)
    text(p, (135, 92), "Бонус", {"size": 21, "fill": GRAY})
    path(p, [(x, ycoords[v]) for x, v in zip(xcoords, inclusive, strict=True)], TEAL, width=6)
    path(p, [(x, ycoords[v]) for x, v in zip(xcoords, strict, strict=True)], NAVY, True, 6)
    for x, value in zip(xcoords, strict, strict=True):
        circle(p, (x, ycoords[value]), 10, NAVY)
    text(p, (210, 350), str(strict[0]), {"size": 28, "weight": 700, "anchor": "middle"})
    circle(p, (580, 150), 12, TEAL)
    rect(p, (610, 105, 235, 62), WHITE)
    text(p, (630, 147), f"≥  →  {higher}", {"size": 31, "weight": 700, "fill": TEAL})
    rect(p, (610, 327, 235, 62), WHITE)
    text(p, (630, 370), f">  →  {lower}", {"size": 31, "weight": 700})
    for x, content in zip(xcoords, ["T − 1", "T", "T + 1"], strict=True):
        text(p, (x, 463), content, {"size": 26, "weight": 700, "anchor": "middle"})
    text(p, (600, 523), "В частичной σ₀ равенство открыто: обе интерпретации допустимы", {"size": 25, "anchor": "middle", "fill": CORAL})
    return p


def slide_07():
    p = []
    nodes = [(80, 58, "01", "Понятия"), (470, 12, "02", "Сценарии"), (860, 58, "03", "Абстрактный\nсинтаксис"), (675, 360, "04", "Конкретный\nсинтаксис"), (275, 360, "05", "Проверки")]
    for points in [[(325, 128), (470, 90)], [(715, 90), (860, 128)], [(990, 228), (845, 360)], [(675, 440), (520, 440)], [(340, 360), (205, 228)]]:
        arrow(p, points, TEAL, width=4)
    for x, y, num, content in nodes:
        rect(p, (x, y, 245, 160), WHITE, LINE)
        label(p, (x + 22, y + 42), num, CORAL, 29)
        text(p, (x + 22, y + 89), content, {"size": 28, "weight": 700})
    circle(p, (596, 262), 87, MINT)
    text(p, (596, 245), "Эксперт +", {"size": 26, "weight": 700, "anchor": "middle"})
    text(p, (596, 281), "программист", {"size": 26, "weight": 700, "anchor": "middle"})
    text(p, (596, 318), "ИИ готовит варианты", {"size": 20, "fill": GRAY, "anchor": "middle"})
    return p


def slide_08():
    p = []
    text(p, (35, 40), "Dη — граф влияния конкретного изменения", {"size": 27, "weight": 700})
    arrows = [([(150, 240), (350, 135)], TEAL), ([(150, 260), (350, 365)], CORAL), ([(440, 135), (680, 242)], TEAL), ([(440, 365), (680, 278)], CORAL), ([(770, 260), (955, 260)], CORAL)]
    for points, color in arrows:
        arrow(p, points, color, width=6)
    for center, symbol, fill, color in [((100, 250), "δ", PALE, NAVY), ((395, 125), "a", MINT, TEAL), ((395, 375), "b", ROSE, CORAL), ((725, 260), "c", ROSE, CORAL), ((1010, 260), "d", ROSE, CORAL)]:
        circle(p, center, 49, fill, color)
        text(p, (center[0], center[1] + 12), symbol, {"size": 36, "weight": 700, "anchor": "middle", "fill": color})
    label(p, (275, 68), "Параметрический путь", TEAL, 23)
    label(p, (262, 461), "Семантический путь", CORAL, 23)
    text(p, (900, 386), "Есть оба пути → Sη", {"size": 26, "weight": 700, "anchor": "middle", "fill": CORAL})
    rect(p, (30, 492, 520, 53), MINT)
    rect(p, (580, 492, 590, 53), ROSE)
    text(p, (290, 526), "Pη = Affη ∖ Sη", {"size": 27, "weight": 700, "anchor": "middle", "fill": TEAL})
    text(p, (875, 526), "Sη: смысл требует согласования", {"size": 26, "weight": 700, "anchor": "middle", "fill": CORAL})
    return p


def slide_09():
    p = []
    rect(p, (12, 40, 515, 330), PALE, LINE)
    label(p, (43, 85), "ОБЛАСТЬ ЗАПИСИ ГЕНЕРАТОРА", NAVY, 23)
    card(p, (45, 132, 450, 180), "Генератор → кандидат", "Код и разрешённые артефакты\nИсправление по протоколу", NAVY)
    rect(p, (685, 40, 503, 330), MINT, TEAL)
    label(p, (720, 85), "ЗАЩИЩЁННЫЙ КОНТУР", TEAL, 23)
    for y, content in [(140, "Принятая спецификация"), (211, "Инварианты и оракул"), (282, "Условия приёмки")]:
        rect(p, (725, y, 423, 54), WHITE)
        text(p, (936, y + 35), content, {"size": 26, "anchor": "middle"})
    arrow(p, [(527, 240), (685, 240)], TEAL, width=5)
    text(p, (608, 211), "Проверка", {"size": 22, "fill": TEAL, "anchor": "middle"})
    path(p, [(550, 120), (660, 120)], CORAL, True, 3)
    path(p, [(590, 103), (620, 137)], CORAL, width=5)
    path(p, [(620, 103), (590, 137)], CORAL, width=5)
    for x, content in [(12, "Независимый\nоракул"), (415, "Мутационная\nпроверка"), (818, "Регенерация\nпосле слияния")]:
        rect(p, (x, 419, 370, 105), WHITE, LINE)
        text(p, (x + 185, 461), content, {"size": 26, "anchor": "middle", "weight": 700})
    return p


def slide_10():
    p = []
    rect(p, (365, 16, 470, 105), NAVY)
    text(p, (600, 61), "Generate(spec, context)", {"size": 31, "fill": WHITE, "weight": 700, "anchor": "middle"})
    text(p, (600, 98), "Конечный бюджет и фиксированное основание", {"size": 20, "fill": WHITE, "anchor": "middle"})
    outcomes = [(15, "Done", "Принят кандидат\nи протокол проверки", TEAL, "✓"), (315, "Ask", "Требуется решение\nэксперта", CORAL, "?"), (615, "Reject", "Установлено\nнарушение", NAVY, "×"), (915, "Unknown", "Бюджет исчерпан\nили проверка недоступна", GRAY, "…")]
    for x, title, caption, color, icon in outcomes:
        arrow(p, [(600, 121), (600, 175), (x + 135, 175), (x + 135, 235)], color, width=3)
        rect(p, (x, 235, 270, 280), WHITE, LINE)
        circle(p, (x + 135, 296), 36, MINT if title == "Done" else PALE)
        text(p, (x + 135, 309), icon, {"size": 42, "fill": color, "weight": 700, "anchor": "middle"})
        text(p, (x + 135, 383), title, {"size": 38, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 135, 433), caption, {"size": 22, "anchor": "middle", "fill": GRAY})
    return p


def slide_11():
    p = []
    first, second = METRICS["series1"], METRICS["series2"]
    for x, series, title, conditions, color in [
        (15, first, "Серия 1 · полная постановка", "12 задач × 3 условия × 2 модели × 2 повтора", NAVY),
        (625, second, "Серия 2 · краткая постановка", "10 задач × 3 условия × 2 модели × 2 повтора", TEAL),
    ]:
        rect(p, (x, 12, 560, 345), WHITE, LINE)
        text(p, (x + 26, 59), title, {"size": 26, "weight": 700, "fill": color})
        text(p, (x + 280, 174), str(series["n_runs"]), {"size": 100, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 280, 227), conditions, {"size": 21, "anchor": "middle"})
    for x, key, title in [(45, "A_python", "Python"), (220, "B_spec", "Текст + Python"), (420, "C_dsl", "ADSL")]:
        pct = percentage(first["by_condition"][key]["rate"])
        text(p, (x + 65, 286), f"{pct}%", {"size": 36, "weight": 700, "fill": NAVY, "anchor": "middle"})
        text(p, (x + 65, 325), title, {"size": 20, "anchor": "middle", "fill": GRAY})
    text(p, (905, 285), "Без знания · глоссарий · ADSL-K", {"size": 23, "anchor": "middle", "fill": TEAL})
    text(p, (905, 326), "Форма и полнота знания меняются вместе", {"size": 21, "anchor": "middle", "fill": GRAY})
    rect(p, (15, 393, 1170, 137), ROSE)
    text(p, (52, 481), str(METRICS["total_runs"]), {"size": 72, "weight": 700, "fill": CORAL})
    text(p, (250, 447), "прогона ИИ-агента", {"size": 32, "weight": 700})
    text(p, (250, 488), "Серия 1: заметного влияния формы при полном условии не выявлено", {"size": 23, "fill": GRAY})
    return p


def slide_12():
    p = []
    circle(p, (430, 32), 8, NAVY)
    text(p, (452, 39), "Строгая оценка", {"size": 23})
    circle(p, (755, 32), 8, TEAL)
    text(p, (777, 39), "Чувствительность", {"size": 23})
    origin, width = 355, 650
    for pct in [0, 25, 50, 75, 100]:
        xpos = origin + width * pct / 100
        path(p, [(xpos, 83), (xpos, 444)], LINE, False, 2)
        text(p, (xpos, 482), f"{pct}%", {"size": 21, "anchor": "middle", "fill": GRAY})
    conditions = [(123, "Без знания", "K_A_none"), (253, "Глоссарий", "K_B_glossary"), (383, "ADSL-K", "K_C_dsl")]
    for y, title, key in conditions:
        result = METRICS["series2"]["by_condition"][key]
        strict = percentage(result["rate"])
        sensitivity = percentage(METRICS["sensitivity"]["both"]["by_condition"][key]["rate"])
        text(p, (20, y + 11), title, {"size": 30, "weight": 700})
        text(p, (20, y + 45), f'{result["n"]} решений', {"size": 21, "fill": GRAY})
        for offset, value, color in [(0, strict, NAVY), (42, sensitivity, TEAL)]:
            rect(p, (origin, y - 17 + offset, width * value / 100, 28), color, radius=7)
            text(p, (origin + width * value / 100 + 17, y + 5 + offset), str(value), {"size": 28, "weight": 700, "fill": color})
    text(p, (600, 535), "В ADSL-K два краевых соглашения были закреплены полнее", {"size": 25, "weight": 700, "anchor": "middle", "fill": CORAL})
    return p


def slide_13():
    p = []
    origin, width = 375, 675
    compact = METRICS["compactness"]["conditions"]
    dsl = compact["K_C_dsl"]
    for y, title, value, color in [(95, "ADSL-K · JSON", dsl["paired_original_median"], NAVY), (228, "ADSL-K · текст", dsl["compact_median"], TEAL), (422, "Python + глоссарий", compact["K_B_glossary"]["original_median"], GRAY)]:
        text(p, (15, y + 30), title, {"size": 28, "weight": 700, "fill": color})
        rect(p, (origin, y, width * value / 400, 64), color, radius=10)
        value_text = number(value)
        text(p, (origin + width * value / 400 + 17, y + 44), value_text, {"size": 35, "weight": 700, "fill": color})
    arrow(p, [(1110, 130), (1140, 130), (1140, 260), (1110, 260)], CORAL, width=4)
    text(p, (600, 40), "Медиана числа лексем программы", {"size": 28, "weight": 700, "anchor": "middle"})
    rect(p, (250, 319, 900, 56), ROSE)
    text(p, (700, 355), f'Те же {dsl["encoded"]} сохранённых программ · последующее перекодирование', {"size": 22, "weight": 700, "anchor": "middle", "fill": CORAL})
    text(p, (600, 535), "Измерена запись программы; история прогонов не изменена", {"size": 25, "anchor": "middle", "fill": GRAY})
    return p


def slide_14():
    p = []
    metrics = [("specifications", "спецификаций", TEAL, MINT),
               ("skills", "навык агента", NAVY, PALE),
               ("mcp_tools", "операций MCP", CORAL, ROSE)]
    for index, (key, title, color, fill) in enumerate(metrics):
        x = 15 + index * 405
        rect(p, (x, 20, 360, 230), fill)
        text(p, (x + 180, 148), str(PILOT.metric(key).count), {"size": 100, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 180, 209), title, {"size": 28, "weight": 700, "anchor": "middle"})
    rect(p, (15, 280, 765, 170), NAVY)
    text(p, (52, 363), f'> {PILOT.metric("scenario_definitions").count // 100 * 100}', {"size": 68, "weight": 700, "fill": WHITE})
    text(p, (365, 333), "описаний сценариев Behave", {"size": 25, "weight": 700, "fill": WHITE})
    text(p, (365, 376), f'{PILOT.metric("scenario_definitions").count} определений в {len(PILOT.metric("scenario_definitions").source_paths)} файлах Gherkin', {"size": 23, "fill": WHITE})
    text(p, (365, 418), "Статический учёт без запуска", {"size": 21, "fill": WHITE})
    rect(p, (810, 280, 375, 170), MINT)
    text(p, (998, 345), "Нормоконтроль", {"size": 30, "weight": 700, "fill": TEAL, "anchor": "middle"})
    text(p, (998, 388), "правила → проверка", {"size": 25, "anchor": "middle"})
    text(p, (600, 515), "Спецификации → регенерация → код, схемы, текст и слайды", {"size": 28, "weight": 700, "anchor": "middle"})
    return p


def slide_qualification():
    # Полные квалификационные формулировки набираются самим Typst.
    return []


def slide_architecture():
    p = []
    rect(p, (135, 75, 930, 340), PALE, LINE)
    label(p, (165, 120), "АПРОБИРОВАННОЕ ЯДРО", TEAL, 24)
    for x, y, title, caption in [
        (165, 150, "Git + спецификации", "Источники и версии"),
        (655, 150, "Регенератор", "Детерминированные проекции"),
        (165, 285, "Проверки", "Дрейф · правила · сценарии"),
        (655, 285, "Typst + MCP", "Документ · операции агента"),
    ]:
        card(p, (x, y, 390, 105), title, caption)
    arrow(p, [(555, 200), (655, 200)], TEAL)
    arrow(p, [(850, 255), (850, 285)], TEAL)
    arrow(p, [(655, 335), (555, 335)], TEAL)
    arrow(p, [(360, 285), (360, 255)], TEAL)
    for x, title in [(15, "Хранилище"), (415, "Правила и события"), (815, "Развёртывание")]:
        rect(p, (x, 465, 370, 65), WHITE, LINE)
        text(p, (x + 185, 506), title, {"size": 26, "weight": 700, "anchor": "middle"})
    for x in [200, 600, 1000]:
        arrow(p, [(x, 415), (x, 465)], GRAY, True, 3)
    text(p, (600, 38), "Ядро сохраняет единые источники, адаптеры сменяются за портами", {"size": 26, "weight": 700, "anchor": "middle"})
    return p


def slide_reproducibility():
    p = []
    for x, number, title, caption, color, fill in [
        (15, "01", "Теория", "5 утверждений\n3 леммы\nЯвные предпосылки", NAVY, PALE),
        (420, "02", "Стенд", f'{METRICS["total_runs"]} прогона ИИ-агента\nСохранённые программы\nПовторная оценка', TEAL, MINT),
        (825, "03", "Пилот", "Один учебный проект\nСвязанные артефакты\nАвтоматические проверки", CORAL, ROSE),
    ]:
        rect(p, (x, 40, 360, 330), fill)
        text(p, (x + 30, 100), number, {"size": 35, "weight": 700, "fill": color})
        text(p, (x + 30, 175), title, {"size": 38, "weight": 700, "fill": color})
        text(p, (x + 30, 235), caption, {"size": 24, "fill": GRAY})
    rect(p, (15, 415, 1170, 115), WHITE, LINE)
    text(p, (600, 460), "Локальный стенд готов к воспроизведению", {"size": 31, "weight": 700, "anchor": "middle", "fill": TEAL})
    text(p, (600, 503), "Дальнейшая проверка: независимые команды и контролируемые сравнения", {"size": 25, "anchor": "middle"})
    return p


def slide_conclusion():
    p = []
    text(p, (600, 36), "От неявного соглашения — к прослеживаемому решению", {"size": 32, "weight": 700, "anchor": "middle"})
    for x, title, caption, color in [
        (15, "Модель", "Понятия · сценарии · навыки\nАртефакты и трассировка", TEAL),
        (420, "Методы", "Совместное проектирование\nСинтез и верификация", NAVY),
        (825, "Реализация", "Ядро платформы\nЭксперимент и пилот", CORAL),
    ]:
        card(p, (x, 85, 360, 142), title, caption, color)
    text(p, (25, 282), "Подготовка программиста: сдвиг компетенций", {"size": 29, "weight": 700})
    for index, row in enumerate(COMPETENCY_ROWS):
        y = 325 + index * 47
        text(p, (25, y), f"0{index + 1}", {"size": 27, "weight": 700, "fill": TEAL})
        text(p, (94, y), "\n".join(textwrap.wrap(row.new_competency, 92)), {"size": 21})
    return p


SLIDES = [
    ("КАНДИДАТСКАЯ ДИССЕРТАЦИЯ", "От знания эксперта\\nк проверяемому коду", "", "", "Введение; общая характеристика работы", slide_01),
    ("ПРОБЛЕМА", "Между правилом и кодом — смысловой разрыв", "Синтаксически допустимая программа может нарушать предметное правило", "Неоднозначность локализуется до принятия программного артефакта.", "Введение; гл. 2, § 2.2, 2.4", slide_02),
    ("ПАСПОРТ ИССЛЕДОВАНИЯ", "Цель и пять задач исследования", "", "Точные формулировки общей характеристики работы.", "Введение; цель и задачи исследования", slide_qualification),
    ("ПОЛОЖЕНИЯ 1–4", "Положения, выносимые на защиту", "", "Четыре положения связывают модель, методы, архитектуру и результаты проверки.", "Введение; положения, выносимые на защиту", slide_qualification),
    ("УЧАСТНИКИ", "Смысл согласуют люди. ИИ готовит артефакты", "Эксперт, программист и ассистент работают с общей моделью", "Предметные решения и критерии приёмки закрепляются явно.", "Гл. 2, § 2.1–2.3; гл. 3, § 3.1", slide_03),
    ("ПОЛОЖЕНИЕ 1 · МОДЕЛЬ", "Три уровня знания, единая трассировка", "От предметного понятия можно пройти к артефакту и обратно", "Сценарии и навыки различаются явно; связь с артефактами включена в модель.", "Гл. 2, § 2.2", slide_04),
    ("ПОЛОЖЕНИЕ 1 · НАВЫК АГЕНТА", "Навык агента имеет проверяемый контракт", "Результат принимается только при выполнении постусловия", "Контракт относится к уровню процессов; реализация действий — к программному уровню.", "Гл. 2, § 2.2; гл. 3, § 3.4", slide_05),
    ("ПОЛОЖЕНИЕ 1 · ФОРМАЛЬНЫЕ ГАРАНТИИ", "Проверка разрешима в заданных границах", "", "Точность относится к записанным ограничениям и зависимостям; полноту знания оценивают участники.", "Гл. 2, § 2.5; утверждения 1–5, леммы 1–3", slide_qualification),
    ("ПОЛОЖЕНИЕ 2 · ГРАНИЧНЫЙ ПРИМЕР", "Один знак сравнения меняет результат на пороге", "Решение эксперта устраняет неоднозначность на заданной границе", "Бонус: округление вниз. Ломаные соединяют контрольные точки; после согласования строгого порога ≥ — ошибка.", "Гл. 3, § 3.1, 3.3; расчётная программа лояльности", slide_06),
    ("ПОЛОЖЕНИЕ 2 · СОВМЕСТНОЕ ПРОЕКТИРОВАНИЕ", "Язык развивается в цикле согласования", "Каждый шаг связывает предметный смысл с исполнимым представлением", "Предметно-ориентированный язык (ПОЯ): эксперт подтверждает смысл, программист — исполнимость.", "Гл. 3, § 3.1", slide_07),
    ("ПОЛОЖЕНИЯ 1, 3 · ВЛИЯНИЕ ИЗМЕНЕНИЙ", "Семантическое влияние имеет приоритет", "Любой семантический путь требует содержательного пересмотра", "Параметрическая регенерация — по локальным контрактам; достижимость означает пересмотр, а не обязательную правку.", "Гл. 2, § 2.5; гл. 3, § 3.4", slide_08),
    ("ПОЛОЖЕНИЕ 3 · ЗАЩИЩЁННЫЙ КОНТУР", "Генератор не изменяет правила своей приёмки", "Области записи отделяют создание кандидата от его независимой проверки", "Автоматическая регенерация разрешается в рамках действующих локальных контрактов.", "Гл. 3, § 3.2–3.5", slide_09),
    ("ПОЛОЖЕНИЕ 3 · СИНТЕЗ", "У генерации четыре содержательных исхода", "Неопределённость и вопрос эксперту сохраняются в явном виде", "Done подтверждает выполнение принятого постусловия в пределах заданного контекста.", "Гл. 3, § 3.2", slide_10),
    ("ПОЛОЖЕНИЕ 4 · АРХИТЕКТУРА", "Ядро платформы отделено от сменных адаптеров", "Спецификации и проверки связывают инженерный и документный контуры", "Порты и сменные адаптеры — проектное расширение; их универсальная реализация и масштабирование не испытаны.", "Гл. 4, § 4.1–4.3", slide_architecture),
    ("ПОЛОЖЕНИЕ 4 · ДИЗАЙН ЭКСПЕРИМЕНТА", "Две серии разделяют форму и знание", "Первая серия: форма артефакта. Вторая: доступное предметное знание", "Предметная область — статистика ДТП; две модели, фиксированный бюджет и скрытые контрольные данные.", "Гл. 4, § 4.4; протокол вычислительного эксперимента", slide_11),
    ("ПОЛОЖЕНИЕ 4 · ПРЕДМЕТНОЕ ЗНАНИЕ", "Закреплённое знание повышает точность решений", f'{percentage(METRICS["series2"]["by_condition"]["K_A_none"]["rate"])} → {percentage(METRICS["series2"]["by_condition"]["K_C_dsl"]["rate"])}% в строгой оценке: рост более чем в четыре раза', "Во второй серии полнота знания и форма менялись совместно; причинный эффект языка отдельно не установлен.", "Гл. 4, § 4.4; строгая оценка и анализ чувствительности", slide_12),
    ("ПОЛОЖЕНИЕ 4 · КОМПАКТНОСТЬ", "Текстовая запись ADSL-K компактнее JSON", f'{number(METRICS["compactness"]["conditions"]["K_C_dsl"]["paired_original_median"])} → {number(METRICS["compactness"]["conditions"]["K_C_dsl"]["compact_median"])} лексемы при детерминированном перекодировании', f'{METRICS["compactness"]["conditions"]["K_C_dsl"]["encoded"]} сохранённых программ ADSL-K, включая ошибочную; это лексемы, а не токены модели и не трудозатраты.', "Гл. 4, § 4.4; последующее измерение компактности", slide_13),
    ("ПОЛОЖЕНИЕ 4 · УЧЕБНЫЙ ПИЛОТ", "Документ как программа: согласованный комплект", "Пилот подтверждает реализуемость системы связанных артефактов", f'Снимок {PILOT.checked_on}: один учебный проект; сравнительное ускорение и снижение дефектов не оценивались.', "Гл. 4, § 4.5; ВКР Е. В. Кашеваровой", slide_14),
    ("АПРОБАЦИЯ И ВОСПРОИЗВОДИМОСТЬ", "Теория, эксперимент и пилот дополняют друг друга", "Проектирование семантики ПОЯ фиксирует краевые соглашения", "Материалы стенда доступны локально; статьи в подготовке. Публичность репозитория и независимая приёмка не заявляются.", "Гл. 2, § 2.5; гл. 4, § 4.4–4.5; программа дальнейших испытаний", slide_reproducibility),
    ("РЕЗУЛЬТАТ И ПЕРСПЕКТИВА", "Поддержка взаимодействия меняет задачи программиста", "Формализовать смысл, строить независимую проверку, управлять границами", "Матрица компетенций — методическое предложение; её эффективность требует отдельного исследования.", "Заключение; § 1.11.4; положения, выносимые на защиту", slide_conclusion),
]


def write_assets(output_dir):
    assets = output_dir / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for index, slide in enumerate(SLIDES, 1):
        content = "\n".join(slide[5]())
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1256" height="606" viewBox="{VIEWBOX}">\n{content}\n</svg>\n'
        (assets / f"slide-{index:02}.svg").write_text(svg, encoding="utf-8")


def typst_string(value):
    return json.dumps(value.replace("\\n", "\n"), ensure_ascii=False)


def qualification_content(number):
    if number == 3:
        goal = PASSPORT.goal_prefix + PASSPORT.goal.text
        tasks = "\n#v(2.4mm)\n".join(
            f'#grid(columns: (7mm, 1fr), gutter: 2mm, [#text(fill: teal, weight: "bold")[{index}]], [{item.text}])'
            for index, item in enumerate(PASSPORT.tasks, 1)
        )
        return '#set text(size: 12.4pt)\n' + goal + '\n#v(3.5mm)\n' + tasks
    if number == 4:
        rows = "\n#v(4mm)\n".join(
            f'#grid(columns: (9mm, 1fr), gutter: 3mm, [#text(size: 18pt, fill: teal, weight: "bold")[0{index}]], [{item.text}])'
            for index, item in enumerate(PASSPORT.positions, 1)
        )
        return '#set text(size: 13.1pt)\n' + rows
    return r"""#set text(size: 12.5pt)
#grid(columns: (1fr, 1fr, 1fr), gutter: 4mm,
  block(fill: pale, inset: 4mm, radius: 3mm, width: 100%)[
    *Утверждения 1–2* \
    Проверка заданного снимка и точный журнал нарушений
    $ O(|phi| dot n^("qr"(phi))) $
  ],
  block(fill: mint, inset: 4mm, radius: 3mm, width: 100%)[
    *Утверждение 3* \
    Прямая и обратная трассировка
    $ O(m) $
    Для заданного артефакта или концепта
  ],
  block(fill: pale, inset: 4mm, radius: 3mm, width: 100%)[
    *Утверждение 4, лемма 2* \
    Точный обход графа влияния
    $ O(|U| + |D_eta|) $
    Приоритет семантического пути
  ],
)
#v(4mm)
*Утверждение 5:* если исходное состояние удовлетворяет фиксированному $Phi_("hard")$, каждый принятый переход сохраняет эти инварианты. Основание проверки защищено от генератора.
#v(3mm)
*Лемма 1:* конечные множества входов и выходов делают проверку граничной неоднозначности разрешимой; полиномиальная оценка перебора не заявляется.
#v(3mm)
*Лемма 3:* в конечном DAG полные зависимости и фиксированные тотальные преобразования обеспечивают согласованную регенерацию в топологическом порядке.
#v(3mm)
#block(fill: rose, inset: 3mm, radius: 3mm, width: 100%)[
  *Граница Трахтенброта:* выполнимость произвольной формулы первого порядка на некоторой конечной модели неразрешима. Проверка уже заданного конечного состояния — другая задача.
]
#v(2mm)
#text(size: 10.3pt, fill: gray)[Предпосылки оценок: конечный носитель; индексы атомарных отношений; при фиксированных формулах — полиномиальная сложность по данным. $m$ — число пар отношений трассировки.]
"""


def write_typst(output_dir):
    metadata = "\n".join(f'  {key.replace("_", "-")}: {typst_string(str(value).replace("~", " "))},'
                         for key, value in vars(METADATA).items() if isinstance(value, str))
    source = '// Generated from the shared Python DSL by presentation/build.py.\n'
    source += '#let meta = (\n' + metadata + '\n)\n'
    source += r"""#let navy = rgb("142D45")
#let coral = rgb("D75C4A")
#let teal = rgb("137D82")
#let gray = rgb("526678")
#let pale = rgb("EEF3F4")
#let mint = rgb("E3F1EE")
#let rose = rgb("F9EAE5")
#set document(title: meta.title, author: meta.author, keywords: ("диссертация", "презентация", "ПОЯ"))
#set page(width: 297mm, height: 210mm, margin: (x: 15mm, y: 11mm), fill: rgb("FDFCF9"))
#set text(font: "Arial", lang: "ru", fill: navy)
#set par(leading: 0.45em)
#let slide(number, chapter, title, asset, claim, note, origin, native: none) = {
  let chapter-label = if number == 1 { chapter + " · " + meta.speciality-code } else { chapter }
  let main-claim = if number == 1 { [#meta.author · #meta.city, #meta.year] } else { claim }
  let slide-note = if number == 1 { [#meta.supervisor-role: #meta.supervisor-degree, #meta.supervisor-position #linebreak() #meta.supervisor-name] } else { note }
  block(width: 267mm, height: 188mm)[
    #place(top + left, dx: 0mm, dy: 0mm, rect(width: 2mm, height: 3.2mm, fill: coral, stroke: none))
    #place(top + left, dx: 5mm, dy: -0.4mm, text(size: 3.1mm, weight: "bold", tracking: 0.5pt, chapter-label))
    #place(top + right, dy: -0.6mm, text(size: 3.3mm, fill: gray, [#number / 20]))
    #place(top + left, dy: 9mm, block(width: 265mm)[#text(size: if number == 1 { 9mm } else { 7.5mm }, weight: "bold", title)])
    #if number == 1 {
      place(top + left, dy: 32mm, block(width: 267mm)[#text(size: 3.35mm, fill: gray, meta.title)])
      place(top + left, dy: 48mm, block(width: 260mm)[#text(size: 3.2mm, weight: "bold", meta.organization)])
      place(top + left, dy: 59mm, block(width: 267mm)[#text(size: 2.9mm, fill: gray, [Специальность #meta.speciality-code — #meta.speciality-name])])
      place(top + left, dy: 68mm, image(asset, width: 267mm, height: 91mm, fit: "contain"))
    } else if native != none {
      place(top + left, dy: 34mm, block(width: 267mm)[#native])
    } else {
      place(top + left, dy: 43mm, image(asset, width: 267mm, height: 122.375mm, fit: "contain"))
    }
    #if main-claim != "" { place(top + left, dy: 167mm, block(width: 267mm)[#text(size: 4.1mm, weight: "bold", main-claim)]) }
    #place(top + left, dy: 179.5mm, block(width: 267mm)[#text(size: if number == 1 { 2.85mm } else { 2.95mm }, fill: gray, slide-note)])
    #place(top + left, dy: 189mm, line(length: 267mm, stroke: 0.35pt + rgb("D4DEE3")))
    #place(top + left, dy: 191mm, text(size: 2.6mm, fill: gray, origin))
    #place(top + right, dy: 191mm, text(size: 2.6mm, fill: gray, [#meta.author-short · #meta.year]))
  ]
}
"""
    for index, slide in enumerate(SLIDES, 1):
        chapter, title, claim, note, origin, _ = slide
        args = [str(index), *map(typst_string, [chapter, title, f"assets/slide-{index:02}.svg", claim, note, origin])]
        if index in (3, 4, 8):
            args.append("native: [\n" + qualification_content(index) + "\n]")
        source += "\n#slide(" + ", ".join(args) + ")\n"
        if index < len(SLIDES):
            source += "#pagebreak()\n"
    (output_dir / "disser-presentation.typ").write_text(source, encoding="utf-8")


def run(command, output_dir):
    print(" ".join(map(str, command)), flush=True)
    subprocess.run(command, check=True, cwd=output_dir)


def render(output_dir):
    run(["typst", "compile", "--root", str(output_dir), "--creation-timestamp", "0",
         str(output_dir / "disser-presentation.typ"), str(output_dir / "disser-presentation.pdf")], output_dir)
    slides_dir = output_dir / "slides"
    slides_dir.mkdir(exist_ok=True)
    for previous in slides_dir.glob("slide-*.png"):
        previous.unlink()
    run(["pdftoppm", "-png", "-r", "120", str(output_dir / "disser-presentation.pdf"), str(slides_dir / "slide")], output_dir)
    images = sorted(slides_dir.glob("slide-*.png"))
    run(["montage", *map(str, images), "-thumbnail", "594x420", "-bordercolor", LINE,
         "-border", "1", "-background", "#E6ECEF", "-tile", "4x5", "-geometry", "+16+16", "-strip", str(output_dir / "preview.png")], output_dir)


def pixel_bounds(path, dimensions):
    """Measure actual raster ink, including text beyond declared SVG shapes."""
    command = ["convert", str(path)]
    if path.suffix == ".svg":
        command += ["-background", "white", "-alpha", "remove"]
    command += ["-colorspace", "Gray", "-threshold", "97%", "-trim", "-format", "%wx%h%O", "info:"]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    match = re.fullmatch(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", result.stdout.strip())
    assert match, f"Cannot measure raster bounds: {path.name}: {result.stdout}"
    width, height, left, top = map(int, match.groups())
    margins = [left, top, dimensions[0] - left - width, dimensions[1] - top - height]
    return {"bounds": [left, top, width, height], "margins": margins}


def verify_outputs(output_dir):
    bbox_file = output_dir / "layout-check.xhtml"
    run(["pdftotext", "-bbox", str(output_dir / "disser-presentation.pdf"), str(bbox_file)], output_dir)
    pages = ET.parse(bbox_file).findall(".//{*}page")
    assert len(pages) == len(SLIDES), "Unexpected PDF page count"
    for page in pages:
        width, height = float(page.get("width")), float(page.get("height"))
        assert abs(width - 841.89) < 0.1 and abs(height - 595.276) < 0.1, "Expected A4 landscape"
        for word in page.findall(".//{*}word"):
            assert 0 <= float(word.get("xMin")) <= float(word.get("xMax")) <= width
            assert 0 <= float(word.get("yMin")) <= float(word.get("yMax")) <= height
    bbox_file.unlink()
    images = sorted((output_dir / "slides").glob("slide-*.png"))
    assert len(images) == len(SLIDES), "Unexpected PNG count"
    for image in images:
        assert struct.unpack(">II", image.read_bytes()[16:24]) == (1404, 993), "Unexpected PNG dimensions"
    for index in range(1, len(SLIDES) + 1):
        ET.parse(output_dir / "assets" / f"slide-{index:02}.svg")
    pixel_checks = {}
    for path in images:
        measured = pixel_bounds(path, (1404, 993))
        assert min(measured["margins"]) >= 20, f"PNG margin under 20 pixels: {path.name}: {measured}"
        pixel_checks["slides/" + path.name] = measured
    for index in range(1, len(SLIDES) + 1):
        if index in (3, 4, 8):
            continue
        path = output_dir / "assets" / f"slide-{index:02}.svg"
        measured = pixel_bounds(path, (1256, 606))
        assert min(measured["margins"]) >= 12, f"SVG margin under 12 pixels: {path.name}: {measured}"
        pixel_checks["assets/" + path.name] = measured
    report = {
        "slides": len(pages), "page_mm": [297, 210], "png_pixels": [1404, 993],
        "svg_assets": len(SLIDES), "native_typst_slides": [3, 4, 8],
        "pdf_text_within_pages": True, "svg_padding": SVG_PADDING,
        "pixel_method": "ImageMagick grayscale < 97%; PNG margins >= 20px; embedded SVG margins >= 12px",
        "historical_runs": METRICS["total_runs"],
        "strict_percent": [percentage(METRICS["series2"]["by_condition"][key]["rate"]) for key in ("K_A_none", "K_B_glossary", "K_C_dsl")],
        "sensitivity_percent": [percentage(METRICS["sensitivity"]["both"]["by_condition"][key]["rate"]) for key in ("K_A_none", "K_B_glossary", "K_C_dsl")],
        "pixel_checks": pixel_checks,
        "pilot": {metric.key: metric.count for metric in PILOT.metrics},
        "source_sha256": {path: hashlib.sha256((REPOSITORY / path).read_bytes()).hexdigest() for path in DATA_SOURCES},
    }
    (output_dir / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"Verified: {len(SLIDES)} A4 landscape pages, PNG, SVG; PDF text within pages")


def build(output_dir=ROOT, *, assets_only=False):
    """Build only inside output_dir; inputs remain rooted at REPOSITORY."""
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    write_assets(output_dir)
    write_typst(output_dir)
    if not assets_only:
        render(output_dir)
        verify_outputs(output_dir)
    return output_dir


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets-only", action="store_true", help="Generate SVG and Typst without compiling")
    parser.add_argument("--output-dir", type=Path, default=ROOT, help="Write every generated artifact here")
    args = parser.parse_args()
    build(args.output_dir, assets_only=args.assets_only)
    print(f"Generated {len(SLIDES)} slides in {args.output_dir}")


if __name__ == "__main__":
    main()

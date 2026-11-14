#!/usr/bin/env python3
"""Generate vector diagrams, compile the A4 Typst deck, and render previews."""

import argparse
import hashlib
import html
import json
from decimal import Decimal, ROUND_HALF_UP
from math import atan2, cos, pi, sin
import subprocess
import struct
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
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
VIEWBOX = "0 0 1200 550"
DATA_SOURCES = {
    "series1": "typst/figures/exp_summary.json",
    "series2": "typst/figures/exp_summary_k.json",
    "sensitivity": "experiment/results/sensitivity_k.json",
    "compactness": "experiment/derived/compactness.json",
}


def read_metrics():
    return {name: json.loads((ROOT.parent / path).read_text()) for name, path in DATA_SOURCES.items()}


METRICS = read_metrics()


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
    for symbol, base, subscript in [("Lᴅ", "L", "D"), ("Lᴘ", "L", "P"), ("Lₛ", "L", "S"), ("Dη", "D", "η"), ("Pη", "P", "η"), ("Sη", "S", "η"), ("Affη", "Aff", "η")]:
        spans = spans.replace(symbol, f'{base}<tspan baseline-shift="sub" font-size="65%">{subscript}</tspan>')
    parts.append(
        f'<text x="{at[0]}" y="{at[1]}" font-family="{FONT}" '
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
    text(p, (600, 49), "M = ⟨Lᴅ, Lᴘ, Lₛ, Φ, Ψ⟩", {"size": 39, "weight": 700, "anchor": "middle"})
    levels = [
        (92, "Lᴅ", "Предметные понятия", "Клиент · покупка · политика", MINT, TEAL),
        (214, "Lᴘ", "Сценарии P ⊔ навыки K", "Цели · условия · контракты действий", ROSE, CORAL),
        (336, "Lₛ", "Программные конструкции", "Типы · шаблоны · интерпретаторы", PALE, NAVY),
    ]
    for y, code, title, caption, fill, color in levels:
        rect(p, (130, y, 855, 100), fill)
        text(p, (175, y + 65), code, {"size": 47, "weight": 700, "fill": color})
        text(p, (300, y + 43), title, {"size": 30, "weight": 700})
        text(p, (300, y + 79), caption, {"size": 23, "fill": GRAY})
    for y in [196, 318]:
        arrow(p, [(555, y), (555, y + 15)], TEAL, width=3)
    path(p, [(1025, 142), (1060, 142), (1060, 386), (1025, 386)], TEAL, width=4)
    label(p, (1085, 275), "Φ", TEAL, 46)
    text(p, (1075, 321), "Связи", {"size": 22, "fill": GRAY})
    rect(p, (130, 470, 980, 65), NAVY)
    text(p, (620, 511), "Ψ   Версии и происхождение — трассировка в обе стороны", {"size": 27, "fill": WHITE, "anchor": "middle"})
    return p


def slide_05():
    p = []
    text(p, (600, 50), "k = ⟨p, Iₖ, Oₖ, preₖ, Aₖ, postₖ, stopₖ⟩", {"size": 36, "weight": 700, "anchor": "middle"})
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
    for x, content in [(35, "T = 10 000"), (340, "q₀ = 100"), (645, "q₁ = 200"), (950, "Q = 10 000")]:
        rect(p, (x, 5, 215, 58), PALE)
        text(p, (x + 107, 43), content, {"size": 25, "weight": 700, "anchor": "middle"})
    text(p, (600, 91), "Контрольные расчётные точки T − 1, T, T + 1", {"size": 21, "anchor": "middle", "fill": GRAY})
    xcoords = [210, 580, 950]
    ycoords = {99: 380, 100: 376, 200: 150}
    rect(p, (505, 95, 150, 350), ROSE)
    for value, ypos in [(100, 376), (200, 150)]:
        path(p, [(130, ypos), (1035, ypos)], LINE, True, 2)
        text(p, (105, ypos + 9), str(value), {"size": 24, "fill": GRAY, "anchor": "end"})
    arrow(p, [(130, 425), (1075, 425)], GRAY, width=3)
    arrow(p, [(130, 425), (130, 93)], GRAY, width=3)
    text(p, (135, 92), "Бонус", {"size": 21, "fill": GRAY})
    path(p, [(x, ycoords[v]) for x, v in zip(xcoords, [99, 200, 200])], TEAL, width=6)
    path(p, [(x, ycoords[v]) for x, v in zip(xcoords, [99, 100, 200])], NAVY, True, 6)
    for x, value in zip(xcoords, [99, 100, 200]):
        circle(p, (x, ycoords[value]), 10, NAVY)
    text(p, (210, 350), "99", {"size": 28, "weight": 700, "anchor": "middle"})
    circle(p, (580, 150), 12, TEAL)
    text(p, (620, 148), "≥  →  200", {"size": 31, "weight": 700, "fill": TEAL})
    text(p, (620, 374), ">  →  100", {"size": 31, "weight": 700})
    for x, content in zip(xcoords, ["T − 1", "T", "T + 1"]):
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
    series1 = METRICS["series1"]
    series2 = METRICS["series2"]
    for x, total, title, equation, conditions, color in [
        (15, str(series1["n_runs"]), "Серия 1 · полная постановка", "12 задач × 3 условия × 2 модели × 2 повтора", "Python  ·  Markdown + Python  ·  ADSL", NAVY),
        (625, str(series2["n_runs"]), "Серия 2 · краткая постановка", "10 задач × 3 условия × 2 модели × 2 повтора", "Без знания  ·  глоссарий  ·  ADSL-K", TEAL),
    ]:
        rect(p, (x, 17, 560, 362), WHITE, LINE)
        text(p, (x + 30, 65), title, {"size": 26, "weight": 700, "fill": color})
        text(p, (x + 280, 204), total, {"size": 123, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 280, 266), equation, {"size": 22, "anchor": "middle"})
        text(p, (x + 280, 324), conditions, {"size": 23, "anchor": "middle", "fill": GRAY})
    rect(p, (15, 414, 1170, 115), ROSE)
    text(p, (55, 487), str(series1["n_runs"] + series2["n_runs"]), {"size": 67, "weight": 700, "fill": CORAL})
    text(p, (245, 461), "Исторических прогона", {"size": 32, "weight": 700})
    text(p, (245, 502), "2 модели · до 30 шагов · итоговая проверка на скрытых данных", {"size": 25, "fill": GRAY})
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
    arrow(p, [(1135, 130), (1170, 130), (1170, 260), (1135, 260)], CORAL, width=4)
    text(p, (600, 40), "Медиана числа лексем программы", {"size": 28, "weight": 700, "anchor": "middle"})
    rect(p, (375, 319, 760, 56), ROSE)
    text(p, (755, 355), f'Те же {dsl["encoded"]} сохранённых программ · post-hoc', {"size": 25, "weight": 700, "anchor": "middle", "fill": CORAL})
    text(p, (600, 535), "Измерена запись программы; история прогонов не изменена", {"size": 25, "anchor": "middle", "fill": GRAY})
    return p


def slide_14():
    p = []
    rect(p, (38, 135, 330, 250), MINT, TEAL)
    document(p, (140, 165, 125, 105), TEAL)
    text(p, (203, 323), "Спецификации", {"size": 32, "weight": 700, "anchor": "middle"})
    text(p, (203, 359), "Единый источник", {"size": 24, "fill": GRAY, "anchor": "middle"})
    arrow(p, [(368, 260), (495, 260)], TEAL, width=6)
    rect(p, (495, 198, 205, 125), NAVY)
    text(p, (597, 250), "Регенератор", {"size": 28, "weight": 700, "fill": WHITE, "anchor": "middle"})
    text(p, (597, 287), "Проверка дрейфа", {"size": 21, "fill": WHITE, "anchor": "middle"})
    outputs = [(785, 35, "Код", "</>"), (995, 35, "Схемы", "◇"), (785, 240, "Текст", "¶"), (995, 240, "Слайды", "▤")]
    for x, y, title, icon in outputs:
        rect(p, (x, y, 190, 162), WHITE, LINE)
        text(p, (x + 95, y + 75), icon, {"size": 52, "weight": 700, "fill": TEAL, "anchor": "middle"})
        text(p, (x + 95, y + 129), title, {"size": 28, "weight": 700, "anchor": "middle"})
    arrow(p, [(700, 260), (745, 260), (745, 115), (785, 115)], TEAL, width=3)
    arrow(p, [(745, 260), (745, 320), (785, 320)], TEAL, width=3)
    arrow(p, [(745, 115), (760, 115), (760, 10), (1090, 10), (1090, 35)], TEAL, width=3)
    arrow(p, [(745, 320), (760, 320), (760, 425), (1090, 425), (1090, 402)], TEAL, width=3)
    rect(p, (38, 455, 1147, 75), ROSE)
    text(p, (611, 501), "Один учебный проект: аналитический дашборд ДТП и документация", {"size": 27, "weight": 700, "anchor": "middle", "fill": CORAL})
    return p


def slide_15():
    p = []
    total_runs = METRICS["series1"]["n_runs"] + METRICS["series2"]["n_runs"]
    columns = [
        (15, "Формальная модель", "5 + 3", "утверждения и леммы", "Проверка · журнал · трассировка\nВлияние · инварианты", NAVY),
        (420, "Эксперимент", str(total_runs), "исторических прогона", "Правильность решений агента\nПолнота предметного знания", TEAL),
        (825, "Пилот", "1", "учебный проект", "Реализуемость системы\nсогласованных артефактов", CORAL),
    ]
    for x, title, value, unit, caption, color in columns:
        rect(p, (x, 28, 360, 365), WHITE, LINE)
        text(p, (x + 180, 79), title, {"size": 27, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 180, 210), value, {"size": 105, "weight": 700, "fill": color, "anchor": "middle"})
        text(p, (x + 180, 263), unit, {"size": 24, "anchor": "middle"})
        text(p, (x + 180, 326), caption, {"size": 22, "anchor": "middle", "fill": GRAY})
    rect(p, (15, 433, 1170, 95), PALE)
    text(p, (600, 470), "Границы: конечная формализация · заданные предпосылки", {"size": 27, "weight": 700, "anchor": "middle"})
    text(p, (600, 508), "Трудозатраты людей и промышленная эффективность не измерены", {"size": 24, "anchor": "middle", "fill": GRAY})
    return p


def slide_16():
    p = []
    for x, number, title, caption, fill, color in [
        (15, "01", "Модель", "Связать предметные знания,\nсценарии, навыки и код", MINT, TEAL),
        (420, "02", "Методы", "Совместно проектировать\nи преобразовывать описания", PALE, NAVY),
        (825, "03", "Контроль", "Согласовать границы\nи защитить проверку", ROSE, CORAL),
    ]:
        rect(p, (x, 65, 360, 330), fill)
        text(p, (x + 30, 130), number, {"size": 43, "weight": 700, "fill": color})
        text(p, (x + 30, 232), title, {"size": 42, "weight": 700, "fill": color})
        text(p, (x + 30, 296), caption, {"size": 24, "fill": GRAY})
    path(p, [(190, 432), (1010, 432)], LINE, width=4)
    for x, color in [(190, TEAL), (600, NAVY), (1010, CORAL)]:
        circle(p, (x, 432), 10, color)
    text(p, (600, 503), "От неявного соглашения — к прослеживаемому решению", {"size": 32, "weight": 700, "anchor": "middle"})
    return p


SLIDES = [
    ("КАНДИДАТСКАЯ ДИССЕРТАЦИЯ", "От знания эксперта\\nк проверяемому коду", "", "", "Введение; metadata.typ", slide_01),
    ("ПРОБЛЕМА", "Между правилом и кодом — смысловой разрыв", "Синтаксически допустимая программа может нарушать предметное правило", "Неоднозначность локализуется до принятия программного артефакта.", "Введение; гл. 2, § 2.2, 2.4", slide_02),
    ("УЧАСТНИКИ", "Смысл согласуют люди. ИИ готовит артефакты", "Эксперт, программист и ассистент работают с общей моделью", "Предметные решения и критерии приёмки закрепляются явно.", "Гл. 2, § 2.1–2.3; гл. 3, § 3.1", slide_03),
    ("МОДЕЛЬ · ГЛАВА 2", "Три уровня знания, единая трассировка", "От предметного понятия можно пройти к артефакту и обратно", "P ⊔ K — дизъюнктное объединение: сценарии и навыки различаются явно.", "Гл. 2, § 2.2", slide_04),
    ("МОДЕЛЬ · ГЛАВА 2", "Навык агента имеет проверяемый контракт", "Результат принимается только при выполнении постусловия", "Контракт относится к уровню процессов; реализация действий — к программному уровню.", "Гл. 2, § 2.2; гл. 3, § 3.4", slide_05),
    ("ГРАНИЦЫ · РАСЧЁТНАЯ ИЛЛЮСТРАЦИЯ", "Один знак сравнения меняет результат на пороге", "Решение эксперта устраняет неоднозначность на заданной границе", "Расчёт: floor(s·q/Q), округление вниз. Ломаные соединяют контрольные точки. После принятия σ₁ оператор ≥ — ошибка.", "Гл. 3, § 3.1, 3.3; гипотетическая программа лояльности", slide_06),
    ("МЕТОДЫ · ГЛАВА 3", "Язык развивается в цикле согласования", "Каждый шаг связывает предметный смысл с исполнимым представлением", "ПОЯ — предметно-ориентированный язык. Эксперт подтверждает смысл, программист — исполнимость.", "Гл. 3, § 3.1", slide_07),
    ("ИЗМЕНЕНИЯ · ГЛАВЫ 2–3", "Семантическое влияние имеет приоритет", "Любой семантический путь требует содержательного пересмотра", "Pη ≠ P (сценарии). Регенерация — по действующим локальным контрактам. Достижимость требует пересмотра, но не обязательной правки.", "Гл. 2, § 2.5; гл. 3, § 3.4", slide_08),
    ("ВЕРИФИКАЦИЯ · ГЛАВА 3", "Генератор не изменяет правила своей приёмки", "Области записи отделяют создание кандидата от его независимой проверки", "Автоматическая регенерация разрешается в рамках действующих локальных контрактов.", "Гл. 3, § 3.2–3.5", slide_09),
    ("СИНТЕЗ · ГЛАВА 3", "У генерации четыре содержательных исхода", "Неопределённость и вопрос эксперту сохраняются в явном виде", "Done подтверждает выполнение принятого постусловия в пределах заданного контекста.", "Гл. 3, § 3.2", slide_10),
    ("ЭКСПЕРИМЕНТ · ГЛАВА 4", "Две серии разделяют форму и знание", "Первая серия: форма артефакта. Вторая: доступное предметное знание", "Предметная область — анализ статистики ДТП. Модели: Claude Haiku 4.5 и Claude Sonnet 5.5.", "Гл. 4, § 4.4; experiment/", slide_11),
    ("ЭКСПЕРИМЕНТ · СЕРИЯ 2", "Предметное знание повышает правильность решений", "Преимущество ПОЯ над полным текстовым описанием не подтверждено", "Доли правильных решений, %. Чувствительность допускает две краевые трактовки; это повторная оценка прежних прогонов.", "Гл. 4, § 4.4; строгая оценка и анализ чувствительности", slide_12),
    ("КОМПАКТНОСТЬ · ПОСЛЕДУЮЩЕЕ ИЗМЕРЕНИЕ", "Текстовая запись ADSL-K компактнее JSON", f'{number(METRICS["compactness"]["conditions"]["K_C_dsl"]["paired_original_median"])} → {number(METRICS["compactness"]["conditions"]["K_C_dsl"]["compact_median"])} лексемы при детерминированном перекодировании', f'{METRICS["compactness"]["conditions"]["K_C_dsl"]["encoded"]} сохранённых программ ADSL-K, включая ошибочную. Это не токены модели и не измерение усилий человека.', "Гл. 4, § 4.4; experiment/measure_compactness.py", slide_13),
    ("ПИЛОТ · ГЛАВА 4", "Документ как программа: один источник — много проекций", "Пилот подтверждает реализуемость согласованного комплекта артефактов", "Один учебный проект в малой команде; ускорение и снижение дефектов относительно контроля не измерены.", "Гл. 4, § 4.5; ВКР Е. В. Кашеваровой", slide_14),
    ("ОБОСНОВАНИЕ И ГРАНИЦЫ", "Теория, эксперимент и пилот дают разное основание", "Гарантии относятся к явно заданным ограничениям и контексту проверки", "Полиномиальная сложность по данным установлена при фиксированных формулах; произвольный код не охвачен.", "Гл. 2, § 2.5; гл. 3, § 3.2, 3.4; гл. 4, § 4.4–4.5", slide_15),
    ("РЕЗУЛЬТАТ ИССЛЕДОВАНИЯ", "Три составляющих компьютерной поддержки", "Общий язык знаний делает основания программного решения проверяемыми", "Модель · совместное проектирование и синтез · контролируемое принятие артефактов", "Заключение; положения, выносимые на защиту", slide_16),
]


def write_assets():
    ASSETS.mkdir(parents=True, exist_ok=True)
    for index, slide in enumerate(SLIDES, 1):
        content = "\n".join(slide[5]())
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="550" viewBox="{VIEWBOX}">\n{content}\n</svg>\n'
        (ASSETS / f"slide-{index:02}.svg").write_text(svg, encoding="utf-8")


def typst_string(value):
    return json.dumps(value.replace("\\n", "\n"), ensure_ascii=False)


def write_typst():
    source = '''// Generated by build.py. Edit SLIDES and SVG functions, then rebuild.
#import "../typst/metadata.typ": meta
#let navy = rgb("142D45")
#let coral = rgb("D75C4A")
#let gray = rgb("526678")
#set document(title: meta.title, author: meta.author, keywords: ("диссертация", "презентация", "ПОЯ"))
#set page(width: 297mm, height: 210mm, margin: (x: 15mm, y: 11mm), fill: rgb("FDFCF9"))
#set text(font: "Arial", lang: "ru", fill: navy)
#set par(leading: 0.5em)
#let slide(number, chapter, title, asset, claim, note, origin) = {
  let chapter-label = if number == 1 { chapter + " · " + meta.speciality-code } else { chapter }
  let main-claim = if number == 1 { [#meta.author · #meta.city, #meta.year] } else { claim }
  let slide-note = if number == 1 { [Специальность #meta.speciality-code — #meta.speciality-name \\ #meta.supervisor-role: #meta.supervisor-degree #meta.supervisor-name] } else { note }
  block(width: 267mm, height: 188mm)[
    #place(top + left, dx: 0mm, dy: 0mm, rect(width: 2mm, height: 3.2mm, fill: coral, stroke: none))
    #place(top + left, dx: 5mm, dy: -0.4mm, text(size: 3.1mm, weight: "bold", tracking: 0.5pt, chapter-label))
    #place(top + right, dy: -0.6mm, text(size: 3.3mm, fill: gray, [#number / 16]))
    #place(top + left, dy: 9mm, block(width: 265mm)[#text(size: if number == 1 { 10mm } else { 8.2mm }, weight: "bold", title)])
    #if number == 1 { place(top + left, dy: 35mm, block(width: 267mm)[#text(size: 3.65mm, fill: gray, meta.title.replace(" ЭКСПЕРТА", "\\nЭКСПЕРТА"))]) }
    #place(top + left, dy: 43mm, image(asset, width: 267mm, height: 122.375mm, fit: "contain"))
    #place(top + left, dy: 167mm, block(width: 267mm)[#text(size: 4.25mm, weight: "bold", main-claim)])
    #place(top + left, dy: 179.5mm, block(width: 267mm)[#text(size: 2.95mm, fill: gray, slide-note)])
    #place(top + left, dy: 189mm, line(length: 267mm, stroke: 0.35pt + rgb("D4DEE3")))
    #place(top + left, dy: 191mm, text(size: 2.6mm, fill: gray, origin))
    #place(top + right, dy: 191mm, text(size: 2.6mm, fill: gray, [#meta.author-short · #meta.year]))
  ]
}
'''
    for index, slide in enumerate(SLIDES, 1):
        chapter, title, claim, note, origin, _ = slide
        args = [str(index), *map(typst_string, [chapter, title, f"assets/slide-{index:02}.svg", claim, note, origin])]
        source += "\n#slide(" + ", ".join(args) + ")\n"
        if index < len(SLIDES):
            source += "#pagebreak()\n"
    (ROOT / "disser-presentation.typ").write_text(source, encoding="utf-8")


def run(command):
    print(" ".join(map(str, command)), flush=True)
    subprocess.run(command, check=True, cwd=ROOT)


def render():
    run(["typst", "compile", "--root", str(ROOT.parent), str(ROOT / "disser-presentation.typ"), str(ROOT / "disser-presentation.pdf")])
    slides_dir = ROOT / "slides"
    slides_dir.mkdir(exist_ok=True)
    run(["pdftoppm", "-png", "-r", "120", str(ROOT / "disser-presentation.pdf"), str(slides_dir / "slide")])
    images = sorted(slides_dir.glob("slide-*.png"))
    run(["montage", *map(str, images), "-thumbnail", "594x420", "-bordercolor", "#D4DEE3", "-border", "1", "-background", "#E6ECEF", "-tile", "4x4", "-geometry", "+16+16", str(ROOT / "preview.png")])


def verify_outputs():
    bbox_file = ROOT / "layout-check.xhtml"
    run(["pdftotext", "-bbox", str(ROOT / "disser-presentation.pdf"), str(bbox_file)])
    pages = ET.parse(bbox_file).findall(".//{*}page")
    assert len(pages) == len(SLIDES), "Unexpected PDF page count"
    for page in pages:
        width, height = float(page.get("width")), float(page.get("height"))
        assert abs(width - 841.89) < 0.1 and abs(height - 595.276) < 0.1, "Expected A4 landscape"
        for word in page.findall(".//{*}word"):
            assert 0 <= float(word.get("xMin")) <= float(word.get("xMax")) <= width
            assert 0 <= float(word.get("yMin")) <= float(word.get("yMax")) <= height
    bbox_file.unlink()
    images = sorted((ROOT / "slides").glob("slide-*.png"))
    assert len(images) == len(SLIDES), "Unexpected PNG count"
    for image in images:
        assert struct.unpack(">II", image.read_bytes()[16:24]) == (1404, 993), "Unexpected PNG dimensions"
    for index in range(1, len(SLIDES) + 1):
        ET.parse(ASSETS / f"slide-{index:02}.svg")
    report = {
        "slides": len(pages),
        "page_mm": [297, 210],
        "png_pixels": [1404, 993],
        "svg_assets": len(SLIDES),
        "pdf_text_within_pages": True,
        "historical_runs": METRICS["series1"]["n_runs"] + METRICS["series2"]["n_runs"],
        "strict_percent": [percentage(METRICS["series2"]["by_condition"][key]["rate"]) for key in ("K_A_none", "K_B_glossary", "K_C_dsl")],
        "sensitivity_percent": [percentage(METRICS["sensitivity"]["both"]["by_condition"][key]["rate"]) for key in ("K_A_none", "K_B_glossary", "K_C_dsl")],
        "source_sha256": {path: hashlib.sha256((ROOT.parent / path).read_bytes()).hexdigest() for path in DATA_SOURCES.values()},
    }
    (ROOT / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print("Verified: 16 A4 landscape pages, 16 PNG, 16 valid SVG; PDF text remains within pages")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets-only", action="store_true", help="Generate SVG and Typst source without compiling")
    args = parser.parse_args()
    write_assets()
    write_typst()
    if not args.assets_only:
        render()
        verify_outputs()
    print(f"Generated {len(SLIDES)} slides in {ROOT}")


if __name__ == "__main__":
    main()

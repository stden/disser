"""Детерминированный генератор векторных SVG-схем для презентации ПОЯ.ppt."""

from __future__ import annotations

import argparse
import math
from collections.abc import Callable, Sequence
from pathlib import Path
from xml.sax.saxutils import escape

FONT_FAMILY = "Arial, Liberation Sans, DejaVu Sans, sans-serif"
BG_DEEP = "#072442"
PANEL = "#0E3D6B"
PANEL_ALT = "#124A7E"
CARD = "#165A96"
CYAN = "#6BC5E8"
GOLD = "#FFD166"
MINT = "#7AE582"
CORAL = "#FF8C70"
WHITE = "#F8FBFF"
MUTED = "#C8E1F5"


def _svg_doc(width: int, height: int, body: Sequence[str]) -> str:
    joined = "\n  ".join(body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">\n  {joined}\n</svg>\n'
    )


def _rect(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = PANEL,
    stroke: str = CYAN,
    rx: float = 12,
    sw: float = 2.0,
    opacity: float = 1.0,
    dash: str = "",
) -> None:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
    parts.append(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
        f'fill="{fill}"{op} stroke="{stroke}" stroke-width="{sw:.1f}"{extra}/>'
    )


def _text(
    parts: list[str],
    x: float,
    y: float,
    lines: str | Sequence[str],
    *,
    size: float = 18,
    fill: str = WHITE,
    anchor: str = "middle",
    weight: str = "normal",
    line_gap: float = 1.25,
) -> None:
    seq = [lines] if isinstance(lines, str) else list(lines)
    step = size * line_gap
    start_y = y - (len(seq) - 1) * step / 2.0
    for idx, line in enumerate(seq):
        ly = start_y + idx * step
        parts.append(
            f'<text x="{x:.1f}" y="{ly:.1f}" fill="{fill}" font-family="{FONT_FAMILY}" '
            f'font-size="{size:.1f}" font-weight="{weight}" text-anchor="{anchor}" '
            f'dominant-baseline="central">{escape(line)}</text>'
        )


def _arrow(
    parts: list[str],
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    color: str = CYAN,
    sw: float = 2.5,
    head: float = 10.0,
    dash: str = "",
) -> None:
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    ux, uy = (dx / dist, dy / dist) if dist > 1e-6 else (1.0, 0.0)
    bx, by = x2 - ux * head, y2 - uy * head
    px, py = -uy * (head * 0.45), ux * (head * 0.45)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    parts.append(
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
        f'stroke="{color}" stroke-width="{sw:.1f}"{extra}/>'
    )
    parts.append(
        f'<polygon points="{x2:.1f},{y2:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" '
        f'fill="{color}"/>'
    )


def _card(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: Sequence[str] = (),
    *,
    fill: str = PANEL,
    stroke: str = CYAN,
    title_color: str = GOLD,
    title_size: float = 18,
    sub_size: float = 14,
) -> None:
    _rect(parts, x, y, w, h, fill=fill, stroke=stroke)
    if subtitle:
        _text(parts, x + w / 2, y + h * 0.34, title, size=title_size, fill=title_color, weight="bold")
        _text(parts, x + w / 2, y + h * 0.68, subtitle, size=sub_size, fill=WHITE)
    else:
        _text(parts, x + w / 2, y + h / 2, title, size=title_size, fill=title_color, weight="bold")


def _circle(parts: list[str], cx: float, cy: float, r: float, *, fill: str, stroke: str = WHITE, sw: float = 2.0) -> None:
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.1f}"/>'
    )


def _bg(parts: list[str], w: int, h: int) -> None:
    _rect(parts, 0, 0, w, h, fill=BG_DEEP, stroke="none", rx=12, sw=0, opacity=0.88)


def svg_01_dsl_overview() -> str:
    p: list[str] = []
    _bg(p, 900, 260)
    _card(p, 36, 48, 220, 160, "Предметная область", ["Термины эксперта", "Модель задачи", "Правила и инварианты"], stroke=GOLD)
    _card(p, 340, 36, 220, 184, "ПОЯ (DSL)", ["Синтаксис + семантика", "Транслятор / редактор", "Среда разработки"], fill=CARD, stroke=MINT, title_color=MINT)
    _card(p, 644, 48, 220, 160, "Учебное ПО", ["Динамическая геометрия", "Среды ученика и учителя", "Снижение рутины"], stroke=CYAN)
    _arrow(p, 256, 128, 340, 128, color=GOLD, sw=3.5)
    _arrow(p, 560, 128, 644, 128, color=MINT, sw=3.5)
    return _svg_doc(900, 260, p)


def svg_09_ai_approaches() -> str:
    p: list[str] = []
    _bg(p, 900, 250)
    _card(p, 28, 28, 390, 194, "Нисходящий (Top-Down AI)", ["Семиотический подход", "Базы знаний, правила, логический вывод", "Моделирование речи и рассуждений"], stroke=CYAN, title_color=CYAN)
    _card(p, 482, 28, 390, 194, "Восходящий (Bottom-Up AI)", ["Биологический подход", "Нейронные сети и эволюция", "Нейрокомпьютеры и биокомпьютеры"], stroke=MINT, title_color=MINT)
    _arrow(p, 450, 75, 450, 175, color=GOLD, sw=3)
    _text(p, 450, 52, "Синтез", size=14, fill=GOLD, weight="bold")
    _text(p, 450, 198, "ПОЯ + ИИ", size=14, fill=GOLD, weight="bold")
    return _svg_doc(900, 250, p)


def svg_10_language_levels() -> str:
    p: list[str] = []
    _bg(p, 400, 440)
    levels = [
        ("Естественные языки", GOLD, CARD),
        ("Терминология предметной области", MINT, CARD),
        ("Языки высокого уровня", CYAN, PANEL_ALT),
        ("Языки низкого уровня (C)", CYAN, PANEL),
        ("Ассемблер (мнемокоды)", MUTED, PANEL),
        ("Машинный код процессора", MUTED, BG_DEEP),
    ]
    for idx, (label, border, bg) in enumerate(levels):
        y = 26 + idx * 66
        _rect(p, 82, y, 296, 52, fill=bg, stroke=border, rx=10)
        _text(p, 230, y + 26, label, size=15, fill=WHITE, weight="bold" if idx < 2 else "normal")
    _arrow(p, 26, 392, 26, 48, color=GOLD, sw=3.5)
    _text(p, 52, 220, ["У", "Р", "О", "В", "Е", "Н", "Ь"], size=13, fill=GOLD, weight="bold", line_gap=1.2)
    return _svg_doc(400, 440, p)


def svg_11_what_vs_how() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    _card(p, 28, 28, 390, 174, "Высокий уровень: ЧТО?", ["Максимально близок к задаче", "Предметная терминология", "Минимум машинных деталей"], fill=CARD, stroke=MINT, title_color=MINT)
    _card(p, 482, 28, 390, 174, "Низкий уровень: КАК?", ["В центре технология и машина", "Память, циклы, указатели", "Внепредметные понятия"], fill=PANEL, stroke=CORAL, title_color=CORAL)
    _arrow(p, 424, 115, 476, 115, color=GOLD, sw=3)
    return _svg_doc(900, 230, p)


def svg_12_language_diversity() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    _card(p, 32, 32, 250, 166, "> 8500 языков", ["Создано со времён", "первых ЭВМ; каждый", "год появляются новые"], fill=CARD, stroke=GOLD, title_color=GOLD)
    _card(p, 325, 32, 250, 166, "От единиц до млн", ["Нишевые языки команд", "vs массовые языки", "индустрии"], stroke=CYAN, title_color=CYAN)
    _card(p, 618, 32, 250, 166, "> 10 в работе", ["Профессионал сочетает", "много языков под", "разные задачи"], stroke=MINT, title_color=MINT)
    _arrow(p, 282, 115, 325, 115, color=GOLD)
    _arrow(p, 575, 115, 618, 115, color=CYAN)
    return _svg_doc(900, 230, p)


def svg_13_paradigms_evolution() -> str:
    p: list[str] = []
    _bg(p, 900, 240)
    stages = [
        ("1", "Ассемблер и", "архитектура ЭВМ", PANEL, MUTED),
        ("2", "Формула-", "ориентированные", PANEL, CYAN),
        ("3", "Процедурное,", "структурное", PANEL_ALT, CYAN),
        ("4", "Объектно-", "ориентированное", PANEL_ALT, CYAN),
        ("5", "Языково-", "ориентированное", CARD, GOLD),
    ]
    for idx, (num, l1, l2, fill, stroke) in enumerate(stages):
        x = 24 + idx * 174
        _rect(p, x, 54, 152, 124, fill=fill, stroke=stroke, rx=12)
        _text(p, x + 76, 84, f"Этап {num}", size=14, fill=stroke, weight="bold")
        _text(p, x + 76, 128, [l1, l2], size=14, fill=WHITE, weight="bold" if idx == 4 else "normal")
        if idx < 4:
            _arrow(p, x + 152, 116, x + 174, 116, color=GOLD, sw=2.2, head=8)
    _rect(p, 720, 14, 148, 32, fill=GOLD, stroke=GOLD, rx=16)
    _text(p, 794, 30, "Сейчас", size=15, fill=BG_DEEP, weight="bold")
    return _svg_doc(900, 240, p)


def svg_14_classifications() -> str:
    p: list[str] = []
    _bg(p, 960, 500)
    # Tree 1: By abstraction level
    _card(p, 320, 20, 320, 44, "Языки программирования (по уровню)", fill=CARD, stroke=GOLD, title_size=15)
    _card(p, 160, 92, 240, 44, "Высокого уровня", fill=PANEL_ALT, stroke=CYAN, title_size=15, title_color=WHITE)
    _card(p, 560, 92, 260, 44, "Низкого уровня: C / C++, Assembler", fill=PANEL, stroke=MUTED, title_size=14, title_color=WHITE)
    _arrow(p, 440, 64, 280, 92, color=GOLD)
    _arrow(p, 520, 64, 690, 92, color=MUTED)
    _card(p, 40, 168, 250, 56, "Общего назначения", ["Perl, Java, Python"], fill=PANEL, stroke=CYAN, title_size=15, title_color=CYAN)
    _card(p, 330, 168, 330, 56, "Предметно-ориентированные", ["Matlab, PL SQL, AutoLisp"], fill=CARD, stroke=MINT, title_size=15, title_color=MINT)
    _arrow(p, 250, 136, 165, 168, color=CYAN)
    _arrow(p, 310, 136, 495, 168, color=MINT)

    # Tree 2: By paradigm
    _card(p, 310, 256, 340, 44, "Языки программирования (по парадигме)", fill=CARD, stroke=GOLD, title_size=15)
    _card(p, 40, 332, 230, 58, "Императивные", ["C, Java, Perl"], fill=PANEL, stroke=CYAN, title_size=15, title_color=CYAN)
    _card(p, 360, 332, 240, 50, "Декларативные", fill=PANEL_ALT, stroke=MINT, title_size=15, title_color=MINT)
    _card(p, 690, 332, 230, 58, "Мультипарадигменные", ["Ruby"], fill=PANEL, stroke=GOLD, title_size=15, title_color=GOLD)
    _arrow(p, 410, 300, 155, 332, color=CYAN)
    _arrow(p, 480, 300, 480, 332, color=MINT)
    _arrow(p, 550, 300, 805, 332, color=GOLD)
    _card(p, 190, 418, 255, 58, "Функциональные языки", ["LISP, Haskell"], fill=PANEL, stroke=MINT, title_size=14, title_color=WHITE)
    _card(p, 515, 418, 265, 58, "Языки логического прогр.", ["Prolog"], fill=PANEL, stroke=MINT, title_size=14, title_color=WHITE)
    _arrow(p, 450, 382, 318, 418, color=MINT)
    _arrow(p, 510, 382, 648, 418, color=MINT)
    return _svg_doc(960, 500, p)


def svg_15_context_transformer() -> str:
    p: list[str] = []
    _bg(p, 960, 480)
    _rect(p, 24, 24, 270, 432, fill=PANEL, stroke=GOLD, rx=14)
    _text(p, 159, 52, "Контекст Задачи", size=18, fill=GOLD, weight="bold")
    _card(p, 44, 88, 230, 66, "Заказчики", fill=PANEL_ALT, stroke=GOLD, title_size=15, title_color=WHITE)
    _card(p, 44, 186, 230, 74, "Техническое задание", fill=PANEL_ALT, stroke=GOLD, title_size=15, title_color=WHITE)
    _card(p, 44, 294, 230, 84, "Сведения о", ["предметной области"], fill=PANEL_ALT, stroke=GOLD, title_size=15, title_color=WHITE)

    _rect(p, 336, 24, 288, 432, fill=PANEL_ALT, stroke=MINT, rx=14)
    _text(p, 480, 52, "Преобразователь", size=18, fill=MINT, weight="bold")
    _card(p, 356, 88, 248, 72, "Программисты", fill=CARD, stroke=MINT, title_size=16, title_color=WHITE)
    _card(p, 356, 192, 248, 88, "Предметно-", ["ориентированные языки"], fill=CARD, stroke=GOLD, title_size=16, title_color=GOLD)
    _card(p, 356, 312, 248, 120, "Контекст Программирования", ["Аппаратура, ОС, Окружение", "ЯП, Алгоритмы,", "структуры данных"], fill=PANEL, stroke=CYAN, title_size=15, title_color=CYAN, sub_size=13)

    _rect(p, 666, 24, 270, 432, fill=PANEL, stroke=CYAN, rx=14)
    _text(p, 801, 52, "Контекст Использования", size=18, fill=CYAN, weight="bold")
    _card(p, 686, 88, 230, 66, "Готовая программа", fill=CARD, stroke=CYAN, title_size=15, title_color=WHITE)
    _card(p, 686, 182, 230, 66, "Документация", fill=PANEL_ALT, stroke=CYAN, title_size=15, title_color=WHITE)
    _card(p, 686, 276, 230, 72, "Техническая поддержка", fill=PANEL_ALT, stroke=CYAN, title_size=15, title_color=WHITE)
    _card(p, 686, 372, 230, 64, "Пользователи", fill=PANEL_ALT, stroke=MINT, title_size=15, title_color=MINT)

    _arrow(p, 294, 150, 336, 150, color=GOLD, sw=3)
    _arrow(p, 294, 330, 336, 330, color=GOLD, sw=3)
    _arrow(p, 624, 150, 666, 150, color=MINT, sw=3)
    _arrow(p, 624, 330, 666, 330, color=CYAN, sw=3)
    return _svg_doc(960, 480, p)


def svg_16_dsl_approach() -> str:
    p: list[str] = []
    _bg(p, 960, 480)
    rows = [
        (32, "Программа на ПОЯ", ["Максимально приближена", "к описанию на ест. языке"], "Описание задачи на ест. языке", ["«…создать web-приложение", "для ведения каталога книг…»"], MINT),
        (182, "Реализация (трансляция)", ["Генерация кода", "из модели ПОЯ"], "Библиотека web-паттернов", ["Элементы управления,", "общие элементы сайтов"], CYAN),
        (332, "Готовая исполняемая", ["программа"], "Работающий сайт", ["Поиск по авторам", "и каталог книг"], GOLD),
    ]
    for y, l_title, l_sub, r_title, r_sub, stroke in rows:
        _card(p, 40, y, 360, 114, l_title, l_sub, fill=CARD, stroke=stroke, title_size=16, title_color=stroke)
        _card(p, 520, y, 400, 114, r_title, r_sub, fill=PANEL, stroke=stroke, title_size=16, title_color=WHITE)
        _arrow(p, 520, y + 57, 400, y + 57, color=stroke, sw=2.5, dash="6 4")
    _arrow(p, 220, 146, 220, 182, color=MINT, sw=3)
    _arrow(p, 220, 296, 220, 332, color=CYAN, sw=3)
    _arrow(p, 720, 146, 720, 182, color=MINT, sw=3)
    _arrow(p, 720, 296, 720, 332, color=CYAN, sw=3)
    return _svg_doc(960, 480, p)


def svg_17_dsl_positioning() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    _card(p, 30, 30, 250, 170, "ПОЯ (DSL)", ["Решает узкий круг", "задач конкретной", "предметной области"], fill=CARD, stroke=GOLD, title_color=GOLD)
    _card(p, 325, 30, 250, 170, "ЯОН (GPL)", ["C, Java, Python", "Универсальные языки", "широкого назначения"], stroke=CYAN, title_color=CYAN)
    _card(p, 620, 30, 250, 170, "Моделирование", ["UML", "Общие моделирующие", "языки без ПО"], stroke=MUTED, title_color=WHITE)
    _arrow(p, 280, 115, 325, 115, color=GOLD)
    _arrow(p, 575, 115, 620, 115, color=CYAN)
    return _svg_doc(900, 230, p)


def svg_18_software_qualities() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    items = [
        ("Функциональность", "Заказчик", GOLD),
        ("Надёжность", "Защита ввода", CYAN),
        ("Удобство", "Минимум шагов", MINT),
        ("Эффективность", "Память и CPU", CORAL),
        ("Сопровождение", "Разработчик", GOLD),
    ]
    for idx, (name, sub, col) in enumerate(items):
        x = 22 + idx * 174
        _card(p, x, 24, 158, 148, name, [sub], fill=CARD if idx == 4 else PANEL, stroke=col, title_size=14, title_color=col)
    _arrow(p, 616, 188, 796, 188, color=CORAL, sw=2.5)
    _arrow(p, 796, 188, 616, 188, color=GOLD, sw=2.5)
    _text(p, 706, 206, "компромисс", size=13, fill=MUTED, weight="bold")
    return _svg_doc(900, 230, p)


def svg_19_dsl_taxonomy_2x2() -> str:
    p: list[str] = []
    _bg(p, 900, 250)
    _text(p, 355, 28, "Статические (порядок не важен)", size=15, fill=CYAN, weight="bold")
    _text(p, 685, 28, "Динамические (порядок = алгоритм)", size=15, fill=GOLD, weight="bold")
    _text(p, 110, 92, "Графические", size=15, fill=MINT, weight="bold")
    _text(p, 110, 182, "Текстовые", size=15, fill=MINT, weight="bold")
    _card(p, 210, 50, 290, 82, "Схема без порядка", ["Диаграмма сущностей"], fill=PANEL, stroke=CYAN, title_size=15)
    _card(p, 530, 50, 330, 82, "Geometer's Sketchpad", ["Последовательность построений"], fill=CARD, stroke=GOLD, title_size=15)
    _card(p, 210, 146, 290, 82, "Декларативный текст", ["Конфигурация / SQL-схема"], fill=PANEL, stroke=MINT, title_size=15)
    _card(p, 530, 146, 330, 82, "Сценарий действий", ["Пошаговые формальные правила"], fill=PANEL_ALT, stroke=GOLD, title_size=15)
    return _svg_doc(900, 250, p)


def svg_20_dsl_toolchain() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    _card(p, 30, 36, 250, 158, "1. Язык (ПОЯ)", ["Абстрактный синтаксис", "Конкретная нотация"], stroke=GOLD, title_color=GOLD)
    _card(p, 325, 36, 250, 158, "2. Транслятор", ["Компилятор /", "интерпретатор платформ"], stroke=CYAN, title_color=CYAN)
    _card(p, 620, 36, 250, 158, "3. Среда (IDE)", ["Редактор кода, отладчик,", "профилировщик"], fill=CARD, stroke=MINT, title_color=MINT)
    _arrow(p, 280, 115, 325, 115, color=GOLD, sw=3)
    _arrow(p, 575, 115, 620, 115, color=MINT, sw=3)
    return _svg_doc(900, 230, p)


def svg_21_implementation_paths() -> str:
    p: list[str] = []
    _bg(p, 900, 240)
    paths = [
        ("1. Framework", "C#, Java, Python + библиотека", CYAN),
        ("2. Языковой workbench", "JetBrains MPS, MS DSL", GOLD),
        ("3. Модификация компилятора", "Среда Phoenix (.Net)", MINT),
        ("4. Собственный ЯП", "Лексер/парсер (lex, yacc)", CORAL),
    ]
    for idx, (title, sub, col) in enumerate(paths):
        x = 24 + (idx % 2) * 434
        y = 24 + (idx // 2) * 98
        _card(p, x, y, 418, 84, title, [sub], fill=CARD if idx == 1 else PANEL, stroke=col, title_size=16, title_color=col)
    return _svg_doc(900, 240, p)


def svg_22_compiler_pipeline() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    steps = [
        ("Исходный текст", "ПОЯ / ЯП", GOLD),
        ("Лексический анализ", "Токены (lex)", CYAN),
        ("Синтаксический разбор", "AST (yacc)", CYAN),
        ("Семантика", "Типы и правила", MINT),
        ("Генерация кода", "Целевой бинарник", GOLD),
    ]
    for idx, (title, sub, col) in enumerate(steps):
        x = 20 + idx * 176
        _card(p, x, 46, 152, 138, title, [sub], fill=CARD if idx == 2 else PANEL, stroke=col, title_size=13, title_color=col, sub_size=12)
        if idx < 4:
            _arrow(p, x + 152, 115, x + 176, 115, color=GOLD, sw=2.5, head=8)
    return _svg_doc(900, 230, p)


def svg_26_journal_lua() -> str:
    p: list[str] = []
    _bg(p, 960, 360)
    _card(p, 36, 98, 250, 148, "Основная программа", ["Autorun.EXE"], fill=CARD, stroke=GOLD, title_size=18, title_color=GOLD, sub_size=17)
    _card(p, 355, 98, 250, 148, "Интерпретатор Lua", ["Lua.DLL"], fill=PANEL_ALT, stroke=CYAN, title_size=18, title_color=CYAN, sub_size=17)
    _card(p, 674, 98, 250, 148, "Конфигурационный файл", ["autorun.Lua"], fill=PANEL, stroke=MINT, title_size=17, title_color=MINT, sub_size=17)
    _arrow(p, 286, 172, 355, 172, color=GOLD, sw=3.5)
    _text(p, 320, 74, ["Загружает и", "вызывает"], size=13, fill=GOLD)
    _arrow(p, 605, 172, 674, 172, color=MINT, sw=3.5)
    _text(p, 640, 74, ["Загружает и", "исполняет"], size=13, fill=MINT)
    _text(p, 480, 304, "Отделение предметного сценария на Lua от скомпилированного ядра C++/EXE", size=14, fill=MUTED)
    return _svg_doc(960, 360, p)


def svg_30_dynamic_geometry_model() -> str:
    p: list[str] = []
    _bg(p, 960, 440)
    _card(p, 40, 32, 880, 88, "Динамическая геометрия как предметная область и ПОЯ", ["Прямые геометрические построения задают параметрический граф зависимостей и инварианты"], fill=CARD, stroke=GOLD, title_size=19)
    _card(p, 40, 152, 260, 236, "Интерфейс учителя", ["Конструирование задачи", "Выбор инструментов ученика", "Целевые свойства фигуры"], stroke=CYAN, title_color=CYAN)
    _card(p, 350, 152, 260, 236, "Геометрическое ядро", ["Точки, прямые, окружности", "Пересчёт при перетаскивании", "Проверка эквивалентности"], fill=PANEL_ALT, stroke=MINT, title_color=MINT)
    _card(p, 660, 152, 260, 236, "Интерфейс ученика", ["Доступная панель команд", "Живой чертёж (песочница)", "Обратная связь по задаче"], stroke=GOLD, title_color=GOLD)
    _arrow(p, 300, 270, 350, 270, color=CYAN, sw=3)
    _arrow(p, 610, 270, 660, 270, color=MINT, sw=3)
    return _svg_doc(960, 440, p)


def svg_36_rad_to_workbench() -> str:
    p: list[str] = []
    _bg(p, 960, 440)
    _card(p, 40, 44, 400, 154, "Визуальные RAD-среды (Delphi)", ["Инспектор свойств + формы", "Фиксированный набор компонент", "Генерация обработчиков событий"], stroke=CYAN, title_color=CYAN)
    _card(p, 520, 44, 400, 154, "Языковые воркбенчи (JetBrains MPS)", ["Проекционный редактор ПОЯ", "Пользовательские конструкции языка", "Трансляция в целевой код (Java)"], fill=CARD, stroke=GOLD, title_color=GOLD)
    _arrow(p, 440, 121, 520, 121, color=GOLD, sw=4)
    _card(p, 120, 242, 720, 142, "От визуального конструктора интерфейса к собственному ПОЯ", ["Переход от настройки готовых виджетов к проектированию семантики, редактора и генератора", "для конкретной предметной области (часть III: практика в Delphi и JetBrains MPS)"], fill=PANEL_ALT, stroke=MINT, title_color=MINT)
    _arrow(p, 240, 198, 320, 242, color=CYAN, sw=2.5)
    _arrow(p, 720, 198, 640, 242, color=GOLD, sw=2.5)
    return _svg_doc(960, 440, p)


def svg_37_delphi_rad_cycle() -> str:
    p: list[str] = []
    _bg(p, 900, 230)
    _card(p, 28, 34, 250, 162, "Дизайнер формы", ["Визуальная вёрстка", "интерфейса без ручного кода"], stroke=CYAN, title_color=CYAN)
    _card(p, 325, 34, 250, 162, "События и свойства", ["Автогенерация каркаса", "метода-обработчика"], fill=CARD, stroke=GOLD, title_color=GOLD)
    _card(p, 622, 34, 250, 162, "Рефакторинг модели", ["Согласованное переименование", "классов и модулей"], stroke=MINT, title_color=MINT)
    _arrow(p, 278, 115, 325, 115, color=GOLD, sw=3)
    _arrow(p, 575, 115, 622, 115, color=MINT, sw=3)
    return _svg_doc(900, 230, p)


def svg_54_geogebra_lab() -> str:
    p: list[str] = []
    _bg(p, 960, 400)
    _card(p, 36, 40, 270, 140, "1. Алгебраическая панель", ["f(x) = a·x² + b·x + c", "Ползунки параметров"], stroke=CYAN, title_color=CYAN)
    _card(p, 345, 40, 270, 140, "2. Полотно построений", ["Точки, прямые, касательные", "Вписанные фигуры"], fill=CARD, stroke=GOLD, title_color=GOLD)
    _card(p, 654, 40, 270, 140, "3. Проверка гипотез", ["След точки (Locus)", "Учебный эксперимент"], stroke=MINT, title_color=MINT)
    _arrow(p, 306, 110, 345, 110, color=GOLD, sw=3)
    _arrow(p, 615, 110, 654, 110, color=MINT, sw=3)
    # Minimal coordinate diagram
    _rect(p, 36, 206, 888, 158, fill=PANEL, stroke=PANEL_ALT, rx=12)
    _arrow(p, 80, 330, 880, 330, color=MUTED, sw=1.5, head=7)
    _arrow(p, 180, 350, 180, 222, color=MUTED, sw=1.5, head=7)
    p.append('<path d="M 100 326 Q 340 218 620 310 T 850 245" fill="none" stroke="#6BC5E8" stroke-width="3.5"/>')
    _circle(p, 370, 268, 6, fill=GOLD, stroke=WHITE)
    _circle(p, 620, 310, 6, fill=MINT, stroke=WHITE)
    _text(p, 520, 240, "Двунаправленная связь: формула ↔ чертёж в реальном времени", size=15, fill=WHITE, weight="bold")
    return _svg_doc(960, 400, p)


def svg_55_summary_emblem() -> str:
    p: list[str] = []
    _bg(p, 900, 260)
    _card(p, 36, 44, 240, 172, "Модель предметной области", ["Уровни абстракции", "«Что?» вместо «Как?»"], stroke=GOLD, title_color=GOLD)
    _card(p, 330, 44, 240, 172, "Учебное ПО", ["Динамическая геометрия", "Интерфейс учителя/ученика"], fill=CARD, stroke=CYAN, title_color=CYAN)
    _card(p, 624, 44, 240, 172, "Инструментарии", ["Lua, Delphi, JetBrains MPS", "Сборка из Typst → PPT"], stroke=MINT, title_color=MINT)
    _arrow(p, 276, 130, 330, 130, color=GOLD, sw=3.5)
    _arrow(p, 570, 130, 624, 130, color=MINT, sw=3.5)
    return _svg_doc(900, 260, p)


FIGURES: dict[str, Callable[[], str]] = {
    "gen-01-dsl-overview.svg": svg_01_dsl_overview,
    "gen-09-ai-approaches.svg": svg_09_ai_approaches,
    "gen-10-language-levels.svg": svg_10_language_levels,
    "gen-11-what-vs-how.svg": svg_11_what_vs_how,
    "gen-12-language-diversity.svg": svg_12_language_diversity,
    "gen-13-paradigms-evolution.svg": svg_13_paradigms_evolution,
    "gen-14-classifications.svg": svg_14_classifications,
    "gen-15-context-transformer.svg": svg_15_context_transformer,
    "gen-16-dsl-approach.svg": svg_16_dsl_approach,
    "gen-17-dsl-positioning.svg": svg_17_dsl_positioning,
    "gen-18-software-qualities.svg": svg_18_software_qualities,
    "gen-19-dsl-taxonomy-2x2.svg": svg_19_dsl_taxonomy_2x2,
    "gen-20-dsl-toolchain.svg": svg_20_dsl_toolchain,
    "gen-21-implementation-paths.svg": svg_21_implementation_paths,
    "gen-22-compiler-pipeline.svg": svg_22_compiler_pipeline,
    "gen-26-journal-lua.svg": svg_26_journal_lua,
    "gen-30-dynamic-geometry-model.svg": svg_30_dynamic_geometry_model,
    "gen-36-rad-to-workbench.svg": svg_36_rad_to_workbench,
    "gen-37-delphi-rad-cycle.svg": svg_37_delphi_rad_cycle,
    "gen-54-geogebra-lab.svg": svg_54_geogebra_lab,
    "gen-55-summary-emblem.svg": svg_55_summary_emblem,
}


def generate_all(output_dir: Path | None = None) -> list[Path]:
    """Сгенерировать все 21 векторные SVG-схемы в каталог output_dir."""
    target = output_dir or (Path(__file__).resolve().parent / "media" / "generated")
    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, builder in FIGURES.items():
        path = target / filename
        path.write_text(builder(), encoding="utf-8")
        written.append(path)
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Генератор SVG-иллюстраций презентации ПОЯ.")
    parser.add_argument("--output-dir", type=Path, default=None, help="Каталог вывода SVG-файлов.")
    args = parser.parse_args(argv)
    written = generate_all(args.output_dir)
    print(f"Сгенерировано {len(written)} SVG-схем в {written[0].parent}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

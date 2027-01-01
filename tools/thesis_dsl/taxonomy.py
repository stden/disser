"""Сопоставимые варианты построения ПОЯ; строки не являются непересекающимися классами."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageRoute:
    key: str
    notation: str
    implementation: str
    advantage: str
    limitation: str


LANGUAGE_ROUTES = (
    LanguageRoute("parser", "Самостоятельный текст", "Ручной анализатор или генератор по грамматике (ANTLR)", "Свобода синтаксиса; явное дерево", "Редактор и диагностика требуют разработки"),
    LanguageRoute("embedded", "Внутренний язык", "API, функции и строители Python, Ruby, Kotlin", "Повторное использование среды носителя", "Синтаксис и допустимые операции ограничивает носитель"),
    LanguageRoute("text-workbench", "Текстовый воркбенч", "Грамматика и метамодель; Xtext", "Анализатор, редактор и проверки согласованы", "Зависимость от инфраструктуры среды"),
    LanguageRoute("projectional", "Проекционный редактор", "Непосредственное редактирование АС; MPS", "Композиция нотаций без повторного разбора", "Специальный редактор и непривычное хранение"),
    LanguageRoute("visual", "Графическая или табличная модель", "Метамодель, ограничения и преобразование в код", "Предметные связи видимы эксперту", "Нужны точная семантика и удобное сравнение версий"),
    LanguageRoute("schema", "YAML/JSON со схемой", "Структурная схема и предметный валидатор", "Быстрый запуск; стандартный обмен данными", "Схема структуры не задаёт предметную семантику"),
    LanguageRoute("controlled", "Контролируемый естественный язык", "Шаблоны EARS или шаги Gherkin с обработчиками", "Низкий порог чтения и обсуждения", "Неисполняемые шаблоны требуют реализации смысла"),
)


def render_taxonomy():
    headings = ("Нотация / вариант", "Механизм", "Основной выигрыш", "Цена ограничения")
    rows = [headings, *((row.notation, row.implementation, row.advantage, row.limitation)
                        for row in LANGUAGE_ROUTES)]
    cells = ",\n  ".join("[" + cell + "]" for row in rows for cell in row)
    return ('// Порождено tools.thesis_dsl.taxonomy; править Python-источник.\n'
            '#set text(size: 10pt)\n#table(columns: (1fr, 1.5fr, 1.4fr, 1.5fr), inset: 4pt,\n  '
            + cells + ',\n)\n')

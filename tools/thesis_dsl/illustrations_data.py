"""Единственный декларативный реестр подписей, узлов, связей и исходных чисел.

Исторические числа обзора перенесены из указанных Typst-источников без
обновления или повторной интерпретации. Живые показатели и паспорт задаются
ссылками binding и разрешаются механизмом генерации из профильных модулей.
"""

from dataclasses import dataclass, replace

from .metrics import CONFIDENCE_PERCENT


@dataclass(frozen=True)
class Node:
    id: str
    title: str
    text: str = ""
    role: str = "normal"


@dataclass(frozen=True)
class Layer:
    id: str
    title: str
    nodes: tuple[Node, ...]


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    label: str = ""


@dataclass(frozen=True)
class Diagram:
    name: str
    title: str
    layers: tuple[Layer, ...]
    edges: tuple[Edge, ...] = ()
    note: str = ""
    sources: tuple[str, ...] = ()
    binding: str = ""


@dataclass(frozen=True)
class ChartRow:
    label: str
    values: tuple[float, ...]
    annotation: str = ""


@dataclass(frozen=True)
class Panel:
    title: str
    kind: str
    rows: tuple[ChartRow, ...]
    columns: tuple[str, ...] = ()
    unit: str = ""


@dataclass(frozen=True)
class Chart:
    name: str
    title: str
    panels: tuple[Panel, ...]
    note: str = ""
    sources: tuple[str, ...] = ()
    binding: str = ""


@dataclass(frozen=True)
class Profile:
    name: str
    width: int
    font_size: int
    padding: int
    columns: int


PROFILES = (
    Profile("dissertation", 980, 24, 32, 3),
    Profile("abstract", 680, 25, 38, 2),
)

CONDITIONS = (
    ("A_python", "Python"),
    ("B_spec", "Markdown-спецификация + Python"),
    ("C_dsl", "ПОЯ ADSL + валидатор"),
    ("K_A_none", "Без знания: Python"),
    ("K_B_glossary", "Глоссарий + Python"),
    ("K_C_dsl", "Знание в ПОЯ ADSL-K: JSON основной серии"),
)

# Краткие видовые подписи: тот же источник, различные полосы набора.
COMPACT_NODE_LABELS = {
    "spec": "По спецификации",
    "dp": "Покрытие концептов сценариями",
    "ps": "Корректная метамодель",
    "sc": "Сборка и тесты",
}
COMPACT_NODE_VIEWS = {
    "structure": Node(
        "structure",
        "Контроль формы",
        "Ограниченное декодирование;\nлибо валидатор ↔ агент",
    ),
}

MODEL_LEFT = (
    Node("domain", "L_D: предметная модель", "Концепты, отношения и атрибуты"),
    Node("process", "L_P = P ∪ K", "P ∩ K = ∅; сценарии и навыки с контрактами"),
    Node("syntax", "L_S: конструкции ПОЯ", "Метамодель, грамматика и семантика"),
    Node("artifacts", "Артефакты", "Код, конфигурации, документы, тесты"),
)

MODEL_RIGHT = (
    Node("trace", "Φ и Ψ", "Трассировки, версии и происхождение"),
    Node("ambiguity", "Amb_B(σ,H)", "Различие допустимых интерпретаций на границе"),
    Node(
        "impact",
        "Типизированное влияние η",
        "Affη = Reach_Dη(δ)\nPη: локальные контракты\nSη: валидация экспертом\nПри смешанных путях — Sη",
        "accent",
    ),
)

CO_DESIGN_CELLS = (
    ("Понятия", "Ситуации", "—", "Выбор нотации", "Правила и оракул"),
    ("Онтология", "Запись правила", "Метамодель", "Грамматика", "—"),
    ("—", "Целостность", "Утверждение", "Редактор", "Инварианты"),
    ("Полнота L_D", "—", "Связи Φ", "—", "Проверки"),
)

CO_DESIGN_BREAKS = {
    "Онтология": "Онто-\nлогия",
    "Метамодель": "Мета-\nмодель",
    "Грамматика": "Грам-\nматика",
    "Целостность": "Целост-\nность",
    "Утверждение": "Утверж-\nдение",
    "Инварианты": "Инвари-\nанты",
}

RESEARCH_COLUMNS = ("Задача", "Глава", "Результат")

RESEARCH_ROWS = (
    ("Анализ обмена знаниями", "1. Анализ", "Проблема и требования"),
    ("Модель знаний и навыков", "2. Модель M", "1. Модель и контракты K"),
    ("Проектирование ПОЯ", "3. Методика", "2. Методика ПОЯ"),
    ("Синтез и верификация", "3. Методы", "3. Проверка и эскалация"),
    ("Эксперимент и пилот", "4. Платформа", "4. Архитектура и оценка"),
)

RESEARCH_NOTE = "Три леммы: неоднозначность; типизированный обход; регенерация. Защита проверяющего контура; текстовый ADSL-K."

EXPERIMENT_LABELS = (
    "1A · Python",
    "1B · спецификация + Python",
    "1C · ПОЯ ADSL",
    "2A · без знания",
    "2B · глоссарий + Python",
    "2C · ADSL-K (JSON)",
    "ADSL-K: текст, перекодирование",
)

EXPERIMENT_RECODING_NOTE = "Текстовый ADSL-K — перекодирование сохранённых программ; новых генераций и повторной оценки корректности не проводилось."

EVIDENCE_COLUMN_LABELS = {
    "Анализ литературы": "Литература",
    "Формальное доказательство": "Доказательство",
    "Вычислительный эксперимент": "Эксперимент",
    "Пилотный проект": "Пилот",
    "Люди и внедрения": "Люди и внедрения",
}

CONDITION_SHORT_LABELS = {
    "A_python": "Python",
    "B_spec": "Спецификация + Python",
    "C_dsl": "ADSL",
    "K_A_none": "Без знания",
    "K_B_glossary": "Глоссарий",
    "K_C_dsl": "ADSL-K",
}

CO_DESIGN_HEADINGS = {
    "dissertation": (
        "Концепты",
        "Сценарии",
        "Абстрактный синтаксис",
        "Конкретный синтаксис",
        "Проверки",
    ),
    "abstract": ("Понятия", "Сценарии", "АС", "КС", "Проверки"),
}
CO_DESIGN_ROLES = {
    "dissertation": ("Эксперт", "ИИ-\nассистент", "Программист", "Платформа"),
    "abstract": ("Эксперт", "ИИ-\nассистент", "Програм-\nмист", "Платформа"),
}
CO_DESIGN_LEGEND = "АС — абстрактный синтаксис; КС — конкретный синтаксис"
RESEARCH_INTRO = (
    "Проблема: разрыв между знанием и реализацией",
    "Цель: компьютерная поддержка согласования знаний",
)
MODEL_TRACES = (
    Edge("process", "domain", "Φ_D"),
    Edge("syntax", "process", "Φ_P"),
    Edge("artifacts", "syntax", "Φ_S"),
)
EXPERIMENT_HEADERS = (f"Правильно; {CONFIDENCE_PERCENT} % ДИ", "Медиана лексем")
MAP_AXES = "Автономия ИИ ↑; формальность знания →"
RESEARCH_HEADINGS = {
    "goal": "Проблема: семантический разрыв знания и реализации",
    "tasks": "Задачи исследования",
    "chapters": "Содержание работы",
    "proof": "Формальные основания: пять утверждений и три леммы",
    "positions": "Положения на защиту",
    "methods": "Методы и представление знания",
}
RESEARCH_ADDITIONS = (
    Node(
        "skills", "Контракты навыков K", "Входы, выходы, условия принятия и остановки"
    ),
    Node(
        "escalation",
        "Эскалация и защита контура",
        "Ask со свидетельством; независимый оракул и область записи",
    ),
    Node(
        "adsl-text",
        "Текстовый ADSL-K",
        "Перекодирование сохранённых AST; новая серия ИИ не проводилась",
    ),
)
EXPERIMENT_PANEL_TITLES = (
    f"Правильные решения: {CONFIDENCE_PERCENT} % интервал Уилсона",
    "Объём артефактов: медиана лексем",
)
EXPERIMENT_NOTE_TEMPLATE = (
    "Прогоны двух серий: {total}. Текстовый ADSL-K: перекодированы {records} сохранённых программ; "
    "медиана {median:g} лексем. Новых генераций и повторной оценки корректности не проводилось. "
    "Анализ чувствительности при обоих уточнениях критерия (без знания; глоссарий; ADSL-K): {counts}. "
    "Трудозатраты не измерялись."
)
HEATMAP_NOTE = "В ячейке число правильных решений из четырёх: две модели и два повтора."


_DATA = (
    Chart(
        "abstraction-ladder",
        "Соотношение намерения и способа вычисления",
        (
            Panel(
                "Лестница абстракции",
                "stacked",
                (
                    ChartRow(
                        "Естественный язык",
                        (1.0, 0.0),
                        "Нет формальной семантики; читают все",
                    ),
                    ChartRow(
                        "Модельно-ориентированные описания",
                        (0.85, 0.15),
                        "Формальная семантика; аналитики и архитекторы",
                    ),
                    ChartRow(
                        "Декларативные языки и ПОЯ",
                        (0.75, 0.25),
                        "Формальная семантика; эксперт предметной области",
                    ),
                    ChartRow(
                        "Языки четвёртого поколения",
                        (0.6, 0.4),
                        "Формальная семантика; подготовленные пользователи",
                    ),
                    ChartRow(
                        "Языки высокого уровня",
                        (0.4, 0.6),
                        "Формальная семантика; программисты",
                    ),
                    ChartRow(
                        "Языки ассемблера",
                        (0.15, 0.85),
                        "Формальная семантика; системные программисты",
                    ),
                    ChartRow(
                        "Машинный код",
                        (0.03, 0.97),
                        "Формальная семантика; знание архитектуры машины",
                    ),
                ),
                ("«Что»: намерение в понятиях задачи", "«Как»: способ вычисления"),
            ),
        ),
        "Доли схематичны и не являются результатом измерений.",
    ),
    Diagram(
        "agent-architecture",
        "Устройство кодового агента",
        (
            Layer(
                "people",
                "Участники",
                (
                    Node(
                        "expert",
                        "Эксперт",
                        "Предметные правила; смысловая приёмка",
                        "accent",
                    ),
                    Node(
                        "programmer",
                        "Программист",
                        "Обвязка; рецензирование; одобрение",
                        "accent",
                    ),
                ),
            ),
            Layer(
                "harness",
                "Обвязка агента",
                (
                    Node("model", "Языковая модель", "План → действие → наблюдение"),
                    Node(
                        "context",
                        "Направляющие",
                        "Инструкции, навыки, спецификации, ПОЯ",
                    ),
                    Node(
                        "sensors",
                        "Сенсоры",
                        "Тесты, типы, линтеры, валидатор",
                    ),
                ),
            ),
            Layer(
                "runtime",
                "Инструменты и среда",
                (
                    Node(
                        "tools",
                        "Инструменты MCP",
                        "Файлы, терминал, браузер, сервисы",
                    ),
                    Node(
                        "environment",
                        "Среда",
                        "Репозиторий; ограниченная песочница",
                    ),
                ),
            ),
        ),
        (
            Edge("expert", "model", "задача"),
            Edge("programmer", "context", "настройка"),
            Edge("model", "tools"),
            Edge("tools", "environment"),
            Edge("environment", "sensors", "обратная связь"),
            Edge("sensors", "programmer", "решение об одобрении"),
        ),
    ),
    Chart(
        "agent-pr-acceptance",
        "Принятие запросов на изменение",
        (
            Panel(
                "AIDev-pop: репозитории более 500 звёзд",
                "bar",
                (
                    ChartRow("Люди", (76.8,)),
                    ChartRow("OpenAI Codex", (65.3,)),
                    ChartRow("Claude Code", (52.5,)),
                    ChartRow("Cursor", (51.4,)),
                    ChartRow("Devin", (48.9,)),
                    ChartRow("Агент GitHub Copilot", (38.2,)),
                ),
                unit="%",
            ),
        ),
        "Источник: Li, Zhang, Hassan, arXiv:2507.15003 v1, таблица 5.",
    ),
    Diagram(
        "aidlc-phases",
        "Фазы AI-DLC Workflows 2.0",
        (
            Layer(
                "init",
                "Фаза 0. Инициализация",
                (
                    Node(
                        "init",
                        "Служебная фаза",
                        "Пространство и состояние",
                    ),
                ),
            ),
            Layer(
                "ideation",
                "Фаза 1. Осмысление",
                (
                    Node(
                        "idea",
                        "Ideation",
                        "Намерение, границы, передача",
                    ),
                ),
            ),
            Layer(
                "inception",
                "Фаза 2. Замысел",
                (
                    Node(
                        "inception",
                        "Inception",
                        "Требования, контракты, план поставки",
                    ),
                ),
            ),
            Layer(
                "construction",
                "Фаза 3. Построение",
                (
                    Node(
                        "construction",
                        "Construction: болтами",
                        "Проектирование, код, сборка, тесты",
                    ),
                ),
            ),
            Layer(
                "operation",
                "Фаза 4. Эксплуатация",
                (
                    Node(
                        "operation",
                        "Operation",
                        "Развёртывание, мониторинг, обратная связь",
                    ),
                ),
            ),
        ),
        (
            Edge("init", "idea"),
            Edge("idea", "inception"),
            Edge("inception", "construction"),
            Edge("construction", "operation"),
        ),
        "Неслужебные стадии завершаются решением человека; состав стадий определяется областью работы.",
    ),
    Diagram(
        "aidlc-stage-cycle",
        "Цикл стадии AI-DLC и обучение",
        (
            Layer(
                "inputs",
                "Контекст и уточнение",
                (
                    Node("rules", "Правила", "Организация → команда → проект → фаза"),
                    Node(
                        "questions",
                        "Уточняющие вопросы",
                        "Варианты A–E и «другое»",
                    ),
                    Node(
                        "answers",
                        "Ответы участников",
                        "Эксперт и программист",
                        "accent",
                    ),
                ),
            ),
            Layer(
                "work",
                "Артефакт и проверка",
                (
                    Node(
                        "artifact",
                        "Артефакт стадии",
                        "План, требования, проект, код",
                    ),
                    Node("check", "Проверка", "Вычислительные сенсоры и рецензент"),
                    Node("learn", "Кандидаты в правила", "Из правок человека"),
                ),
            ),
            Layer(
                "decisions",
                "Решения человека",
                (
                    Node(
                        "learning",
                        "Принятие правила",
                        "Принять или отклонить",
                        "accent",
                    ),
                    Node(
                        "gate",
                        "Ворота одобрения",
                        "Одобрить или потребовать изменений",
                        "accent",
                    ),
                    Node("next", "Следующая стадия", "Журнал и трассируемость"),
                ),
            ),
        ),
        (
            Edge("rules", "questions", "контекст"),
            Edge("questions", "answers"),
            Edge("answers", "artifact"),
            Edge("artifact", "check"),
            Edge("check", "artifact", "замечания"),
            Edge("check", "learn"),
            Edge("learn", "learning"),
            Edge("learning", "rules", "новое правило или сенсор"),
            Edge("learning", "gate"),
            Edge("gate", "next", "одобрено"),
            Edge("gate", "artifact", "изменения"),
        ),
    ),
    Chart(
        "approaches-map",
        "Форма передачи знания и автономия ИИ",
        (
            Panel(
                "Качественная карта подходов",
                "scatter",
                (
                    ChartRow("Разработка по техническому заданию", (1, 0, 0)),
                    ChartRow("Платформы знаний", (1.15, 0.45, 0)),
                    ChartRow("4GL и low-code", (2.1, 0.55, 0)),
                    ChartRow("MDA и MBSE", (2.75, 0.9, 0)),
                    ChartRow("Языковые воркбенчи и ПОЯ", (3.05, 0.05, 0)),
                    ChartRow("Автодополнение", (0.15, 1, 1)),
                    ChartRow("Диалоговые ассистенты", (0.35, 2, 1)),
                    ChartRow("Вайб-кодинг", (0.05, 3.05, 1)),
                    ChartRow("Инженерия контекста", (1.1, 3, 1)),
                    ChartRow("Фоновые агенты", (0.95, 3.9, 1)),
                    ChartRow("SDD: Kiro, Spec Kit", (2, 3.05, 1)),
                    ChartRow("Tessl", (2.25, 3.5, 1)),
                    ChartRow("AI-DLC", (1.95, 4.05, 1)),
                    ChartRow("Верифицированная генерация: Dafny, Lean", (3.55, 2.7, 1)),
                    ChartRow("ПОЯ, агенты и разрешимая проверка", (3.55, 3.8, 2)),
                ),
                (
                    "Неявное знание",
                    "Документы и инструкции",
                    "Полуформальная спецификация",
                    "Формальная модель или язык",
                ),
            ),
        ),
        "Карта качественная. По вертикали возрастает автономия; по горизонтали — формальность знания.",
    ),
    Chart(
        "approaches-timeline",
        "Сближение языковых средств и искусственного интеллекта",
        (
            Panel(
                "Хронология двух траекторий",
                "timeline",
                (
                    ChartRow("FORTRAN", (1957, 0)),
                    ChartRow("COBOL", (1959, 0)),
                    ChartRow("SQL", (1974, 0)),
                    ChartRow("4GL: Дж. Мартин", (1982, 0)),
                    ChartRow("MDA: OMG", (2001, 0)),
                    ChartRow("Language-oriented programming: M. Ward", (1994, 0)),
                    ChartRow(
                        "Языково-ориентированное программирование: С. Дмитриев",
                        (2005, 0),
                    ),
                    ChartRow("Языковые воркбенчи", (2005, 0)),
                    ChartRow("Prolog", (1972, 1)),
                    ChartRow("Экспертные системы: 1980-е", (1980, 1)),
                    ChartRow("Трансформеры", (2017, 1)),
                    ChartRow("GitHub Copilot", (2021, 1)),
                    ChartRow("ChatGPT", (2022, 1)),
                    ChartRow("SWE-bench", (2023, 1)),
                    ChartRow("MCP", (2024, 1)),
                    ChartRow("Агенты, SDD, AI-DLC и навыки", (2025, 1)),
                    ChartRow("SWE-Bench Pro V2", (2026, 1)),
                ),
                ("Языки и модели", "Искусственный интеллект"),
            ),
        ),
        "Вехи языков и ИИ; интервалы между событиями условны.",
    ),
    Chart(
        "bottleneck-shift",
        "Смещение узкого места разработки",
        (
            Panel(
                "Условное распределение усилий",
                "stacked",
                (
                    ChartRow("Без ИИ", (0.25, 0.5, 0.25)),
                    ChartRow("С агентами", (0.38, 0.17, 0.45)),
                ),
                (
                    "Постановка и спецификация",
                    "Написание кода",
                    "Проверка и рецензирование",
                ),
            ),
        ),
        "Доли условны. SpecFirst: +6,9–21,3 % тестов; HiL-Bench: 75–89 % → 4–24 %. Faros 2026: рецензирование ×5,4; дефекты +54 %. LinearB: ожидание первого ревью с ИИ ×4,6; агенты ×5,3.",
    ),
    Diagram(
        "co-design",
        "Совместное проектирование ПОЯ",
        (
            Layer(
                "concepts",
                "1. Концепты",
                (
                    Node(
                        "expert_concepts", "Эксперт", "Описывает понятия своими словами"
                    ),
                    Node("ai_concepts", "ИИ-ассистент", "Извлекает черновую онтологию"),
                    Node(
                        "platform_concepts",
                        "Платформа",
                        "Проверка полноты L_D",
                        "accent",
                    ),
                ),
            ),
            Layer(
                "scenarios",
                "2. Сценарии",
                (
                    Node("expert_cases", "Эксперт", "Описывает типовые ситуации"),
                    Node("ai_cases", "ИИ-ассистент", "Предлагает формализацию"),
                    Node("programmer_cases", "Программист", "Проверяет целостность"),
                ),
            ),
            Layer(
                "abstract",
                "3. Абстрактный синтаксис",
                (
                    Node("ai_model", "ИИ-ассистент", "Черновик метамодели"),
                    Node("programmer_model", "Программист", "Утверждает метамодель"),
                    Node("platform_traces", "Платформа", "Трассировка Φ", "accent"),
                ),
            ),
            Layer(
                "concrete",
                "4. Конкретный синтаксис",
                (
                    Node("expert_syntax", "Эксперт", "Выбирает понятную нотацию"),
                    Node("ai_syntax", "ИИ-ассистент", "Черновик грамматики и примеры"),
                    Node("programmer_syntax", "Программист", "Грамматика и редактор"),
                ),
            ),
            Layer(
                "tests",
                "5. Проверки",
                (
                    Node(
                        "expert_rules",
                        "Эксперт",
                        "Формулирует правила и независимые ожидания",
                    ),
                    Node("programmer_tests", "Программист", "Инварианты и тесты"),
                    Node(
                        "platform_checks",
                        "Платформа",
                        "Валидатор и журнал решений",
                        "accent",
                    ),
                ),
            ),
        ),
        note="ИИ-ассистент предлагает; эксперт и программист утверждают; платформа проверяет и связывает результат с M.",
    ),
    Diagram(
        "doc-as-program",
        "Документ как программа",
        (
            Layer(
                "specifications",
                "Единые источники",
                (
                    Node(
                        "domain_specs",
                        "Предметные спецификации",
                        "Данные, конвейеры, диаграммы, метрики",
                    ),
                    Node(
                        "norm_specs",
                        "Нормативные спецификации",
                        "Структура, оформление, нормоконтроль",
                    ),
                ),
            ),
            Layer(
                "generation",
                "Проекции",
                (
                    Node(
                        "generation",
                        "Интерпретаторы и генераторы",
                        "data_runtime, regen_from_spec --apply/--diff, compute_*",
                    ),
                ),
            ),
            Layer(
                "outputs",
                "Производные артефакты",
                (
                    Node(
                        "dashboard",
                        "Код и данные",
                        "Дашборд; маркированные блоки spec:start/spec:end",
                    ),
                    Node("document", "Текст работы", "Числа и таблицы из спецификаций"),
                    Node(
                        "support",
                        "Справочные материалы",
                        "Презентация и автоматические проверки",
                    ),
                ),
            ),
            Layer(
                "ci",
                "Непрерывная интеграция",
                (
                    Node(
                        "check",
                        "Контроль дрейфа",
                        "Проверка и устранение дрейфа",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("domain_specs", "generation"),
            Edge("norm_specs", "generation"),
            Edge("generation", "dashboard"),
            Edge("generation", "document"),
            Edge("generation", "support"),
            Edge("support", "check"),
        ),
    ),
    Diagram(
        "dsl-lifecycle",
        "Жизненный цикл ПОЯ",
        (
            Layer(
                "initialization",
                "Определение границ",
                (
                    Node(
                        "initialize",
                        "1. Инициализация",
                        "Роли, цели и границы",
                    ),
                ),
            ),
            Layer(
                "design",
                "Наполнение модели",
                (
                    Node(
                        "analysis",
                        "2. Анализ предметной области",
                        "Эксперт и ИИ-ассистент; L_D",
                    ),
                    Node(
                        "design",
                        "3. Проектирование",
                        "Сценарии, навыки, конструкции, трассировки",
                    ),
                ),
            ),
            Layer(
                "evolution",
                "Проверка и эволюция",
                (
                    Node(
                        "validation",
                        "4. Валидация",
                        "Смысловая проверка; сценарные тесты",
                    ),
                    Node(
                        "maintenance",
                        "5. Сопровождение",
                        "Версии и зависимые артефакты",
                    ),
                ),
            ),
        ),
        (
            Edge("initialize", "analysis"),
            Edge("analysis", "design"),
            Edge("design", "validation"),
            Edge("validation", "design", "замечания эксперта"),
            Edge("validation", "maintenance"),
            Edge("maintenance", "analysis", "изменение предметной области"),
        ),
    ),
    Diagram(
        "dsl-quad",
        "ПОЯ = ⟨АС, КС, Сем, Огр⟩",
        (
            Layer(
                "participants",
                "Участники",
                (
                    Node(
                        "expert",
                        "Эксперт",
                        "Работа в привычной нотации",
                        "accent",
                    ),
                    Node(
                        "programmer", "Программист", "Проектирует язык и инфраструктуру"
                    ),
                ),
            ),
            Layer(
                "syntax",
                "Синтаксис",
                (
                    Node(
                        "concrete",
                        "КС: конкретный синтаксис",
                        "Текст, диаграмма, таблица, форма",
                    ),
                    Node(
                        "abstract",
                        "АС: абстрактный синтаксис",
                        "Концепты, атрибуты, отношения",
                    ),
                ),
            ),
            Layer(
                "meaning",
                "Семантика и контроль",
                (
                    Node(
                        "constraints",
                        "Огр: ограничения",
                        "Структура, правила, валидатор",
                    ),
                    Node("semantics", "Сем: семантика", "Интерпретатор или генератор"),
                    Node("result", "Результат", "Исполнение, код, документы, тесты"),
                ),
            ),
        ),
        (
            Edge("expert", "concrete"),
            Edge("concrete", "abstract", "разбор или проекция"),
            Edge("constraints", "abstract", "проверка"),
            Edge("abstract", "semantics"),
            Edge("semantics", "result"),
            Edge("programmer", "abstract"),
            Edge("programmer", "semantics"),
        ),
    ),
    Diagram(
        "exp-design",
        "План вычислительного эксперимента",
        (
            Layer(
                "inputs",
                "Постановка и данные",
                (
                    Node(
                        "task",
                        "Задачи эксперта",
                        "Число формулировок определяется журналами серий",
                    ),
                    Node("sample", "Образец данных", "12 регионов; 2019–2023"),
                ),
            ),
            Layer(
                "conditions",
                "Формы передачи знания",
                (
                    Node(
                        "series1",
                        "Серия 1",
                        "Python / спецификация / ADSL",
                    ),
                    Node(
                        "series2",
                        "Серия 2",
                        "Без знания / глоссарий / ADSL-K",
                    ),
                    Node(
                        "knowledge",
                        "Реестр знания",
                        "Единый реестр предметного знания",
                    ),
                ),
            ),
            Layer(
                "execution",
                "Прогоны двух серий",
                (
                    Node(
                        "agent",
                        "Агент Claude Code",
                        "Haiku 4.5; Sonnet 5.5",
                    ),
                    Node(
                        "evaluation",
                        "Автоматическая оценка",
                        "Скрытые данные; границы; эталон",
                    ),
                ),
            ),
        ),
        (
            Edge("task", "series1"),
            Edge("task", "series2"),
            Edge("knowledge", "series2"),
            Edge("series1", "agent"),
            Edge("series2", "agent"),
            Edge("sample", "agent"),
            Edge("agent", "evaluation", "сохранённый артефакт"),
        ),
        binding="experiment_design",
    ),
    Chart("exp-heatmap", "Результаты по задачам", (), binding="experiment_heatmap"),
    Chart(
        "exp-results",
        "Корректность и объём артефактов",
        (),
        binding="experiment_results",
    ),
    Diagram(
        "future-directions",
        "Направления развития",
        (
            Layer(
                "obtained",
                "Основание дальнейшей работы",
                (
                    Node(
                        "results",
                        "Полученные результаты",
                        "Модель, методы, платформа, эксперимент",
                    ),
                ),
            ),
            Layer(
                "directions",
                "Направления",
                (
                    Node(
                        "empirics",
                        "Эмпирика",
                        "Люди, области, модели, внедрения",
                    ),
                    Node(
                        "language",
                        "Язык и инструменты",
                        "Текстовый ADSL-K; редактор правил",
                    ),
                    Node(
                        "ai",
                        "ИИ-методы",
                        "Уточнения, грамматики, верифицированная генерация",
                    ),
                    Node(
                        "education",
                        "Процессы и обучение",
                        "Процессы, формализация, метрики ценности",
                    ),
                ),
            ),
        ),
        (
            Edge("results", "empirics"),
            Edge("results", "language"),
            Edge("results", "ai"),
            Edge("results", "education"),
        ),
    ),
    Diagram(
        "guarded-transition",
        "Предложение изменения и независимое принятие",
        (
            Layer(
                "candidate",
                "Подготовка",
                (
                    Node("state", "Принятое состояние M_t", "Выполнены Φ_hard"),
                    Node(
                        "generator",
                        "Генератор",
                        "Предложение изменения",
                    ),
                ),
            ),
            Layer(
                "verification",
                "Независимый контур",
                (
                    Node(
                        "inspect",
                        "Inspect",
                        "K; Amb_B(σ,H); пробелы, конфликты",
                    ),
                    Node(
                        "check",
                        "Разрешимая проверка",
                        "Синтаксис, типы, инварианты",
                        "accent",
                    ),
                    Node(
                        "impact",
                        "Область влияния",
                        "Pη: контракты; Sη: эксперт",
                    ),
                ),
            ),
            Layer(
                "outcomes",
                "Решение",
                (
                    Node(
                        "accept",
                        "Принять",
                        "Проверенное состояние; инварианты сохранены",
                    ),
                    Node(
                        "reject",
                        "Отклонить",
                        "Журнал нарушений возвращается генератору",
                    ),
                    Node(
                        "ask",
                        "Передать эксперту",
                        "Содержательный вопрос со свидетельством",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("state", "generator"),
            Edge("generator", "inspect"),
            Edge("inspect", "check", "определено основание"),
            Edge("inspect", "ask", "неоднозначность или пробел"),
            Edge("check", "impact"),
            Edge("impact", "accept", "обязательные проверки выполнены"),
            Edge("check", "reject", "нарушение"),
            Edge("reject", "generator"),
            Edge("accept", "state", "следующая версия"),
        ),
        "Проверки и оракул защищены; время и попытки ограничены. Исчерпание ресурсов означает Unknown.",
    ),
    Diagram(
        "llm-approaches",
        "Языковые модели в программировании",
        (
            Layer(
                "modes",
                "Режимы: рост автономии",
                (
                    Node(
                        "completion", "Автодополнение", "Продолжение кода в редакторе"
                    ),
                    Node("dialogue", "Диалог", "Вопросы, ответы, уточнения"),
                    Node("spec", "Генерация по спецификации", "Код по описанию задачи"),
                    Node(
                        "agent",
                        "Агентный режим",
                        "План; действие; проверка",
                        "accent",
                    ),
                ),
            ),
            Layer(
                "techniques",
                "Приёмы в любом режиме",
                (
                    Node(
                        "context",
                        "Обогащение контекстом",
                        "Документы, онтология и RAG",
                        "accent",
                    ),
                    Node(
                        "adaptation",
                        "Адаптация модели",
                        "Дообучение на предметных корпусах",
                    ),
                    Node(
                        "structure",
                        "Структурированная генерация",
                        "Грамматика: ограниченное декодирование либо валидатор с обратной связью",
                        "accent",
                    ),
                    Node(
                        "feedback",
                        "Синтез с обратной связью",
                        "Исполнение и тесты",
                        "accent",
                    ),
                    Node(
                        "reviewer",
                        "Модель как рецензент",
                        "Проверка чужого кода",
                        "accent",
                    ),
                    Node(
                        "migration",
                        "Массовые преобразования",
                        "Миграции и сопровождение",
                    ),
                ),
            ),
        ),
        (
            Edge("completion", "dialogue"),
            Edge("dialogue", "spec"),
            Edge("spec", "agent"),
        ),
        "Онтология задаёт контекст; грамматика контролирует форму; проверки дают обратную связь.",
    ),
    Diagram(
        "model-m",
        "M = ⟨L_D, L_P, L_S, Φ, Ψ⟩",
        (
            Layer("levels", "Уровни и артефакты", MODEL_LEFT),
            Layer("context", "Трассировка, неоднозначность и влияние", MODEL_RIGHT),
        ),
        MODEL_TRACES,
    ),
    Diagram(
        "platform-architecture",
        "Ядро платформы и границы расширения",
        (
            Layer(
                "source",
                "Принятые определения",
                (
                    Node(
                        "specification",
                        "Декларативная спецификация",
                        "Предметные определения и требования",
                    ),
                ),
            ),
            Layer(
                "projection",
                "Производные",
                (
                    Node(
                        "generation",
                        "Генерация",
                        "Код, схемы, документы Typst",
                    ),
                    Node(
                        "checks",
                        "Проверки",
                        "Дрейф, нормоконтроль, сценарии, сборка",
                    ),
                ),
            ),
            Layer(
                "acceptance",
                "Версии и согласование",
                (
                    Node(
                        "versions",
                        "Git и участники",
                        "История изменений и согласование",
                    ),
                ),
            ),
            Layer(
                "ports",
                "Интерфейсы",
                (
                    Node(
                        "mcp",
                        "Доступ агентов через MCP",
                        "Индекс обслуживается отдельно",
                    ),
                    Node(
                        "future",
                        "Порты будущих адаптеров",
                        "Модели, события, правила, развёртывание",
                    ),
                ),
            ),
        ),
        (
            Edge("specification", "generation"),
            Edge("generation", "checks"),
            Edge("checks", "versions"),
            Edge("mcp", "specification"),
        ),
        "Реализовано ядро учебного пилота; адаптеры и масштабирование — дальнейшая работа.",
    ),
    Diagram(
        "research-structure", "Структура исследования", (), binding="research_structure"
    ),
    Chart(
        "results-evidence",
        "Результаты и типы обоснования",
        (
            Panel(
                "Выполненное и дальнейшая работа",
                "evidence",
                (
                    ChartRow(
                        "Модель M: K, 5 утверждений, 3 леммы",
                        (2, 2, 0, 2, -1),
                    ),
                    ChartRow("Совместное проектирование ПОЯ", (2, 0, 0, 2, -1)),
                    ChartRow(
                        "Синтез, эскалация, защита контура",
                        (2, 2, 2, 2, -1),
                    ),
                    ChartRow("Архитектура и реализованное ядро", (2, 0, 0, 1, -1)),
                    ChartRow("Документ как программа", (1, 0, 0, 2, -1)),
                    ChartRow("ПОЯ и текст: передача знания", (2, 0, 2, 0, -1)),
                    ChartRow("Анализ подходов и навыков", (2, 0, 0, 0, 0)),
                ),
                (
                    "Анализ литературы",
                    "Формальное доказательство",
                    "Вычислительный эксперимент",
                    "Пилотный проект",
                    "Люди и внедрения",
                ),
            ),
        ),
        "● выполнено; ◐ частично; — неприменимо; ○ запланировано. Текстовый ADSL-K: только перекодирование, без новых прогонов.",
    ),
    Diagram(
        "sdd-levels",
        "Формальность спецификации и способ контроля",
        (
            Layer(
                "informal",
                "Диалог и контекст",
                (
                    Node(
                        "vibe",
                        "Вайб-кодинг",
                        "Диалог; неформальная спецификация",
                    ),
                    Node(
                        "context",
                        "Инженерия контекста",
                        "Инструкции и навыки",
                    ),
                ),
            ),
            Layer(
                "sdd",
                "Уровни SDD по Б. Бёккелер, 2025",
                (
                    Node(
                        "first",
                        "Сначала спецификация",
                        "Spec-first: Kiro, Spec Kit",
                    ),
                    Node(
                        "anchored",
                        "Опора на спецификацию",
                        "Spec-anchored: OpenSpec, AI-DLC",
                    ),
                    Node(
                        "source",
                        "Спецификация как исходный код",
                        "Spec-as-source: Tessl; выводной контроль",
                    ),
                ),
            ),
            Layer(
                "dsl",
                "Разрешимое исполнение",
                (
                    Node(
                        "dsl",
                        "ПОЯ",
                        "Грамматика, типы, вычислительный контроль",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("vibe", "context"),
            Edge("context", "first"),
            Edge("first", "anchored"),
            Edge("anchored", "source"),
            Edge("source", "dsl"),
        ),
        "Направление связей отражает рост формальности и проверяемости спецификации.",
    ),
    Chart(
        "spec-effect",
        "Полнота спецификации и результат агента",
        (
            Panel(
                "SWE-Bench Pro: абляция требований и интерфейса",
                "bar",
                (
                    ChartRow("GPT-5 high: постановка, требования и интерфейс", (25.9,)),
                    ChartRow("GPT-5 high: только постановка", (8.4,)),
                    ChartRow(
                        "Claude Opus 4.1: постановка, требования и интерфейс", (22.7,)
                    ),
                    ChartRow("Claude Opus 4.1: только постановка", (8.2,)),
                ),
                unit="%",
            ),
            Panel(
                "HiL-Bench: диапазоны по фронтирным моделям",
                "range",
                (
                    ChartRow("Вся информация дана", (75, 89)),
                    ChartRow("Нужно решить, когда спросить", (4, 24)),
                ),
                unit="%",
            ),
        ),
        "SWE-Bench Pro: Deng и соавторы, 2025, таблица 3. HiL-Bench: Trinh и соавторы, 2026.",
    ),
    Diagram(
        "swe-pro-contour",
        "Контур оценки SWE-Bench Pro",
        (
            Layer(
                "preparation",
                "Подготовка",
                (
                    Node(
                        "source",
                        "Исходный материал",
                        "Коммиты и описание дефекта",
                    ),
                    Node("task", "Задача", "Постановка, требования и интерфейс"),
                    Node(
                        "agent",
                        "Агент",
                        "Модель и обвязка",
                    ),
                ),
            ),
            Layer(
                "evaluation",
                "Оценка",
                (
                    Node("patch", "Патч", "Изменение кода"),
                    Node(
                        "verifier",
                        "Верификатор",
                        "Тесты; чистая среда",
                    ),
                    Node("result", "Вердикт", "Решено или не решено"),
                ),
            ),
            Layer(
                "risks",
                "Точки искажения",
                (
                    Node(
                        "spec_defect",
                        "1. Дефект спецификации",
                        "Ложный отказ",
                        "accent",
                    ),
                    Node("tests", "2. Слабые тесты", "Ложный успех", "accent"),
                    Node("leak", "3. Утечка решения", "Через сеть", "accent"),
                    Node(
                        "environment",
                        "4–5. Проверяющая среда",
                        "Манипуляция средой; исполнение патча",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("source", "task", "подготовка экспертами"),
            Edge("task", "agent"),
            Edge("agent", "patch"),
            Edge("patch", "verifier"),
            Edge("verifier", "result"),
        ),
    ),
    Chart(
        "swe-pro-v2",
        "SWE-Bench Pro V2: полный набор и HARD",
        (
            Panel(
                "Исторический снимок от 03.10.2026",
                "range",
                (
                    ChartRow("Opus 5: Claude Code", (98, 99.4)),
                    ChartRow("Fable 5.1: Claude Code", (92.2, 99.1)),
                    ChartRow("GPT-6 Astra: Codex", (90.2, 96.9)),
                    ChartRow("Kimi-K3: mini-swe-agent", (88.2, 97.7)),
                    ChartRow("Sonnet 5: Claude Code", (88.2, 93.15)),
                    ChartRow("GPT-5.6 Terra: Codex", (86.3, 92.37)),
                    ChartRow("GLM-5.3: mini-swe-agent", (84.3, 95.6)),
                    ChartRow("GPT-5.6 Sol: Codex", (82.4, 95.5)),
                    ChartRow("Gemini 3.8 Flash: mini-swe-agent", (58.8, 94.86)),
                    ChartRow("Inkling: mini-swe-agent", (56.9, 89.88)),
                ),
                ("HARD", "Полный набор: 642 задачи"),
                "%",
            ),
        ),
        "Источник: Scale AI, 22.09.2026; снимок от 03.10.2026.",
    ),
    Diagram(
        "transformations",
        "Система преобразований и условия принятия",
        (
            Layer(
                "levels",
                "Уровни",
                (
                    Node("d", "L_D", "Онтология G_D"),
                    Node("p", "L_P = P ∪ K", "Сценарии и навыки"),
                    Node("s", "L_S", "Метамодель ПОЯ"),
                    Node("c", "Код", "Код и конфигурации"),
                ),
            ),
            Layer(
                "contracts",
                "Пред- и постусловия",
                (
                    Node(
                        "dp",
                        "T_(D→P)",
                        "pre: концепты классифицированы; post: сущности и политики покрыты сценариями",
                    ),
                    Node(
                        "ps",
                        "T_(P→S)",
                        "pre: входы и выходы формализованы; post: корректная метамодель",
                    ),
                    Node(
                        "sc",
                        "T_(S→C)",
                        "pre: метамодель проверена; post: сборка и тесты",
                    ),
                ),
            ),
            Layer(
                "checks",
                "Независимое принятие",
                (
                    Node(
                        "ambiguity",
                        "Amb_B(σ,H)",
                        "Неоднозначность — вопрос; пустота — конфликт",
                    ),
                    Node(
                        "impact",
                        "Pη и Sη",
                        "Регенерация и семантическая валидация",
                    ),
                    Node(
                        "log",
                        "Журнал нарушений",
                        "Элемент, формула, статус, комментарий",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("d", "p", "T_(D→P)"),
            Edge("p", "s", "T_(P→S)"),
            Edge("s", "c", "T_(S→C)"),
            Edge("dp", "log"),
            Edge("ps", "log"),
            Edge("sc", "log"),
            Edge("ambiguity", "impact"),
        ),
        "Кандидат принимается после независимых проверок.",
    ),
    Diagram(
        "verification-levels",
        "Уровни верификации и сквозная трассировка",
        (
            Layer(
                "model",
                "Модель и контракты",
                (
                    Node(
                        "static",
                        "1. Статический анализ",
                        "Типы, ограничения, контракты навыков",
                    ),
                    Node(
                        "semantic",
                        "2. Семантическая валидация",
                        "Ожидания эксперта; Amb_B(σ,H)",
                    ),
                ),
            ),
            Layer(
                "versions",
                "Изменение и исполнение",
                (
                    Node(
                        "versions",
                        "3. Сравнение версий",
                        "Pη: контракты; Sη: эксперт",
                    ),
                    Node(
                        "integration",
                        "4. Интеграционные тесты",
                        "Исполнение в окружении",
                    ),
                ),
            ),
            Layer(
                "trace",
                "Основание принятия",
                (
                    Node(
                        "trace",
                        "Требование → конструкция → код → тест",
                        "Двунаправленная трассировка; протоколы проверок",
                        "accent",
                    ),
                ),
            ),
        ),
        (
            Edge("static", "semantic"),
            Edge("semantic", "versions"),
            Edge("versions", "integration"),
            Edge("integration", "trace"),
        ),
        "Проверки автоматизируются; достаточность предметных ожиданий оценивает эксперт. Полнота знания не устанавливается.",
    ),
)

ILLUSTRATIONS = tuple(
    replace(
        item,
        sources=("typst/parts/section4/01-architecture.typ",)
        if item.name == "platform-architecture"
        else (f"typst/figures/{item.name}.typ",),
    )
    for item in _DATA
)

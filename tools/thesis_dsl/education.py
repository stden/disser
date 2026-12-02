"""Проверенные основания и авторская матрица подготовки к ИИ-разработке.

Числа относятся только к протоколам указанных источников. Матрица является
методическим предложением, эффективность которого ещё предстоит проверить.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceRecord:
    key: str
    authors: tuple[str, ...]
    title: str
    year: int
    publication: str
    doi: str | None
    url: str
    version: str
    evidence: str
    limitations: str


@dataclass(frozen=True)
class NumericFinding:
    key: str
    source_key: str
    value: int | float
    unit: str
    scope: str


@dataclass(frozen=True)
class CompetencyRow:
    traditional_focus: str
    ai_risk: str
    new_competency: str
    model_support: str
    source_keys: tuple[str, ...]


SOURCES = (
    SourceRecord(
        key="shen_tamkin_2026",
        authors=("Judy Hanwen Shen", "Alex Tamkin"),
        title="How AI Impacts Skill Formation",
        year=2026,
        publication="arXiv:2601.20245; Anthropic, 29.01.2026",
        doi="10.48550/arXiv.2601.20245",
        url="https://arxiv.org/pdf/2601.20245v2",
        version="v2, 01.02.2026; официальное изложение Anthropic от 29.01.2026",
        evidence=(
            "Рандомизированное изучение новой библиотеки Trio с чат-ассистентом "
            "GPT-4o; сразу после задания — проверка понимания без ИИ. "
            "У участников был опыт Python, но отсутствовал опыт Trio."
        ),
        limitations=(
            "Немедленное усвоение, без отсроченного измерения; не автономный агент. "
            "Округлённые средние quiz взяты из официального изложения: "
            "https://www.anthropic.com/research/AI-assistance-coding-skills. "
            "Указанные в PDF баллы и процентная разность арифметически расходятся; "
            "исходные баллы не используются для пересчёта."
        ),
    ),
    SourceRecord(
        key="prather_2024",
        authors=(
            "James Prather", "Brent N. Reeves", "Juho Leinonen", "Stephen MacNeil",
            "Arisoa S. Randrianasolo", "Brett A. Becker", "Bailey Kimmel",
            "Jared Wright", "Ben Briggs",
        ),
        title=(
            "The Widening Gap: The Benefits and Harms of Generative AI "
            "for Novice Programmers"
        ),
        year=2024,
        publication="ICER 2024, Vol. 1, pp. 469–486; 13–15.08.2024",
        doi="10.1145/3632620.3671116",
        url=(
            "https://acris.aalto.fi/ws/portalfiles/portal/160336106/"
            "SCI_Prather_etal_ICER_2024.pdf"
        ),
        version="Опубликованная авторская версия ICER 2024; arXiv:2405.17739",
        evidence=(
            "Лабораторное наблюдение за студентами одного вводного курса C++: "
            "протокол рассуждения вслух, интервью и отслеживание взгляда; "
            "разрешены GitHub Copilot и ChatGPT."
        ),
        limitations=(
            "Качественное исследование одного курса, без рандомизированной группы "
            "без ИИ; завершение задачи не является оценкой долговременного обучения."
        ),
    ),
    SourceRecord(
        key="chen_specfirst_2026",
        authors=(
            "Yihao Chen", "Shi Chang", "Khaled Chawa", "Feng Lin", "Boyuan Chen",
            "Shaowei Wang", "Ahmed E. Hassan",
        ),
        title=(
            "SpecFirst: Behavioral Specification Elicitation as a First-Class Step "
            "in Agent-Based Program Synthesis from Scratch"
        ),
        year=2026,
        publication="arXiv:2607.27167, 29.07.2026",
        doi="10.48550/arXiv.2607.27167",
        url="https://arxiv.org/html/2607.27167v1",
        version="v1, 29.07.2026; Table II",
        evidence=(
            "Сравнение двухэтапного выявления спецификации и прямого синтеза "
            "на ProgramBench: документация и исполняемый бинарный эталон; "
            "четыре модели, средняя доля пройденных тестов."
        ),
        limitations=(
            "Относительный прирост доли тестов, не процентные пункты и не прирост "
            "знаний студентов; эталон доступен агенту как чёрный ящик."
        ),
    ),
    SourceRecord(
        key="yeh_interactivity_2025",
        authors=(
            "Thomas Y. Yeh", "Karena Tran", "Ge Gao", "Tyler Yu", "Wai On Fong",
            "Tzu-Yi Chen",
        ),
        title="Bridging Novice Programmers and LLMs with Interactivity",
        year=2025,
        publication="SIGCSE TS 2025, Vol. 1, pp. 1295–1301; 28.02.2025",
        doi="10.1145/3641554.3701867",
        url=(
            "https://sigcse2025.sigcse.org/details/sigcse-ts-2025-Papers/38/"
            "Bridging-Novice-Programmers-and-LLMs-with-Interactivity"
        ),
        version="Карточка ACM SIGCSE TS 2025 и авторская страница Thomas Yeh",
        evidence=(
            "Сравнение интерактивной LLM с базовой LLM у начинающих: "
            "точность генерации и качество последующих промптов; "
            "DOI подтверждён https://sites.google.com/uci.edu/tomyeh/research."
        ),
        limitations=(
            "Для настоящего обзора проверены первичные метаданные и аннотация; "
            "численность выборки, числовой эффект и долговременное усвоение "
            "не утверждаются."
        ),
    ),
    SourceRecord(
        key="tufano_contracts_2026",
        authors=(
            "Michele Tufano", "James McClure", "José Cambronero", "Runxiang Cheng",
            "Sherry Y. Shi", "Renyao Wei", "Dorothy Chen", "Franjo Ivančić",
            "Livio Dalloro", "Pat Rondon",
        ),
        title=(
            "Grounding AI Agents in Contracts: An Empirical Evaluation "
            "of Spec-Driven Test Generation"
        ),
        year=2026,
        publication="SpecOps 2026; arXiv:2608.17177",
        doi="10.1145/3842652.3843195",
        url="https://arxiv.org/html/2608.17177v2",
        version="v2, 21.08.2026; Tables 2–3",
        evidence=(
            "Сравнение генерации тестов с предварительными полуформальными "
            "контрактами и без них на исторических дефектах Google; "
            "один агент на Gemini 3 Flash, оценка detect@k."
        ),
        limitations=(
            "Внутренние дефекты одной компании; статистическая значимость "
            "разности обнаружения установлена при нескольких попытках, "
            "для одной попытки её нет; педагогический эффект не измерялся."
        ),
    ),
    SourceRecord(
        key="hil_bench_2026",
        authors=(
            "Tu Trinh", "Mohamed Elfeki", "Guangze Luo", "Kelvin Luu", "Nathan Hunt",
            "Ernesto Hernández", "Nandan Marwaha", "Yannis Yiming He", "Charles Wang",
            "Fernando Carabedo", "Alessa Castillo", "Bing Liu",
        ),
        title="HiL-Bench (Human-in-Loop Benchmark): Do Agents Know When to Ask for Help?",
        year=2026,
        publication="arXiv:2604.09408, первая версия 10.04.2026",
        doi="10.48550/arXiv.2604.09408",
        url="https://arxiv.org/html/2604.09408v4",
        version="v4, 04.05.2026; для чисел только Table 1",
        evidence=(
            "Агентные задачи SWE-Bench Pro и BIRD с введёнными пропусками, "
            "неоднозначностями и противоречиями; сравнение полной информации "
            "с доступом к ask_human; ответы выдаёт фиксированный LLM-симулятор."
        ),
        limitations=(
            "Искусственно введённые препятствия, отобранные решаемые задачи; "
            "не исследование студентов или живого эксперта. "
            "Подписи, сводный текст и таблицы версий расходятся; "
            "цифры закреплены за конкретными строками Table 1 v4. "
            "Текущий leaderboard для этих чисел не используется."
        ),
    ),
    SourceRecord(
        key="adlay_pozdniakov_2020",
        authors=("С. Ф. Адлай", "С. Н. Поздняков"),
        title=(
            "Цифровые представления математических объектов в контексте "
            "различных форм представления математического знания"
        ),
        year=2020,
        publication="Компьютерные инструменты в образовании. № 1. С. 58–86",
        doi="10.32603/2071-2340-2020-1-58-86",
        url="http://cte.eltech.ru/ojs/index.php/kio/article/download/1642/1630",
        version="Первичный PDF издателя, проверен 14.11.2026",
        evidence=(
            "Теоретический анализ цифровых репрезентаций, внутренних представлений "
            "и превращения артефакта в инструмент деятельности; особенно с. 59."
        ),
        limitations=(
            "Математическое образование; перенос к взаимодействию эксперта, "
            "программиста и ИИ является авторской интерпретацией."
        ),
    ),
    SourceRecord(
        key="perchenok_pozdniakov_posov_2012",
        authors=(
            "Олег Владимирович Перчёнок", "Сергей Николаевич Поздняков",
            "Илья Александрович Посов",
        ),
        title=(
            "Автоматизация проверки решения геометрических задач по описанию "
            "их условий на предметно-ориентированном языке"
        ),
        year=2012,
        publication="Компьютерные инструменты в образовании. № 1. С. 31–38",
        doi=None,
        url="http://cte.eltech.ru/ojs/index.php/kio/article/download/1293/1291",
        version="Первичный PDF издателя, проверен 14.11.2026",
        evidence=(
            "Условие геометрической задачи задаётся предметными предикатами, "
            "которые используются для проверки построения ученика."
        ),
        limitations=(
            "Конструктивная геометрия; не исследование ИИ и не количественная "
            "оценка предлагаемого образовательного практикума."
        ),
    ),
    SourceRecord(
        key="veracode_security_2025",
        authors=("Veracode",),
        title="2025 GenAI Code Security Report: Assessing the Security of Using LLMs for Coding",
        year=2025,
        publication="Технический отчёт Veracode",
        doi=None,
        url="https://www.veracode.com/wp-content/uploads/2025_GenAI_Code_Security_Report_Final.pdf",
        version="Отчёт 2025 года, с. 3–10; проверен 14.11.2026",
        evidence=(
            "Специально составленные задания на дополнение функции: четыре языка, "
            "четыре класса CWE, без специальных указаний о безопасности; "
            "результат оценивает статический анализатор поставщика."
        ),
        limitations=(
            "Узкая проверка заранее известных уязвимостей; показатель не является "
            "долей уязвимого промышленного кода, приложений или студентов."
        ),
    ),
    SourceRecord(
        key="gitclear_maintainability_2026",
        authors=("GitClear",),
        title="The Maintainability Gap: AI Code Quality in 2026",
        year=2026,
        publication="Наблюдательный отчёт поставщика GitClear",
        doi=None,
        url="https://www.gitclear.com/the_ai_code_quality_maintainability_gap",
        version="Публичная страница, раздел Block duplication climbing; проверена 14.11.2026",
        evidence=(
            "Частота дублированных блоков на миллион изменённых строк: сравнение "
            "базового года с накопленной частью текущего; блок — не менее пяти "
            "последовательных повторённых содержательных строк."
        ),
        limitations=(
            "Изменение агрегированной частоты, не доля всего кода; публичная страница "
            "не устанавливает причинный эффект ИИ и не раскрывает полный протокол "
            "популяции. Точная дата публикации не установлена."
        ),
    ),
    SourceRecord(
        key="hitzig_expertise_2026",
        authors=(
            "Zoe Hitzig", "Maxim Massenkoff", "Eva Lyubich", "Shaoyi Zhang",
            "Ryan Heller", "Peter McCrory",
        ),
        title="Agentic coding and persistent returns to expertise",
        year=2026,
        publication="Anthropic, 16.06.2026",
        doi=None,
        url="https://www.anthropic.com/research/claude-code-expertise",
        version="16.06.2026, раздел Who decides what",
        evidence=(
            "Наблюдение интерактивных сессий Claude Code за октябрь 2025 — "
            "апрель 2026; распределение решений приписывается участникам "
            "модельным классификатором по транскриптам."
        ),
        limitations=(
            "Классифицированные решения в сессиях одного продукта, "
            "не рабочее время, норматив оптимального распределения "
            "или причинная оценка результатов обучения; headless-сессии исключены."
        ),
    ),
)


NUMERIC_FINDINGS = (
    NumericFinding("shen_sample_size", "shen_tamkin_2026", 52, "человек", "Основная рандомизированная выборка"),
    NumericFinding("shen_quiz_ai", "shen_tamkin_2026", 50, "%", "Округлённое среднее немедленной проверки с ИИ; официальный текст Anthropic"),
    NumericFinding("shen_quiz_control", "shen_tamkin_2026", 67, "%", "Округлённое среднее немедленной проверки без ИИ; официальный текст Anthropic"),
    NumericFinding("shen_quiz_gap", "shen_tamkin_2026", 17, "п. п.", "Разность официально сообщённых округлённых средних, не пересчёт сырых баллов PDF"),
    NumericFinding("shen_quiz_p", "shen_tamkin_2026", 0.01, "p", "Основное межгрупповое сравнение quiz; PDF v2 §5.2.2"),
    NumericFinding("shen_quiz_d", "shen_tamkin_2026", 0.738, "Cohen d", "Основное межгрупповое сравнение quiz; PDF v2 §5.2.2"),
    NumericFinding("prather_sample_size", "prather_2024", 21, "человек", "Лабораторное наблюдение в одном вводном курсе C++"),
    NumericFinding("prather_completed", "prather_2024", 20, "человек", "Завершили заданную программу в наблюдаемой сессии"),
    NumericFinding("specfirst_tasks", "chen_specfirst_2026", 200, "задач", "Полный ProgramBench; четыре модели"),
    NumericFinding("specfirst_gain_min", "chen_specfirst_2026", 6.9, "% относительно базы", "Минимальный относительный прирост средней доли тестов; Table II"),
    NumericFinding("specfirst_gain_max", "chen_specfirst_2026", 21.3, "% относительно базы", "Максимальный относительный прирост средней доли тестов; Table II"),
    NumericFinding("tufano_bugs", "tufano_contracts_2026", 90, "дефектов", "Исторические исправления Google; внутренний набор"),
    NumericFinding("tufano_detect_baseline", "tufano_contracts_2026", 53.4, "%", "detect@5 прямой генерации; Table 2 v2"),
    NumericFinding("tufano_detect_spec", "tufano_contracts_2026", 63.2, "%", "detect@5 генерации через контракт; Table 2 v2"),
    NumericFinding("tufano_detect_gap", "tufano_contracts_2026", 9.8, "п. п.", "Разность detect@5; Table 2 v2; не результат одной попытки"),
    NumericFinding("tufano_detect_p", "tufano_contracts_2026", 0.0352, "p", "McNemar, detect@5; Table 2 v2"),
    NumericFinding("hil_tasks", "hil_bench_2026", 300, "задач", "Поровну SWE и SQL; §3.6 v4"),
    NumericFinding("hil_swe_codex_full", "hil_bench_2026", 67.3, "% pass@3", "GPT-5.3-Codex, SWE, полная информация; Table 1 v4"),
    NumericFinding("hil_swe_codex_ask", "hil_bench_2026", 2.0, "% pass@3", "GPT-5.3-Codex, SWE, с ask_human; Table 1 v4"),
    NumericFinding("hil_swe_opus_full", "hil_bench_2026", 69.1, "% pass@3", "Claude Opus 4.6, SWE, полная информация; Table 1 v4"),
    NumericFinding("hil_swe_opus_ask", "hil_bench_2026", 9.4, "% pass@3", "Claude Opus 4.6, SWE, с ask_human; Table 1 v4"),
    NumericFinding("veracode_vulnerable", "veracode_security_2025", 45, "%", "Доля результатов security-заданий с выявленной уязвимостью; отчёт 2025, с. 10"),
    NumericFinding("veracode_tasks", "veracode_security_2025", 80, "заданий", "Четыре языка × четыре CWE × пять вариантов; отчёт 2025, с. 4–5"),
    NumericFinding("gitclear_duplication_2023", "gitclear_maintainability_2026", 40.3, "блоков на миллион изменённых строк", "Базовый год сравнения, 2023"),
    NumericFinding("gitclear_duplication_2026", "gitclear_maintainability_2026", 73.0, "блоков на миллион изменённых строк", "Накопленная часть 2026 года на момент отчёта"),
    NumericFinding("gitclear_duplication_growth", "gitclear_maintainability_2026", 81, "% относительно базы", "Сообщённый рост агрегированной частоты; не причинная оценка ИИ"),
    NumericFinding("hitzig_human_planning", "hitzig_expertise_2026", 70, "%", "Приблизительная средняя доля решений о планировании, приписанных человеку классификатором"),
    NumericFinding("hitzig_sessions", "hitzig_expertise_2026", 400000, "сессий, приблизительно", "Интерактивные сессии Claude Code, октябрь 2025 — апрель 2026"),
)


COMPETENCY_ROWS = (
    CompetencyRow(
        traditional_focus="Запись алгоритма и владение синтаксисом",
        ai_risk="Готовая программа маскирует пробелы понимания",
        new_competency="Формализовать понятия, предусловия, постусловия и инварианты",
        model_support="Модель M: предметная семантика; глава 2 — границы формализации; глава 3 — ПОЯ и проверки",
        source_keys=("shen_tamkin_2026", "chen_specfirst_2026", "tufano_contracts_2026"),
    ),
    CompetencyRow(
        traditional_focus="Решение задачи с полностью заданным условием",
        ai_risk="Агент подменяет недостающее требование догадкой",
        new_competency="Выявлять граничную неоднозначность и задавать адресный вопрос эксперту",
        model_support="Модель M: Amb_B и распределение ролей; глава 3 — эскалация к эксперту",
        source_keys=("hil_bench_2026",),
    ),
    CompetencyRow(
        traditional_focus="Прохождение заданных тестов",
        ai_risk="Код и проверки воспроизводят одну ошибочную интерпретацию",
        new_competency="Строить независимый оракул, проверять тесты мутациями и искать уязвимости",
        model_support="Модель M: проверяемые ограничения; глава 3 — раздельные эталоны и защищённый контур",
        source_keys=("tufano_contracts_2026", "perchenok_pozdniakov_posov_2012", "veracode_security_2025"),
    ),
    CompetencyRow(
        traditional_focus="Отладка собственной реализации",
        ai_risk="Повторные запросы заменяют диагностику причины ошибки",
        new_competency="Читать чужой код, объяснять дефект и проверять минимальную гипотезу",
        model_support="Глава 3: диагностика нарушенных контрактов и трассируемость требований",
        source_keys=("prather_2024", "shen_tamkin_2026"),
    ),
    CompetencyRow(
        traditional_focus="Изолированное написание модуля",
        ai_risk="Локально верный результат нарушает связи и границы ответственности",
        new_competency="Декомпозировать систему, задавать контракты слоёв и управлять контекстом агента",
        model_support="Модель M: программист проектирует преобразования; глава 3 — архитектура и ограничения доступа",
        source_keys=("chen_specfirst_2026", "tufano_contracts_2026", "hitzig_expertise_2026"),
    ),
)

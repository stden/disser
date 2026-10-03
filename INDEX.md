# Индекс файлов репозитория диссертации

**Последнее обновление:** 2025-10-20
**Тема:** Модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области
**Автор:** Степулёнок Д.О.
**Год защиты:** 2026

> **Навигация**: Для понимания архитектуры см. [arch.md](arch.md) (автогенерируемый). Для детального описания см. [codev/specs/0001-dissertation-repository-documentation.md](codev/specs/0001-dissertation-repository-documentation.md)

---

## 📄 Основные документы

| Файл | Описание | Статус | Размер |
|------|----------|--------|--------|
| [dissertation.tex](dissertation.tex) | Основной файл диссертации (включает section1-4.tex) | **Канонический** | ~200 строк |
| [dissertation_.tex](dissertation_.tex) | Альтернативная версия диссертации | Альтернативный | ~200 строк |
| [autoref.tex](autoref.tex) | Автореферат диссертации (26 страниц, ГОСТ Р 7.0.11-2011) | **Канонический** | ~900 строк |
| [autorefq.tex](autorefq.tex) | Альтернативная версия автореферата | Альтернативный | — |
| [autoref_backup.tex](autoref_backup.tex) | Резервная копия автореферата | Архив | — |
| [metadata.tex](metadata.tex) | Централизованные метаданные (автор, название, год, специальность) | **Обязательный** | ~50 строк |
| [titlepage.tex](titlepage.tex) | Титульная страница диссертации | Компонент | ~100 строк |

**Как использовать:**
- Редактировать: **канонические** версии (`dissertation.tex`, `autoref.tex`)
- Компилировать: `pdflatex -output-directory=build dissertation.tex`
- Включить метаданные: `\input{metadata.tex}` перед `\begin{document}`

---

## 📚 Главы диссертации (корень)

### Основные версии (канонические)

| Файл | Глава | Название | Статус |
|------|-------|----------|--------|
| [section1.tex](section1.tex) | Глава 1 | Анализ моделей и методов компьютерной поддержки | **Канонический** |
| [section2.tex](section2.tex) | Глава 2 | Модель представления знаний и согласования артефактов | **Канонический** |
| [section3.tex](section3.tex) | Глава 3 | Методы проектирования предметно-ориентированных языков | **Канонический** |
| [section4.tex](section4.tex) | Глава 4 | Архитектура платформы поддержки и оценка эффективности | **Канонический** |

**Включение:** Эти файлы включаются в `dissertation.tex` через `\input{section1.tex}`, etc.

### Расширенные версии (тематические)

| Файл | Тема | Размер | Статус |
|------|------|--------|--------|
| [section1_dsl.tex](section1_dsl.tex) | Глава 1: Эволюция DSL и ИИ (40+ страниц) | ~1500 строк | **Расширенная версия** |
| [section2_dsl_model.tex](section2_dsl_model.tex) | Глава 2: Формальная модель DSL с ИИ | ~800 строк | **Расширенная версия** |
| [section3_migration.tex](section3_migration.tex) | Глава 3: Автоматизация миграции на DSL с ИИ (30 стр) | ~500 строк | **Расширенная версия** |
| [section4_educational_dsl.tex](section4_educational_dsl.tex) | Глава 4: Образовательные DSL (30 стр) | ~700 строк | **Расширенная версия** |

**Назначение:** Тематические расширения с подробными материалами по DSL, AI, миграции, образованию.

### Альтернативные версии

| Файл | Описание | Статус |
|------|----------|--------|
| [section1_.tex](section1_.tex) | Альтернативная версия Главы 1 | Альтернативный |
| [section_1.tex](section_1.tex) | Ещё одна версия Главы 1 | Альтернативный |
| [section_1_.tex](section_1_.tex) | Ещё одна версия Главы 1 | Альтернативный |
| [section__1.tex](section__1.tex) | Ещё одна версия Главы 1 | Альтернативный |
| [section2_.tex](section2_.tex) | Альтернативная версия Главы 2 | Альтернативный |
| [section3_.tex](section3_.tex) | Альтернативная версия Главы 3 | Альтернативный |
| [section4_.tex](section4_.tex) | Альтернативная версия Главы 4 | Альтернативный |

**Статус:** Неясно, какая версия актуальнее. См. [Phase 3 плана](codev/plans/0001-dissertation-repository-documentation.md#phase-3-определение-канонических-версий-и-очистка-дубликатов) для определения канонической версии.

### Для автореферата (сокращённые)

| Файл | Описание | Размер |
|------|----------|--------|
| [section1q.tex](section1q.tex) | Глава 1 для автореферата (сокращённая) | ~100 строк |
| [section2q.tex](section2q.tex) | Глава 2 для автореферата | ~100 строк |
| [section3q.tex](section3q.tex) | Глава 3 для автореферата | ~100 строк |
| [section4q.tex](section4q.tex) | Глава 4 для автореферата | ~100 строк |

**Включение:** Используются в `autorefq.tex` (альтернативный автореферат).

---

## 🧩 Модульные части (parts/)

Модульная структура для больших глав. Каждая глава собирается из отдельных файлов через `\input{}`.

### Глава 1: Анализ методов

| Файл | Подраздел | Описание |
|------|-----------|----------|
| [parts/section1/01-conditions.tex](parts/section1/01-conditions.tex) | 1.1 | Условия и предпосылки |
| [parts/section1/02-language-oriented.tex](parts/section1/02-language-oriented.tex) | 1.2 | Предметно-ориентированный подход + история DSL и ИИ |
| [parts/section1/03-method-support.tex](parts/section1/03-method-support.tex) | 1.3 | Методы поддержки |
| [parts/section1/04-decomposition.tex](parts/section1/04-decomposition.tex) | 1.4 | Декомпозиция задач |
| [parts/section1/05-conclusion.tex](parts/section1/05-conclusion.tex) | 1.5 | Выводы главы 1 |

### Глава 1q: Для автореферата

| Файл | Подраздел |
|------|-----------|
| [parts/section1q/01-overview.tex](parts/section1q/01-overview.tex) | Обзор |
| [parts/section1q/02-model.tex](parts/section1q/02-model.tex) | Модель |
| [parts/section1q/03-summary.tex](parts/section1q/03-summary.tex) | Резюме |

### Глава 2: Модель представления знаний

| Файл | Подраздел | Описание |
|------|-----------|----------|
| [parts/section2/01-requirements.tex](parts/section2/01-requirements.tex) | 2.1 | Требования к модели |
| [parts/section2/02-knowledge-model.tex](parts/section2/02-knowledge-model.tex) | 2.2 | Модель знаний |
| [parts/section2/03-lifecycle.tex](parts/section2/03-lifecycle.tex) | 2.3 | Жизненный цикл |
| [parts/section2/04-transformations.tex](parts/section2/04-transformations.tex) | 2.4 | Трансформации (эксперт→DSL, DSL→код) + AI-методы |
| [parts/section2/05-summary.tex](parts/section2/05-summary.tex) | 2.5 | Выводы главы 2 |

**Особенность:** [04-transformations.tex](parts/section2/04-transformations.tex) дополнен материалами по AI (NER, RE, LLM, instruction following).

### Глава 3: Методы проектирования DSL

| Файл | Подраздел | Описание |
|------|-----------|----------|
| [parts/section3/01-co-design.tex](parts/section3/01-co-design.tex) | 3.1 | Со-дизайн с экспертом |
| [parts/section3/02-llm-integration.tex](parts/section3/02-llm-integration.tex) | 3.2 | Интеграция с LLM |
| [parts/section3/03-validation-methods.tex](parts/section3/03-validation-methods.tex) | 3.3 | Методы валидации |
| [parts/section3/03-verification.tex](parts/section3/03-verification.tex) | 3.3 alt | Верификация (дубликат?) |
| [parts/section3/04-automation.tex](parts/section3/04-automation.tex) | 3.4 | Автоматизация |
| [parts/section3/04-evolution-management.tex](parts/section3/04-evolution-management.tex) | 3.4 alt | Управление эволюцией (дубликат?) |
| [parts/section3/05-summary.tex](parts/section3/05-summary.tex) | 3.5 | Выводы главы 3 |

**Проблема:** Есть дубликаты `03-validation-methods.tex` vs `03-verification.tex` и `04-automation.tex` vs `04-evolution-management.tex`. Требует уточнения.

### Глава 4: Архитектура платформы

| Файл | Подраздел | Описание |
|------|-----------|----------|
| [parts/section4/01-architecture.tex](parts/section4/01-architecture.tex) | 4.1 | Архитектура системы |
| [parts/section4/02-components.tex](parts/section4/02-components.tex) | 4.2 | Компоненты |
| [parts/section4/03-operational.tex](parts/section4/03-operational.tex) | 4.3 | Эксплуатация + инженерные принципы (DDD, DSL, DRY, KISS, SOLID) |
| [parts/section4/04-evaluation.tex](parts/section4/04-evaluation.tex) | 4.4 | Оценка эффективности |
| [parts/section4/05-adoption.tex](parts/section4/05-adoption.tex) | 4.5 | Внедрение |
| [parts/section4/06-summary.tex](parts/section4/06-summary.tex) | 4.6 | Выводы главы 4 |

**Особенность:** [03-operational.tex](parts/section4/03-operational.tex) дополнен описаниями инженерных принципов.

---

## 📊 Диаграммы и вспомогательные документы

| Файл | Описание | Назначение |
|------|----------|------------|
| [block_diagram.tex](block_diagram.tex) | Блок-схемы и диаграммы (отдельный документ) | Standalone PDF |
| [block_diagram2.tex](block_diagram2.tex) | Дополнительные блок-схемы | Standalone PDF |
| [table.tex](table.tex) | Таблицы (отдельный документ) | Standalone PDF |
| [segments_iis.tex](segments_iis.tex) | Описание сегментов ИИС (интегрированных информационных систем) | Standalone PDF |
| [str_1.tex](str_1.tex) | Диаграммы структур (документ 1) | Standalone PDF |
| [str_2.tex](str_2.tex) | Диаграммы структур (документ 2) | Standalone PDF |
| [str_last.tex](str_last.tex) | Финальные диаграммы структур | Standalone PDF |
| [sect_sample.tex](sect_sample.tex) | Образец раздела (шаблон) | Шаблон |

**Компиляция:** Каждый файл компилируется отдельно в PDF через `pdflatex`.

---

## 📖 Справочные материалы

| Файл | Описание | Размещение |
|------|----------|------------|
| [dsl_sources.tex](dsl_sources.tex) | Источники информации по DSL | Корень |
| [references/dsl_sources.tex](references/dsl_sources.tex) | То же (дубликат?) | references/ |

**Проблема:** Возможно дублирование. Требует проверки.

---

## 🖼️ Изображения (images/)

**Всего:** 32 изображения (PNG, JPG)

**Категории:**
- Диаграммы облачных технологий (AWS, Azure, VMware)
- Блок-схемы и архитектурные диаграммы
- Графики и таблицы результатов исследований
- Схемы сетевых топологий и сегментов ИИС

**Использование:** `\includegraphics{images/имя-файла.png}`

---

## 🛠️ Скрипты сборки (scripts/)

### Универсальные скрипты (Linux + Windows)

| Файл | Платформа | Описание |
|------|-----------|----------|
| [scripts/build_all.sh](scripts/build_all.sh) | Linux | Сборка всех документов в `build/` |
| [scripts/build_all.cmd](scripts/build_all.cmd) | Windows | Сборка всех документов в `build/` |

**Использование:**
```bash
./scripts/build_all.sh      # Linux
scripts\build_all.cmd        # Windows
```

### Индивидуальные скрипты сборки (Linux)

| Файл | Цель | Описание |
|------|------|----------|
| [scripts/autoref.sh](scripts/autoref.sh) | autoref.tex | Сборка автореферата + очистка временных файлов |
| [scripts/autorefq.sh](scripts/autorefq.sh) | autorefq.tex | Сборка альтернативного автореферата |
| [scripts/d.sh](scripts/d.sh) | dissertation_.tex | Сборка альтернативной диссертации |
| [scripts/block_diagram.sh](scripts/block_diagram.sh) | block_diagram.tex | Сборка блок-схем |
| [scripts/block_diagram2.sh](scripts/block_diagram2.sh) | block_diagram2.tex | Сборка дополнительных блок-схем |

### Индивидуальные скрипты (Windows)

| Файл | Описание |
|------|----------|
| [scripts/r.bat](scripts/r.bat) | Основной скрипт сборки |
| [scripts/a.cmd](scripts/a.cmd) | Сборка автореферата |
| [scripts/autoref.cmd](scripts/autoref.cmd) | Сборка автореферата (альтернативный) |
| [scripts/d.cmd](scripts/d.cmd) | Сборка диссертации |
| [scripts/update.cmd](scripts/update.cmd) | Скрипт обновления |

### Утилиты и анализ

| Файл | Описание |
|------|----------|
| [scripts/analyze_project.sh](scripts/analyze_project.sh) | Анализ структуры проекта |
| [scripts/create_missing_files.sh](scripts/create_missing_files.sh) | Создание недостающих файлов |

---

## 📁 Выходные файлы (build/)

**Директория:** `build/` (создаётся автоматически)

**Содержимое:** Скомпилированные PDF файлы

**Текущее состояние:**
- [build/autoref.pdf](build/autoref.pdf) — 26 страниц, 257 КБ (последняя сборка)

**Очистка:** Директория очищается перед релизной сборкой. Не попадает в Git (`.gitignore`).

---

## 📝 Документация и методология

### Основная документация

| Файл | Описание | Размер |
|------|----------|--------|
| [CLAUDE.md](CLAUDE.md) | Полное руководство по работе с репозиторием для Claude Code | 1322 строки |
| [AGENTS.md](AGENTS.md) | Кросс-инструментальные инструкции (стандарт agents.md) | 79 строк |
| [README.md](README.md) | Основное описание проекта | — |
| [MIGRATION.md](MIGRATION.md) | План миграции к организованной структуре | — |

### Планы и приоритеты (русский язык)

| Файл | Описание |
|------|----------|
| [ROADMAP.md](ROADMAP.md) | Дорожная карта развития проекта |
| [ПЛАН_РАЗВИТИЯ_ПРОЕКТА.md](ПЛАН_РАЗВИТИЯ_ПРОЕКТА.md) | Детальный план развития |
| [ПЛАН_РАЗВИТИЯ_ИТОГ.md](ПЛАН_РАЗВИТИЯ_ИТОГ.md) | Итоговый план развития |
| [ПЛАН_ДОРАБОТКИ_АВТОРЕФЕРАТА.md](ПЛАН_ДОРАБОТКИ_АВТОРЕФЕРАТА.md) | План доработки автореферата |
| [ПРИОРИТЕТЫ_НАПИСАНИЯ.md](ПРИОРИТЕТЫ_НАПИСАНИЯ.md) | Приоритеты написания разделов |
| [ЧТО_ДОПИСАТЬ_В_ДИССЕРТАЦИИ.md](ЧТО_ДОПИСАТЬ_В_ДИССЕРТАЦИИ.md) | Список задач для диссертации |
| [СВОДКА_ЧТО_ДОПИСАТЬ.md](СВОДКА_ЧТО_ДОПИСАТЬ.md) | Сводка недописанных разделов |

### Обзоры и аналитика

| Файл | Описание | Размер |
|------|----------|--------|
| [DSL_ACHIEVEMENTS_2024_2025.md](DSL_ACHIEVEMENTS_2024_2025.md) | Comprehensive обзор достижений DSL (15 разделов, 2024-2025) | ~100 страниц |

**Содержание DSL_ACHIEVEMENTS:**
1. Интеграция DSL ↔ LLM (DSL-Xpert, Grammar Prompting)
2. Нейросимволический синтез (NeuGuS, NEAR, Execution-Guided)
3. Language Workbenches (JetBrains MPS 2025.1, Xtext 2.38.0)
4. Промышленные применения (химия IBM, scientometrics, robotics, chatbots)
5. Low-code/no-code рынок ($30.1B → $101.7B, 2024-2030)
6. Ведущие LLM (Claude Sonnet 4.5: 77-82% SWE-bench, GPT-5, Gemini 2.5 Pro)
7. Bridging MDE and AI (Springer обзор 111 статей)
8. RAG для DSL (Retrieval-Augmented Generation)
9. MLIR и вычислительная инфраструктура
10. OIL: Industrial Case Study
11. Конференции (MODELS 2024, NeurIPS 2024, ASPLOS 2025)
12. Экспертные системы и DSL
13. Тренды 2025
14. Метрики успеха
15. Рекомендации для практиков

---

## 🤖 Методология Codev

**Директория:** [codev/](codev/)

**Описание:** Context-Driven Development — методология для сотрудничества разработчиков и AI-агентов.

### Протоколы

| Протокол | Описание | Статус |
|----------|----------|--------|
| [codev/protocols/spider/protocol.md](codev/protocols/spider/protocol.md) | Full SPIDER (multi-agent consultation, требует Zen MCP) | Доступен |
| [codev/protocols/spider-solo/protocol.md](codev/protocols/spider-solo/protocol.md) | SPIDER-SOLO (single-agent, self-review) | **Активный** |
| [codev/protocols/tick/protocol.md](codev/protocols/tick/protocol.md) | TICK (fast autonomous для простых задач) | Доступен |

**Активный протокол:** SPIDER-SOLO (Zen MCP не обнаружен)

### Спецификации

| Файл | Описание | Статус |
|------|----------|--------|
| [codev/specs/0001-dissertation-repository-documentation.md](codev/specs/0001-dissertation-repository-documentation.md) | Спецификация: Документация репозитория (638 строк) | Draft |

### Планы

| Файл | Описание | Статус |
|------|----------|--------|
| [codev/plans/0001-dissertation-repository-documentation.md](codev/plans/0001-dissertation-repository-documentation.md) | План: Создание документации (671 строка, 4 фазы) | Draft |

**Фазы плана:**
1. Phase 1: Создание INDEX.md (этот файл) — ✅ **В процессе**
2. Phase 2: Использование architecture-documenter для arch.md
3. Phase 3: Определение канонических версий, обработка chapters/
4. Phase 4: Обновление CLAUDE.md, создание update_docs.sh

### Обзоры

**Директория:** [codev/reviews/](codev/reviews/)
**Статус:** Пустая (обзоры создаются после завершения реализации)

### Ресурсы

**Директория:** [codev/resources/](codev/resources/)
**Назначение:** Справочные материалы и документация для Codev

---

## 🧰 Агенты Claude Code (.claude/agents/)

**Директория:** [.claude/agents/](.claude/agents/)

**Агенты установлены:**

| Агент | Описание | Размер |
|-------|----------|--------|
| [.claude/agents/spider-protocol-updater.md](.claude/agents/spider-protocol-updater.md) | Анализирует SPIDER реализации в других репозиториях, рекомендует улучшения протокола | 6.2 KB |
| [.claude/agents/architecture-documenter.md](.claude/agents/architecture-documenter.md) | Поддерживает comprehensive архитектурную документацию (arch.md) | 9.7 KB |
| [.claude/agents/codev-updater.md](.claude/agents/codev-updater.md) | Обновляет установку Codev до последней версии | 8.2 KB |

**Использование:**
```
"Invoke spider-protocol-updater to check improvements"
"Update arch.md using architecture-documenter"
"Update Codev installation using codev-updater"
```

---

## ⚙️ Конфигурации

### CI/CD

| Файл | Платформа | Описание |
|------|-----------|----------|
| [.gitlab-ci.yml](.gitlab-ci.yml) | GitLab CI | Сборка autoref.tex, block_diagram.tex, block_diagram2.tex |
| [bitbucket-pipelines.yml](bitbucket-pipelines.yml) | Bitbucket Pipelines | То же, что GitLab CI |

**Docker образ:** `fermiumlabs/latex-docker:latest`

### Git

| Файл | Описание |
|------|----------|
| [.gitignore](.gitignore) | Исключения Git (build/, *.aux, *.log, etc.) |

---

## 📂 Директории

### Архив и резервные копии

| Директория | Описание |
|-----------|----------|
| [copy/](copy/) | Резервные копии и старые версии файлов |
| [chapters/](chapters/) | Зеркальная структура глав (частично синхронизирована с корнем) |

**Статус chapters/:** Согласно [Phase 3 плана](codev/plans/0001-dissertation-repository-documentation.md#phase-3-определение-канонических-версий-и-очистка-дубликатов), планируется переместить в `copy/chapters-archive-2025-10-20/`.

### Дополнительные материалы

| Директория | Описание |
|-----------|----------|
| [docs/](docs/) | Дополнительные документы Word (.doc, .docx), презентации |
| [Диссертации/](Диссертации/) | Примеры диссертаций (для справки?) |
| [Другой пример/](Другой пример/) | Другие примеры (для справки?) |

---

## 🔍 Как найти нужный файл?

### По типу задачи

**Хочу отредактировать диссертацию:**
1. Основной документ: [dissertation.tex](dissertation.tex)
2. Главы: [section1.tex](section1.tex), [section2.tex](section2.tex), [section3.tex](section3.tex), [section4.tex](section4.tex)
3. Модульные части: [parts/section1/](parts/section1/), [parts/section2/](parts/section2/), etc.

**Хочу отредактировать автореферат:**
1. Основной автореферат: [autoref.tex](autoref.tex)
2. Метаданные: [metadata.tex](metadata.tex)

**Хочу добавить материал по DSL/AI:**
1. Расширенная Глава 1 (эволюция): [section1_dsl.tex](section1_dsl.tex)
2. Расширенная Глава 2 (модель): [section2_dsl_model.tex](section2_dsl_model.tex)
3. Расширенная Глава 3 (миграция): [section3_migration.tex](section3_migration.tex)
4. Обзор достижений DSL: [DSL_ACHIEVEMENTS_2024_2025.md](DSL_ACHIEVEMENTS_2024_2025.md)

**Хочу собрать документ:**
1. Все документы: `./scripts/build_all.sh` (Linux) или `scripts\build_all.cmd` (Windows)
2. Только автореферат: `./scripts/autoref.sh`
3. Только диссертацию: `pdflatex -output-directory=build dissertation.tex`

**Хочу понять архитектуру:**
1. Этот файл (INDEX.md)
2. Архитектура (когда будет создана): [arch.md](arch.md)
3. Полная спецификация: [codev/specs/0001-dissertation-repository-documentation.md](codev/specs/0001-dissertation-repository-documentation.md)
4. Инструкции: [CLAUDE.md](CLAUDE.md)

### По категории

| Категория | Файлы |
|-----------|-------|
| **Компиляция** | dissertation.tex, autoref.tex, metadata.tex |
| **Содержание глав** | section1-4.tex (корень), parts/section1-4/ (модули) |
| **Расширенные материалы** | section1_dsl.tex, section2_dsl_model.tex, section3_migration.tex, section4_educational_dsl.tex |
| **Справочники** | DSL_ACHIEVEMENTS_2024_2025.md, dsl_sources.tex |
| **Планы и TODO** | ROADMAP.md, ПЛАН_*.md, ЧТО_ДОПИСАТЬ_*.md, ПРИОРИТЕТЫ_НАПИСАНИЯ.md |
| **Сборка** | scripts/*.sh, scripts/*.cmd, scripts/*.bat |
| **Документация** | CLAUDE.md, AGENTS.md, README.md, codev/ |
| **Визуализация** | block_diagram.tex, str_*.tex, images/ |

---

## 📊 Статистика

**Последнее обновление:** 2025-10-20

| Метрика | Значение |
|---------|----------|
| **Всего .tex файлов** | 60+ (корень + parts/) |
| **Основные документы** | 7 (dissertation, autoref, titlepage, metadata, block diagrams) |
| **Главы (корень)** | 4 канонических + 7 альтернативных + 4 для автореферата + 4 расширенных |
| **Модульные части** | 26 файлов в parts/ |
| **Изображения** | 32 файла (PNG, JPG) |
| **Скрипты** | 14 файлов (.sh, .cmd, .bat) |
| **Документация** | 13 файлов (.md) |
| **Codev specs** | 1 (0001-dissertation-repository-documentation.md) |
| **Codev plans** | 1 (0001-dissertation-repository-documentation.md) |
| **Claude агенты** | 3 (spider-protocol-updater, architecture-documenter, codev-updater) |

---

## 🆘 Часто задаваемые вопросы

**Q: Какой файл редактировать?**
A: Редактируйте **канонические** версии (см. таблицу в разделе "Основные документы"). Для глав — файлы в корне (section1-4.tex) или модули в parts/.

**Q: Где хранятся скомпилированные PDF?**
A: В директории `build/`. Создаётся автоматически при сборке.

**Q: Как добавить новое изображение?**
A: Поместите файл в `images/`, используйте `\includegraphics{images/имя-файла.png}`.

**Q: Что делать с chapters/?**
A: Согласно плану, chapters/ будет перемещена в copy/ как архив. См. [Phase 3](codev/plans/0001-dissertation-repository-documentation.md#phase-3-определение-канонических-версий-и-очистка-дубликатов).

**Q: Как обновить этот INDEX.md?**
A: Вручную добавьте новый файл в соответствующую категорию. Обновите дату "Последнее обновление". (В будущем: скрипт `./scripts/update_docs.sh`).

**Q: Где найти документацию по Codev?**
A: См. [codev/protocols/spider-solo/protocol.md](codev/protocols/spider-solo/protocol.md) и секцию в [CLAUDE.md](CLAUDE.md#методология-codev-context-driven-development).

---

## 📚 Дополнительная информация

**Полная спецификация репозитория:**
[codev/specs/0001-dissertation-repository-documentation.md](codev/specs/0001-dissertation-repository-documentation.md)

**План создания документации:**
[codev/plans/0001-dissertation-repository-documentation.md](codev/plans/0001-dissertation-repository-documentation.md)

**Архитектурная документация (автогенерируемая):**
[arch.md](arch.md) — будет создана через агента `architecture-documenter` в Phase 2

**Инструкции для AI-агентов:**
[CLAUDE.md](CLAUDE.md) — Claude Code (1322 строки)
[AGENTS.md](AGENTS.md) — Кросс-инструментальный стандарт (79 строк)

---

**Контекст управляет разработкой.**

*Индекс создан согласно протоколу SPIDER-SOLO методологии Codev (Phase 1).*

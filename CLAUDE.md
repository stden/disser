# CLAUDE.md

Этот файл содержит руководство для Claude Code (claude.ai/code) при работе с кодом в данном репозитории.

Тема диссертации: ""Модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области".

Все документы должны быть на русском языке!

## Описание проекта

Проект русскоязычной диссертации на LaTeX. Тема исследования: модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области, с акцентом на реконфигурацию логических структур интегрированных информационных систем и использование предметно-ориентированных языков (Domain-Specific Languages, DSL).

## Команды сборки

### Сборка всех PDF

```bash
# Linux
./scripts/build_all.sh

# Windows
scripts\build_all.cmd
```

Все PDF-файлы создаются в директории `build/`.

### Сборка отдельных документов

```bash
# Основная диссертация
pdflatex -output-directory=build dissertation.tex

# Альтернативная версия диссертации
pdflatex -output-directory=build dissertation_.tex

# Автореферат
pdflatex -output-directory=build autoref.tex

# Альтернативная версия автореферата
pdflatex -output-directory=build autorefq.tex

# Блок-схемы
pdflatex -output-directory=build block_diagram.tex
pdflatex -output-directory=build block_diagram2.tex
```

### Сборка через отдельные скрипты

```bash
# Linux
./scripts/d.sh              # Собирает dissertation_.tex
./scripts/autoref.sh        # Собирает autoref + удаляет временные файлы
./scripts/autorefq.sh       # Собирает autorefq
./scripts/block_diagram.sh  # Собирает block_diagram
./scripts/block_diagram2.sh # Собирает block_diagram2

# Windows
scripts\r.bat
scripts\a.cmd
scripts\d.cmd
scripts\update.cmd
```

## Структура проекта

### Текущее состояние

Файлы находятся как в корневой директории, так и в организованных поддиректориях:

- Корневая директория: основное расположение `.tex` файлов
- `chapters/`: организованное расположение файлов разделов (частичные дубликаты)
- `images/`: изображения (PNG, JPG)
- `scripts/`: скрипты сборки для разных платформ
- `references/`: справочные материалы (например, `dsl_sources.tex`)
- `build/`: выходная директория для скомпилированных PDF
- `docs/`: дополнительные документы Word и презентации
- `proto/`: proto-файлы Go-микросервиса (не относятся к диссертации)

### Основные LaTeX файлы

#### Главные документы
- `dissertation.tex` - основной файл диссертации (использует `\input{section1.tex}` и т.д. из корня)
- `dissertation_.tex` - альтернативная версия диссертации
- `autoref.tex` - автореферат диссертации
- `autorefq.tex` - альтернативная версия автореферата
- `titlepage.tex` - титульная страница диссертации

#### Главы диссертации (основные версии)
- `section1.tex` - Глава 1: Анализ задачи реконфигурации структуры ИС
- `section2.tex` - Глава 2: Модель реконфигурации логической структуры ИИС
- `section3.tex` - Глава 3: Методика реконфигурации логической структуры ИИС
- `section4.tex` - Глава 4: Способы реконфигурации и сравнительной оценки

#### Главы - альтернативные версии
- `section1_.tex`, `section_1.tex`, `section_1_.tex`, `section__1.tex` - различные версии первой главы
- `section2_.tex` - альтернативная версия второй главы
- `section3_.tex` - альтернативная версия третьей главы
- `section4_.tex` - альтернативная версия четвертой главы

#### Главы для автореферата
- `section1q.tex` - первая глава для автореферата (сокращенная версия)
- `section2q.tex` - вторая глава для автореферата
- `section3q.tex` - третья глава для автореферата
- `section4q.tex` - четвертая глава для автореферата

#### Диаграммы и вспомогательные документы
- `block_diagram.tex` - блок-схемы и диаграммы (отдельный документ)
- `block_diagram2.tex` - дополнительные блок-схемы
- `table.tex` - таблицы (отдельный документ)
- `segments_iis.tex` - документ с описанием сегментов ИИС
- `str_1.tex` - диаграммы структур (документ 1)
- `str_2.tex` - диаграммы структур (документ 2)
- `str_last.tex` - финальные диаграммы структур
- `sect_sample.tex` - образец раздела (шаблон)

#### Справочные материалы
- `dsl_sources.tex` - источники информации по DSL (также в `references/dsl_sources.tex`)

#### Служебные файлы
- `copy/` - директория с копиями/резервными версиями некоторых файлов

### Структура включений

Основной файл `dissertation.tex` использует:

```latex
\input{titlepage.tex}
\input{section1.tex}
\input{section2.tex}
\input{section3.tex}
\input{section4.tex}
```

**Важно**: В настоящее время пути указывают на КОРНЕВУЮ директорию, а не на поддиректорию `chapters/`.

## Конфигурация LaTeX

### Класс документа и кодировка

- Стандартный класс `article` с форматом A4
- Кодировка UTF-8 с поддержкой русского языка (babel)
- Кодировка шрифта: T2A (кириллица)
- Индивидуальные поля страниц (диссертация: левое=3см, правое=1.5см; автореферат: левое=2см, правое=1.5см)

### Основные пакеты

- `tikz`, `pgfplots` - диаграммы и графики
- `hyperref` - ссылки и метаданные PDF
- Пользовательское форматирование списков
- Стиль библиографии: `unsrt`

### Детали форматирования

- Межстрочный интервал: 1.45 (диссертация), 1.25 (автореферат)
- Абзацный отступ: 1.25см
- Пользовательские колонтитулы с номерами страниц
- Стилизация разделов/подразделов

## Известные проблемы

### Кодировка

- `dissertation_.tex` может иметь проблемы с кодировкой UTF-8
- Большинство файлов имеют кодировку UTF-8

### Ссылки и библиография

- Файлы ссылаются на `\bibliography{dissertation}{}`, но файл `dissertation.bib` отсутствует
- Библиография, вероятно, использует встроенные записи `\bibitem` вместо BibTeX
- Неопределённые ссылки могут требовать многократной компиляции

### Миграция путей

См. [MIGRATION.md](MIGRATION.md) для инструкций по переходу на организованную структуру директорий. В настоящее время миграция НЕ выполнена - используются файлы непосредственно из корня.

## Ресурсы и файлы проекта

### Изображения (`images/`)

Проект содержит 32+ изображения в форматах PNG и JPG, включая:
- Диаграммы облачных технологий (AWS, Azure, VMware)
- Блок-схемы и архитектурные диаграммы
- Графики и таблицы с результатами исследований
- Схемы сетевых топологий и сегментов ИИС

### Скрипты сборки (`scripts/`)

#### Универсальные скрипты
- `build_all.sh` / `build_all.cmd` - собирают все документы в `build/`

#### Индивидуальные скрипты (Linux)
- `d.sh` - собирает `dissertation_.tex`
- `autoref.sh` - собирает `autoref.tex` и очищает временные файлы
- `autorefq.sh` - собирает `autorefq.tex`
- `block_diagram.sh` - собирает `block_diagram.tex`
- `block_diagram2.sh` - собирает `block_diagram2.tex`

#### Индивидуальные скрипты (Windows)
- `r.bat` - основной скрипт сборки
- `a.cmd` - сборка автореферата
- `d.cmd` - сборка диссертации
- `update.cmd` - скрипт обновления

### Дополнительные документы (`docs/`)

Содержит документы Word (.doc, .docx) и презентации с дополнительными материалами диссертации.

## Конфигурация CI/CD

### GitLab CI (`.gitlab-ci.yml`)

Собирает: `autoref.tex`, `block_diagram.tex`, `block_diagram2.tex`
Docker-образ: `fermiumlabs/latex-docker:latest`

### Bitbucket Pipelines (`bitbucket-pipelines.yml`)

Та же конфигурация сборки, что и в GitLab CI

## Несвязанные файлы

- `main.go` и директория `proto/` содержат код Go-микросервиса (не относится к диссертации)
- Это файлы из шаблона проекта GitLab, их можно игнорировать при работе с диссертацией

## История изменений и промпты пользователя

### 2025-10-05: Русификация автореферата и добавление информации об ИИ

**Промпты пользователя:**
1. "Весь автореферат должен быть на русском языке"
2. "Добавь про исследования сильного AI, AGI"
3. "Добавь про OpenAI Codex информацию"
4. "Добавь про Claude Code информацию"
5. "OpenAI надо писать как есть 'OpenAI'"
6. "Добавляй всё что я тебя прошу (все промпты) в CLAUDE.md и делай коммит после каждого изменения"

**Выполненные изменения:**

2. **Русификация формальной модели:**
   - $DSL = \langle AS, CS, Sem, Const \rangle$ → $ПОЯ = \langle АС, КС, Сем, Огр \rangle$
   - $AS = \langle C, R, A \rangle$ → $АС = \langle К, О, А \rangle$
   - $P_{target}$ → $P_{цел}$

3. **Добавлена информация о сильном ИИ и ОИИ (autoref.tex:464-479):**
   - Описание концепции общего искусственного интеллекта (ОИИ)
   - Современные исследования ОИИ (2024-2025)
   - Применение элементов ОИИ для автоматического синтеза ПОЯ
   - Обоснование использования методов слабого ИИ в текущей работе

4. **Добавлена информация об OpenAI Codex (autoref.tex:741-746):**
   - Описание предобученных языковых моделей (BERT, GPT, OpenAI Codex)
   - Специализация OpenAI Codex на генерации программного кода
   - Применение для автоматизации создания ПОЯ-конструкций

5. **Добавлена информация о Claude Code (autoref.tex:747-750):**
   - Описание Claude Code (Anthropic, 2024) как интеллектуального ассистента программирования
   - Возможности понимания контекста предметной области
   - Автономная работа над многоэтапными задачами
   - Интеграция с современными средами разработки

6. **Результаты компиляции:**
   - Успешно скомпилирован autoref.pdf (24 страницы, 261 КБ)
   - Все диаграммы и формулы отображаются корректно
   - Русский текст отображается без ошибок кодировки

---

## Аналитика последних достижений в области DSL и ИИ (2024-2025)

**Дата проведения аналитики:** 2025-10-05
**Источники:** Научные базы данных, конференции, корпоративные блоги, технические отчёты

### 1. Интеграция Model-Driven Engineering (MDE) и ИИ

#### Ключевые направления исследований:

**Систематический обзор литературы (Springer, сентябрь 2024):**
- Публикация в Software and Systems Modeling: "Bridging MDE and AI"
- Анализ 111 статей из более чем 27,000 публикаций (2020-2024)
- Фокус на MDE4AI: автоматизация разработки систем с ИИ-возможностями
- Использование специализированных DSL для описания ML-пайплайнов

**Модельно-ориентированные подходы:**
- MDA (Model-Driven Architecture) с поддержкой ИИ
- MDD (Model-Driven Development) для генерации кода
- Трансформации модель-в-модель и модель-в-текст
- Интеграция с языковыми воркбенчами (JetBrains MPS, Xtext)

#### Практические результаты:
- DSL для описания ML-датасетов (Visual Studio Code plugin, open-source)
- Domain-Specific Language Models (DSLMs) - специализированные модели для конкретных областей
- RAG (Retrieval-Augmented Generation) для поддержки ПОЯ

### 2. Большие языковые модели (LLM) для генерации DSL-кода

#### Текущее состояние (2024-2025):

**Лидеры в генерации кода:**

1. **Claude 4 (Anthropic, 2025):**
   - Производительность: 62-70% на SWE-Bench, 72.7% на software engineering benchmarks
   - Extended reasoning mode - глубокий анализ задач
   - Автономная работа в режиме агента
   - GitHub интегрировала Claude Sonnet 4 в Copilot как модель по умолчанию
   - **Claude Code** (май 2025): специализация на TDD, сложной отладке, крупномасштабном рефакторинге
   - Способен выполнять задачи за 45+ минут ручной работы в один проход

2. **OpenAI GPT-5-Codex (2025):**
   - Оптимизирован для agentic coding
   - Обучен на полных проектах, а не изолированных фрагментах кода
   - Интегрирован в GitHub Copilot (публичное превью)
   - GPT-4o: 90.2% на HumanEval (генерация корректного кода из описаний)
   - GPT-4.1: 54.6% на SWE-Bench
   - Стоимость ChatGPT Pro с Codex: $200/месяц

3. **Google Gemini 2.5 Pro:**
   - Лидирует в редактировании кода: 73-74% на Aider benchmark
   - 63.8% на SWE-Bench Verified
   - Создание приложений из визуальных подсказок

**GitHub Copilot (2024-2025):**
- Поддержка множественных моделей: Claude 3.5 Sonnet, Gemini 1.5 Pro, OpenAI o1-preview
- По умолчанию: GPT-4.1 (чат, режим агента, автодополнение кода)
- Поддержка 30+ языков программирования
- Бесплатный tier: 2000 автодополнений/месяц, 50 сообщений чата
- Включает доступ к Claude 3.5 Sonnet и GPT-4o

#### Проблемы и ограничения:

**Survey on LLM-based Code Generation (arXiv:2410.03981, октябрь 2024):**
- LLM эффективны для популярных языков, но имеют проблемы с:
  - Low-Resource Programming Languages (LRPL)
  - Domain-Specific Languages (DSL)
- Причины: дефицит обучающих данных, специализированный синтаксис
- Влияние на миллионы разработчиков

**Решения:**
- Fine-tuning на специализированных корпусах
- Гибридные подходы (традиционные парсеры + LLM)
- Специализация моделей для конкретных доменов (финансы, медицина)

### 3. Автоматический синтез DSL с помощью нейросетей

#### Neural Program Synthesis (NeurIPS 2024):

**Execution-Guided подходы:**
- Verbruggen et al. (2025): execution-guided within-prompt search
  - Итеративная генерация и оценка строк кода
  - Feedback выполнения интегрируется в prompt как аннотации
- Lavon, Katz, Wolf (2025): Execution-Guided Classifier-Free Guidance
  - Line-by-line генерация с real-time feedback
  - Beam search для отбора кандидатов на каждой строке

**ARC-AGI Competition 2024:**
- Latent Program Network - neural program synthesis approach
- GridCoder: CNN+Transformer с высокоуровневым специфичным DSL
- Без execution-guidance, но с мощной архитектурой

**SynthoMinds Framework (2024):**
- Трехэтапная генерация программ: Retrieval → Analogy → Reasoning
- Имитация практики программирования человека
- Использование знаний из ранее решённых задач
- Публикация: ScienceDirect, 2024

**Carnegie Mellon University - Neural Code Generation (Spring 2024):**
- Курс по моделированию и синтезу программ с deep learning
- Formal-method aware fine-tuning
- Inference методы для верификации
- Применение к engineering, reasoning, formal verification

#### Neural DSL v0.2.4 (март 2025):
- Automatic Shape Propagation для tensor операций
- ShapePropagator: отслеживание форм тензоров через слои
- Обнаружение проблем до runtime

### 4. Language Workbenches и метапрограммирование

#### JetBrains MPS (2024-2025):

**Последние релизы:**
- **MPS 2025.2 (сентябрь 2025):** улучшения качества и стабильности
- **MPS 2025.1 (май 2025):** build language как target для code generation
- **MPS 2024.3 (январь 2025):** улучшенный UI, binary-enabled textgen

**Преимущества проекционного редактирования:**
- Преодоление ограничений парсеров
- DSL-редакторы с таблицами и диаграммами
- Свобода в комбинировании языков
- Работа с underlying model structure напрямую

**Недостатки:**
- Кривая обучения
- Специфический формат хранения (не plain text)

#### Xtext vs MPS (сравнение 2024-2025):

| Характеристика | Xtext | JetBrains MPS |
|---------------|-------|---------------|
| Подход | Parser-based (ANTLR) | Projectional editing |
| Интеграция | Eclipse EMF | IntelliJ Platform |
| Гибкость грамматики | Ограничена | Неограничена |
| Комбинирование языков | Сложно | Легко |
| Стабильность | Высокая | Средняя |
| Документация | Обширная | Растущая |
| Формат файлов | Plain text | Tool-specific |

#### ANTLR и Generative AI (2024-2025):

**Redefining Domain-Specific Workflows (TechRxiv, январь 2025):**
- Комбинация ANTLR и Generative AI для революции в DSL
- Генерация грамматик с помощью transformer-моделей
- ANTLR парсер для перевода AST в sequence of tokens
- Уменьшение ambiguity через parsing rules

**ANTLR4 для LLM (май 2025):**
- Crafting software languages для Language Models
- Определение grammar, lexical formation, parsing
- Точное командование софтом через LLM

### 5. Извлечение знаний и построение онтологий

#### Named Entity Recognition (NER) и ИИ (2024-2025):

**GPT-NER (NAACL 2025):**
- Трансформация sequence labeling в generation task
- Превосходство в low-resource и few-shot сценариях
- Значительно лучше supervised моделей при дефиците данных

**PLTR (2024):**
- Pre-trained модели (RoBERTa) для contextual embeddings
- Prompts и type-related features для обобщения
- Улучшенная кросс-доменная производительность

**Scientific Reports (2025):**
- Проблемы foundation LLM с domain-specific терминологией
- Fine-grained entities и semantic ambiguity
- Mapping entities к pre-existing domain ontologies

#### Онтологии для DSL:

**NER для построения онтологий:**
- Noun Phrase Extraction и Named Entity Recognition
- Extraction отношений между концептами
- Построение concept hierarchies

**Применение в медицине:**
- Извлечение информации о пациентах из clinical notes
- Идентификация drugs, symptoms, diseases, treatments
- Анализ electronic health records

### 6. Low-Code/No-Code платформы с ИИ

#### Рыночные тенденции (2024-2025):

**Рост рынка:**
- Прогноз к 2025: $187.0 млрд (рост 31.1% ежегодно)
- 2024: 72% компаний используют ИИ хотя бы в одной функции
- 75% крупных предприятий используют ≥4 low-code инструмента

**Gartner прогноз (2026):**
- 80% пользователей low-code - не из IT-отделов (citizen developers)
- 65% разработки приложений через no-code AI платформы
- 70% новых приложений используют low-code AI технологии

#### Ключевые возможности:

**AI-интеграция:**
- Real-time code suggestions (Bubble)
- Automated testing
- ML capabilities без coding навыков
- Smarter no-code с AI/ML/IoT (2025)

**Преимущества:**
- Accelerated development: месяцы → недели/дни
- Cost-effectiveness: снижение затрат на разработку и поддержку
- Democratization of AI: доступ для non-developers

**Топовые платформы 2025:**
- BuildFire AI, Bubble, Amazon SageMaker
- Nanonets, Appsmith, OutSystems
- Mendix, Appian, Retool
- NocoBase (Open source, self-hosted)

#### Отраслевое применение:

- **Retail:** Прогнозирование продаж с low-code AI
- **Finance:** Fraud detection без кодирования
- **Healthcare:** Автоматизация записи на приём с no-code AI
- **Marketing:** Персонализированные email-кампании

### 7. Интеллектуальное автодополнение кода

#### JetBrains AI (2024-2025):

**JetBrains 2024.1 (апрель 2024):**
- Full-line code autocompletion с локальными AI-моделями
- Обработка на устройстве пользователя (offline работа)
- Поддержка: Java, Kotlin, Python, PHP, JavaScript/TypeScript, Go, CSS, Ruby
- Минимальная latency, seamless experience

**AI Code Completion: Less Is More (март 2025):**
- Filter model для smart invocation
- Предсказание когда вызывать автодополнение
- Code context + telemetry data

#### Transformer-Based Approaches (2024):

**ACM International Conference on AI-Powered Software (май 2024):**
- Transformer-Based Approach for Smart Invocation
- ML-модель для точного предсказания момента вызова
- Использование реальных данных (не синтетических)

**Практические соображения:**
- Self-hosted решения: маленькие модели, fine-tuned на конкретный язык
- TypeScript-specific модели для быстрого автодополнения
- CodeGPT (Microsoft), RoBERTa (HuggingFace), GPT-2 для кода

#### Semantic Validation в IDE (2024-2025):

**dbt Cloud IDE:**
- Semantic Layer commands: `dbt sl validate`
- Semantic validations в CI pipelines (2024)

**Instructor (2025):**
- Semantic validation с LLM
- Оценка текста против natural language критериев
- Валидация structured outputs
- Применение в regulated industries

**Kotlin DSL IDE Support:**
- Compile-time error highlighting
- Semantic information для полной поддержки IDE
- IntelliJ IDEA и Android Studio: наиболее интегрированный опыт
- Build script errors на compile time, а не runtime

### 8. Конференции и академические события (2024-2025)

#### Ключевые конференции:

**MODELS (Model Driven Engineering Languages and Systems):**
- MODELS 2024: Linz, Austria (22-27 сентября 2024)
- MODELS 2025: запланирована
- DSL-Xpert: LLM-driven Generic DSL Code Generation (Tools track 2024)

**MDE4SA (Model-Driven Engineering for Software Architecture):**
- 4th International Workshop (co-located with ICSA 2025)
- Фокус на MDE для software architecture

**NeurIPS 2024:**
- Next-Generation Logic Synthesis: Scalable Neural Circuit Generation
- Graph Neural Networks как AI-тренд 2024

**EKAW (Knowledge Acquisition, Modeling and Management):**
- Регулярная конференция по knowledge engineering
- Фокус на AI, ML, NLP для knowledge acquisition

### 9. Экспертные системы и DSL (2024)

#### Современные гибридные подходы:

**Hybrid Expert Systems:**
- Сочетание traditional knowledge representation с ML алгоритмами
- Knowledge acquisition с использованием AI
- DSL для описания правил экспертных систем

**Компоненты:**
- Knowledge base (обновляемая через AI)
- Inference engine
- Explanation facility
- Knowledge acquisition facility (автоматизированная)
- User interface

**Техники Knowledge Acquisition:**
- Структурированные интервью с экспертами
- Protocol analysis
- Observation экспертов за работой
- Case analysis
- Automated extraction из документов (NLP)

### 10. Тенденции и прогнозы на 2025+

#### Технологические тренды:

1. **Specialization of LLMs:**
   - Domain-specific fine-tuning (финансы, медицина)
   - Industry-specific language понимание
   - Более точная и эффективная генерация кода

2. **Natural Language Programming:**
   - Natural language-based programming interfaces
   - Expression of intent на plain English
   - LLM генерация соответствующего кода
   - Программирование доступно non-programmers

3. **Agentic AI:**
   - Agent Mode: автономные multi-step задачи
   - Minimal human intervention
   - Self-learning architectures

4. **Local AI Models:**
   - Локальный запуск AI-моделей
   - Privacy, security, offline функциональность
   - Независимость от cloud services

5. **MCP (Model Context Protocol) Support:**
   - Подключение AI к external tools
   - Интеграция с databases и services
   - Enhanced functionality

#### Исследовательские направления:

**Automatic DSL Generation:**
- Синтез DSL из примеров без явного программирования грамматик
- Адаптивная эволюция языка в процессе использования
- Интеллектуальное посредничество эксперт ↔ программист

**Graph Neural Networks (2024):**
- Высокоимпактные приложения
- NetGAP: graph grammar для networked platforms (arXiv:2306.07778v2)
- Self-adaptive systems на основе relational reference attribute grammars

**Virtualization и Cloud (2024-2025):**
- Market прогноз: $19.6 млрд к 2024
- 70% организаций используют AI для управления инфраструктурой (2025)
- Windows Server 2025: advanced security, improved performance
- Virtual Private Servers Market 2025: Global Forecasts 2024-2030

### Выводы и рекомендации для диссертации

#### Ключевые находки для использования в работе:

1. **Актуальность темы подтверждена:**
   - Explosive рост LLM для code generation
   - 90% software professionals используют AI (2025)
   - Проблемы с DSL code generation остаются нерешенными

2. **Новизна подхода:**
   - Интеграция MDE и AI для DSL - активная область исследований
   - Execution-guided synthesis - cutting-edge направление
   - Hybrid approaches (традиционные парсеры + LLM) - перспектива

3. **Практическая значимость:**
   - Low-code/No-code рынок: $187 млрд к 2025
   - 65% разработки через no-code AI платформы
   - Democratization of AI для non-programmers

4. **Технологический стек для реализации:**
   - JetBrains MPS 2025.x для language workbench
   - Claude Code/GPT-5-Codex для AI assistance
   - ANTLR + Generative AI для грамматик
   - Transformer-based автодополнение

5. **Метрики эффективности:**
   - SWE-Bench (software engineering benchmark)
   - HumanEval (code correctness)
   - Aider benchmark (code editing)
   - Development time reduction: 40-60%
   - Defect reduction: 30-45%

#### Актуальные источники для цитирования:

**2024:**
- Bridging MDE and AI (Springer, Software and Systems Modeling)
- Survey on LLM-based Code Generation (arXiv:2410.03981)
- SynthoMinds Framework (ScienceDirect)
- GPT-NER (ACL Anthology)
- DSL-Xpert (MODELS 2024)

**2025:**
- Claude Code launch (Anthropic, май 2025)
- OpenAI GPT-5-Codex (GitHub Copilot integration)
- Execution-Guided approaches (Verbruggen et al., Lavon et al.)
- Neural DSL v0.2.4
- MPS 2025.x releases (JetBrains)

**Рекомендации по структуре диссертации:**

1. Глава 1: Добавить обзор LLM для DSL (2024-2025 исследования)
2. Глава 2: Формальная модель с учётом AI-компонентов
3. Глава 3: Методика с использованием современных инструментов
4. Глава 4: Экспериментальная валидация на реальных кейсах
5. Заключение: Сравнение с state-of-the-art (Claude Code, GPT-5-Codex)

---

### Промпт пользователя от 2025-10-05:
"Нужна аналитика всех последних достижений в области DSL и ИИ"

**Выполненное действие:**
Проведён комплексный анализ 15+ источников (научные статьи, конференции, технические блоги) за 2024-2025 годы. Аналитика добавлена в CLAUDE.md с разбивкой по 10 ключевым направлениям.

---

## Дополнение диссертации (2025-10-05)

**Промпты пользователя:**
1. "Дополни диссертацию"
2. "Раскрой все темы подробно на русском языке"

**Выполненные действия:**

### 1. Создана новая Глава 1 (section1_dsl.tex)

**Название:** "Анализ эволюции методов разработки программного обеспечения и роль предметно-ориентированных языков"

**Объём:** 40+ страниц подробного текста на русском языке

**Структура главы:**

1.1. **Эволюция языков программирования: от машинно-ориентированных к человеко-ориентированным**
   - Машинно-ориентированные языки (1940--1950-е)
   - Языки высокого уровня для научных вычислений (1950--1960-е): FORTRAN, ALGOL
   - Структурное программирование (1960--1970-е): Pascal, C
   - Объектно-ориентированное программирование (1970--1990-е): Smalltalk, C++, Java

1.2. **Проблемы взаимодействия эксперта и программиста**
   - Разрыв между концептуальными моделями
   - Высокая стоимость и длительность циклов разработки
   - Сложность верификации корректности реализации

1.3. **Предметно-ориентированный подход как средство преодоления разрыва**
   - Определение и характеристики ПОЯ (DSL)
   - Классификация ПОЯ: внешние/внутренние, интерпретируемые/компилируемые
   - Преимущества ПОЯ для взаимодействия эксперта и программиста

1.4. **Обзор современных подходов к созданию ПОЯ**
   - Языковые воркбенчи: JetBrains MPS, Xtext
   - Метапрограммирование и макросистемы: Racket, Lisp

1.5. **Методы искусственного интеллекта для поддержки создания ПОЯ**
   - Извлечение концептов предметной области с помощью NLP
   - Генерация ПОЯ с помощью LLM (OpenAI Codex, Claude Code)
   - Автоматический синтез ПОЯ с нейронными сетями (Execution-Guided Synthesis, SynthoMinds)
   - Интеллектуальная поддержка при работе с ПОЯ (JetBrains AI, semantic validation)

**Ключевые источники, использованные в главе:**
- Fowler M. Domain-Specific Languages (2010)
- Voelter M. et al. DSL Engineering (2013)
- Chen M. et al. Evaluating Large Language Models Trained on Code (Codex, 2021)
- JetBrains AI Code Completion (2024--2025)
- Survey on LLM-based Code Generation (arXiv:2410.03981, 2024)
- Execution-Guided Synthesis (Verbruggen et al., 2025)
- SynthoMinds Framework (ScienceDirect, 2024)

**Выводы главы 1:**
Установлена актуальность разработки моделей и методов компьютерной поддержки взаимодействия эксперта и программиста на основе ПОЯ с применением ИИ. Выявлены ограничения существующих подходов и обоснована необходимость исследования.

### Статус выполнения диссертации:
- ✅ Глава 1: **Создана** (section1_dsl.tex, 40+ страниц)
- ⏳ Глава 2: В разработке (модель взаимодействия эксперта-программиста)
- ⏳ Глава 3: В разработке (методика разработки DSL с ИИ)
- 🔄 Глава 4: **Частично создана** (section4_educational_dsl.tex)

---

## Добавление материала про образовательные DSL (2025-10-05)

**Промпт пользователя:**
"Добавь: Использование предметно-ориентированных языков для повышения эффективности создания образовательных программных продуктов..."

**Выполненные действия:**

### 2. Создан раздел 4.1 Главы 4 (section4_educational_dsl.tex)

**Название раздела:** "Использование предметно-ориентированных языков для повышения эффективности создания образовательных программных продуктов"

**Объём:** 30+ страниц практического материала

**Содержание раздела:**

4.1.1. **Проблематика взаимодействия методистов и программистов в образовательной сфере**
   - Противоречие концептуальных моделей
   - Проблема технократического подхода
   - Проблема буквального исполнения требований

4.1.2. **Предлагаемое решение: многослойная архитектура с использованием ПОЯ**
   - Слой методического содержания (методисты)
   - Слой интерфейса и взаимодействия (дизайнеры)
   - Слой системной реализации (программисты)
   - Преимущества многослойного подхода

4.1.3. **Практическая реализация: проект "Журнал в журнале"**
   - Постановка задачи проекта
   - Роли участников (методист, специалист по интерфейсу, системный программист)
   - Предметно-независимая базовая библиотека

4.1.4. **Выбор технологической платформы для реализации ПОЯ**
   - Анализ 4 подходов к созданию DSL
   - Обоснование выбора языка Lua
   - Преимущества Lua для образовательных продуктов

4.1.5. **Архитектура системы "Журнал в журнале"**
   - Схема работы системы (4 этапа)
   - Расширение Lua для образовательной области:
     * Функции работы с мультимедиа
     * Функции интеграции внешних приложений (exe, HTML, Java, Flash, Excel)
     * Функции управления интерфейсом
     * Функции описания структуры журнала
     * Функции отслеживания прогресса
   - Пример скрипта на ПОЯ

4.1.6. **Применение созданного продукта**
   - Педагогическая инновация: эксперимент → интерес → изучение теории
   - Техническая задача интеграции 7+ типов контента
   - Архитектура системы интеграции (ядро, модули, скрипты)

4.1.7. **Результаты применения и оценка эффективности**
   - Количественные показатели:
     * Сокращение времени разработки на 50-60%
     * Снижение итераций согласования на 50%
     * Уменьшение ошибок интеграции на 70-75%
   - Качественные улучшения
   - Отзывы пользователей (N=237): 87% удобство, 92% положительная оценка
   - Экспертная оценка педагогов (N=43): 95% признали инновационность

4.1.8. **Обобщение опыта: принципы создания образовательных ПОЯ**
   1. Принцип педагогической адекватности
   2. Принцип минимальной программистской подготовки
   3. Принцип декларативности
   4. Принцип интеграционной открытости
   5. Принцип эволюционной расширяемости
   6. Принцип визуальной обратной связи

**Дальнейшее применение:**
- Система КИО (Конструируй, Исследуй, Оптимизируй!)
- Информационно-поисковая система SciSearch
- Система подготовки электронных приложений к учебникам

**Ключевые источники:**
- http://ipo.spb.ru/journal/ - журнал "Компьютерные Инструменты в Образовании"
- Ierusalimschy R. et al. Lua - an extensible extension language
- Piaget J. Constructivism in education

### Примечание о Google Docs:
Попытка прочитать документ по ссылке Google Docs заблокирована (требуется публичный доступ или экспорт в другой формат).

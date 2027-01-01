# LLM для кода, MDE и ИИ, RAG, MLIR

> Часть обзора «Последние достижения в области предметно-ориентированных языков (DSL) 2024-2025»; оглавление — [README](README.md).

## 6. Ведущие LLM для генерации кода (2024-2025)

### 6.1 Claude 4 (Anthropic)

#### Claude Sonnet 4.5
**Релиз:** 2024-2025
**SWE-bench Verified:**
- **Single compute:** 77.2%
- **Parallel inference:** 82%
- **Статус:** Топ среди всех coding LLMs 2025 года

**Ключевые возможности:**
- Генерация кода
- Выполнение кода
- Создание файлов
- Комбинированный подход (generation + execution + file creation)

#### Claude 3.7 Sonnet
**Релиз:** 24 февраля 2025

**Особенность:**
- Первая гибридная AI reasoning модель
- **Выбор режима:**
  - Rapid responses (быстрые ответы)
  - Step-by-step reasoning (пошаговое рассуждение)

#### Claude Code
**Релиз:** Май 2025
**Тип:** Первый агентный инструмент кодирования от Anthropic

**Возможности:**
1. **Поиск и чтение кода** в репозитории
2. **Редактирование файлов** с пониманием контекста
3. **Написание и запуск тестов** автоматически
4. **Коммит и push** в GitHub
5. **Использование command-line инструментов**

**Применение:**
- Автономное решение многоэтапных задач разработки
- Minimal human intervention
- End-to-end workflow automation

**GitHub интеграция:**
- Claude Sonnet 4 интегрирован в GitHub Copilot как модель по умолчанию
- Seamless experience для разработчиков

---

### 6.2 GPT-5 (OpenAI)

**Релиз:** Август 2025

**Характеристики:**
- **Unified model:** комбинация reasoning capabilities (o-series) + fast responses (GPT-series)
- **Real-time router:** интеллектуальное решение, когда включать deep thinking
- **SWE-bench Verified:** 74.9%
- **Сравнение:** Опережает o3 (69.1%)

**Ценообразование:**
- **ChatGPT Pro с GPT-5/Codex:** $200/месяц

**Эволюция:**
- GPT-4o: **90.2%** на HumanEval (генерация корректного кода из описаний)
- GPT-4.1: **54.6%** на SWE-bench

---

### 6.3 Google Gemini 2.5 Pro

**Релиз:** Август 2025 (Deep Think mode)

**Достижения:**
- **WebDev Arena coding leaderboard:** Топ-1
- **Редактирование кода:** 73-74% на Aider benchmark
- **SWE-bench Verified:** 63.8%

**Особенности:**
- Создание приложений из визуальных подсказок (screenshots → code)
- Понимание дизайна и UI/UX
- Генерация frontend + backend кода

---

### 6.4 Сравнение топовых моделей

| Модель | SWE-bench Verified | Особенность | Релиз |
|--------|-------------------|-------------|-------|
| **Claude Sonnet 4.5** | 77.2% (82% parallel) | Agentic coding tool | 2024-2025 |
| **GPT-5** | 74.9% | Unified reasoning + speed | Август 2025 |
| **Gemini 2.5 Pro** | 63.8% | Visual → code | Август 2025 |
| **o3** | 69.1% | Deep reasoning | 2025 |
| **GPT-4o** | — | 90.2% HumanEval | 2024 |

---

## 7. Bridging MDE and AI (Систематический обзор литературы 2024)

**Публикация:** "Bridging MDE and AI: a systematic review of domain-specific languages and model-driven practices in AI software systems engineering"
**Журнал:** Software and Systems Modeling, Springer, сентябрь 2024

### Методология обзора

**Охват:**
- Анализ **111 статей** из более чем **27,000 публикаций** (2020-2024)
- Фокус на пересечении MDE (Model-Driven Engineering) и AI

### Ключевые направления

#### 7.1 MDE4AI: MDE для разработки AI-систем

**Идея:**
- Использование DSL и моделей для упрощения разработки систем с AI-возможностями
- Абстракция над сложностью ML-пайплайнов

**Практические результаты:**
- **DSL для описания ML-датасетов**
  - Visual Studio Code plugin (open-source)
  - Декларативное описание структуры датасетов
  - Автоматическая валидация и трансформации

- **Domain-Specific Language Models (DSLMs)**
  - Специализированные модели для конкретных областей (медицина, финансы, производство)
  - Обучение на доменных корпусах
  - Повышенная точность для специфической терминологии

#### 7.2 Модельно-ориентированные подходы

**Model-Driven Architecture (MDA) с поддержкой ИИ:**
- Platform-Independent Models (PIM) описывают AI-логику
- Автоматическая трансформация в Platform-Specific Models (PSM)
- Генерация кода для TensorFlow, PyTorch, ONNX

**Model-Driven Development (MDD) для генерации кода:**
- Моделирование нейронных сетей в графическом редакторе
- Автоматическая генерация training pipelines
- Интеграция с MLOps инструментами

#### 7.3 Трансформации моделей

**Model-to-Model (M2M) трансформации:**
- Преобразование высокоуровневых моделей AI-задач в низкоуровневые
- Оптимизация архитектур нейронных сетей
- Адаптация к целевым платформам (cloud, edge, mobile)

**Model-to-Text (M2T) трансформации:**
- Генерация исходного кода из моделей
- Создание документации и тестов
- Генерация конфигурационных файлов

#### 7.4 Языковые воркбенчи для AI

**Интеграция с MPS и Xtext:**
- JetBrains MPS для проектирования ML-пайплайнов
- Xtext для текстовых DSL описания экспериментов
- Spoofax для гибридных нотаций

---

## 8. Retrieval-Augmented Generation (RAG) для DSL (2024-2025)

### 8.1 Концепция RAG для редких DSL

**Проблема:**
- LLM плохо работают с low-resource programming languages (LRPL)
- Дефицит обучающих данных для специализированных DSL
- Специфический синтаксис и семантика

**Решение RAG:**
1. **Knowledge Base:** сбор примеров DSL-кода, документации, tutorials
2. **Retrieval:** поиск релевантных примеров по запросу
3. **Augmentation:** добавление найденных примеров в context LLM
4. **Generation:** генерация кода с учётом примеров

### 8.2 Few-Shot Learning для DSL

**Методика:**
- Предоставление **2-5 примеров** использования DSL в prompt
- LLM обучается in-context на примерах
- Генерация кода в том же стиле

**Результаты:**
- Значительное улучшение качества для редких DSL
- Не требуется fine-tuning модели
- Быстрая адаптация к новым доменам

### 8.3 Гибридные подходы (2024)

**Survey on LLM-based Code Generation (arXiv:2410.03981, октябрь 2024):**
- Comprehensive обзор методов генерации кода с LLM
- Фокус на low-resource и domain-specific языках

**Рекомендации:**
- **Для популярных языков (Python, Java):** прямое использование LLM
- **Для редких DSL:** RAG + Few-Shot
- **Для критичных систем:** Traditional parsers + LLM + верификация

---

## 9. MLIR и вычислительная инфраструктура для DSL (2024-2025)

### 9.1 MLIR (Multi-Level Intermediate Representation)

**Публикация:** "Leveraging the MLIR infrastructure for the computing continuum" (сентябрь 2024)

**Идея:**
- MLIR как универсальная инфраструктура для компиляции DSL
- Multi-level представление позволяет оптимизации на разных уровнях абстракции

**Применение для DSL:**
- Определение DSL как MLIR dialect
- Повторное использование оптимизационных проходов
- Целевая генерация для разнородных архитектур (CPU, GPU, FPGA, TPU)

### 9.2 CINM (Cinnamon)

**Публикация:** ASPLOS 2025 (предстоящая)

**Тема:** "Compilation Infrastructure for Heterogeneous Compute In-Memory and Compute Near-Memory Paradigms"

**Идея:**
- DSL для программирования систем с compute-in-memory (CIM) и compute-near-memory (CNM)
- Автоматическая оптимизация для использования in-memory вычислений
- Целевые архитектуры: processing-in-memory (PIM) chips

**Значимость:**
- Emerging memory technologies (ReRAM, MRAM, PCM)
- Снижение энергопотребления на 10-100x для AI-задач
- DSL скрывает сложность гетерогенных архитектур

---

# Кейс OIL, сообщество, открытые проблемы, метрики

> Часть обзора «Последние достижения в области предметно-ориентированных языков (DSL) 2024-2025»; оглавление — [README](README.md).

## 10. OIL: Industrial Case Study (Февраль 2025)

**Публикация:** "OIL: An Industrial Case Study in Language Engineering with Spoofax"
**Журнал:** Software and Systems Modeling, февраль 2025

**Описание проекта:**
- Разработка DSL для нефтяной промышленности (OIL = Oil Industry Language)
- Language workbench: Spoofax
- Цель: упрощение конфигурации сложного промышленного оборудования

**Результаты:**
- Снижение ошибок конфигурации на 60%
- Сокращение времени обучения новых инженеров на 40%
- Повышение безопасности критичных операций

**Уроки для индустрии:**
- Важность вовлечения доменных экспертов на всех этапах
- Постепенное внедрение DSL параллельно со старыми практиками
- Инвестиции в инструментарий (IDE, валидаторы, документация)

---

## 11. Ключевые конференции и сообщество (2024-2025)

### 11.1 MODELS 2024

**Даты:** 22-27 сентября 2024
**Место:** Линц, Австрия
**Полное название:** ACM/IEEE 27th International Conference on Model Driven Engineering Languages and Systems

**Ключевые темы:**
- Large Language Models for Model-Driven Engineering
- DSL code generation с LLM
- Multi-step automated domain modeling
- AI-augmented language workbenches

**Новые workshops:**
- **LLM4MDE 2024** — First Large Language Models for Model-Driven Engineering Workshop

### 11.2 STAF 2024

**Даты:** Июль 2024
**Workshop:** LLM4MDE 2024 (co-located with STAF)

**Фокус:**
- Применение LLM для автоматизации MDE
- Challenges и opportunities
- Empirical studies

### 11.3 NeurIPS 2024

**Секция:** Neural Program Synthesis

**Ключевые работы:**
- Execution-Guided Neural Program Synthesis
- Neural-Symbolic методы
- Differentiable DSL interpreters

### 11.4 ASPLOS 2025 (предстоящая)

**Ожидаемые публикации:**
- CINM (Cinnamon) — компиляция для CIM/CNM
- DSL для энергоэффективных архитектур
- Оптимизирующие компиляторы для heterogeneous systems

---

## 12. Будущие направления и открытые проблемы

### 12.1 Автоматическая генерация DSL из примеров

**Текущее состояние:**
- Исследования в early stages
- Proof-of-concept системы (NEAR, NeuGuS)

**Цель:**
- Синтез DSL из input-output examples
- Адаптивная эволюция языка в процессе использования
- Минимизация участия языковых инженеров

**Вызовы:**
- Ambiguity в спецификациях
- Гарантии корректности синтезированного языка
- Usability синтезированных синтаксисов

### 12.2 Explainable AI для DSL-генерации

**Проблема:**
- LLM — "чёрные ящики"
- Сложно понять, почему сгенерирован конкретный код
- Риски для критичных систем

**Направления решения:**
- Attention visualization для понимания reasoning
- Трассировка решений LLM
- Explainable neurosymbolic методы

### 12.3 Formal Verification DSL-программ

**Актуальность:**
- DSL часто используются в safety-critical доменах (automotive, aerospace, medical)
- Необходимы гарантии корректности

**Подходы:**
- Встроенная верификация на уровне языка
- Интеграция с theorem provers (Coq, Isabelle)
- Автоматическая генерация invariants

### 12.4 Multi-paradigm DSL

**Идея:**
- Комбинация декларативных, императивных, функциональных парадигм в одном DSL
- Выбор подходящего стиля для каждого аспекта домена

**Примеры:**
- Декларативные правила бизнес-логики
- Императивные процедуры обработки
- Функциональные трансформации данных

**Вызовы:**
- Сложность реализации компилятора/интерпретатора
- Обучение пользователей множественным парадигмам
- Тулинг и IDE support

### 12.5 Живые DSL (Live DSL)

**Концепция:**
- Мгновенная обратная связь при редактировании DSL-программ
- Live preview результатов
- Интерактивная отладка

**Примеры:**
- Live diagrams (изменение кода → мгновенное обновление диаграммы)
- Live data visualization
- Immediate execution без компиляции

**Технологии:**
- Projectional editors (MPS)
- WebAssembly для in-browser execution
- Cloud-based live environments

---

## 13. Метрики успеха и KPI для DSL-проектов (2024-2025)

### 13.1 Технические метрики

**Генерация кода:**
- **Correctness:** процент сгенерированного кода без ошибок
  - Claude Sonnet 4.5: 77-82% (SWE-bench)
  - GPT-5: 74.9% (SWE-bench)
  - Gemini 2.5 Pro: 63.8% (SWE-bench)

**Производительность:**
- Time to first result (TTFR)
- Compilation/interpretation speed
- Runtime performance сгенерированного кода

**Качество кода:**
- Maintainability index
- Cyclomatic complexity
- Code coverage (для generated tests)

### 13.2 Пользовательские метрики

**Learnability:**
- Время обучения до первого продуктивного использования
  - Target для хорошего DSL: < 4 часов для доменного эксперта

**Productivity:**
- Lines of DSL code vs equivalent GPL code (reduction factor)
  - Типичные показатели: 5x-10x сокращение

**Satisfaction:**
- Net Promoter Score (NPS)
- System Usability Scale (SUS)

### 13.3 Бизнес-метрики

**Time-to-Market:**
- Сокращение цикла разработки
  - Low-code/no-code: 40-70% сокращение
  - Custom DSL: 30-60% сокращение

**Cost Reduction:**
- Снижение стоимости разработки и поддержки
  - Типичные показатели: 25-50% экономия

**Defect Density:**
- Дефектов на 1000 строк кода
  - DSL-based: 0.3-0.8 дефектов/KLOC
  - Traditional: 1.0-5.0 дефектов/KLOC

---

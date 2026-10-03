# Plan: Создание comprehensive документации репозитория диссертации

## Metadata
- **ID**: plan-2025-10-20-dissertation-repo-docs
- **Status**: draft
- **Specification**: [0001-dissertation-repository-documentation.md](../specs/0001-dissertation-repository-documentation.md)
- **Created**: 2025-10-20
- **Author**: Claude (Anthropic)
- **Protocol**: SPIDER-SOLO (single-agent, self-review)

## Executive Summary

Согласно спецификации 0001, выбран **гибридный подход (Approach 3)** для создания документации репозитория:

1. **0001-spec.md** (✅ создана) — стратегическая документация, поддерживается вручную
2. **arch.md** (⏳ создать) — автогенерируемая тактическая документация через агента `architecture-documenter`
3. **INDEX.md** (⏳ создать) — краткий индекс всех файлов для быстрого поиска

Этот план разбивает реализацию на **4 фазы** с чёткими deliverables и acceptance criteria. Каждая фаза следует IDE циклу: **Implement → Defend → Evaluate**.

## Success Metrics

### Из спецификации (copied)
- [x] Создана спецификация 0001 ✅
- [ ] Создан arch.md с визуальными диаграммами
- [ ] Создан INDEX.md со списком всех документов
- [ ] Определена каноническая версия для каждого файла
- [ ] Устранено дублирование между корнем, chapters/, parts/

### Implementation-specific metrics
- [ ] **arch.md coverage**: 100% директорий описаны
- [ ] **INDEX.md completeness**: Все .tex, .md, .sh/.cmd файлы проиндексированы
- [ ] **Execution time**: architecture-documenter выполняется < 2 минут
- [ ] **Documentation freshness**: arch.md обновляется при структурных изменениях
- [ ] **User satisfaction**: Диссертант подтверждает полезность документации

## Phase Breakdown

### Phase 1: Создание INDEX.md (Quick Win)
**Dependencies**: None
**Duration**: 30 минут
**Complexity**: Low

#### Objectives
- Создать быстрый справочник всех файлов в репозитории
- Обеспечить возможность поиска файлов по категориям
- Дать краткое описание назначения каждого файла

#### Deliverables
- [ ] `INDEX.md` в корне репозитория
- [ ] Структурированный список файлов по категориям:
  - [ ] Основные документы (dissertation, autoref)
  - [ ] Главы (section1-4 + варианты)
  - [ ] Модульные части (parts/)
  - [ ] Скрипты (scripts/)
  - [ ] Конфигурации (CI/CD, metadata)
  - [ ] Документация (CLAUDE.md, AGENTS.md, codev/)
- [ ] Краткое описание (1-2 строки) для каждого файла
- [ ] Ссылки на файлы (кликабельные в GitHub/GitLab)

#### Implementation Details

**Структура INDEX.md:**
```markdown
# Индекс файлов репозитория диссертации

Последнее обновление: 2025-10-20

## Основные документы

| Файл | Описание | Статус |
|------|----------|--------|
| [dissertation.tex](dissertation.tex) | Основной файл диссертации | Канонический |
| [dissertation_.tex](dissertation_.tex) | Альтернативная версия диссертации | Альтернативный |
| [autoref.tex](autoref.tex) | Автореферат диссертации (26 страниц) | Канонический |
| [metadata.tex](metadata.tex) | Централизованные метаданные | Обязательный |
| ... | ... | ... |

## Главы диссертации

### Основные версии (канонические)
- [section1.tex](section1.tex) — Глава 1: Анализ моделей и методов
- [section2.tex](section2.tex) — Глава 2: Модель представления знаний
- [section3.tex](section3.tex) — Глава 3: Методы проектирования DSL
- [section4.tex](section4.tex) — Глава 4: Архитектура платформы

### Альтернативные версии
- [section1_.tex](section1_.tex) — Альтернативная версия Главы 1
- ...

### Для автореферата
- [section1q.tex](section1q.tex) — Глава 1 для автореферата (сокращённая)
- ...

## Модульные части (parts/)

### Глава 1
- [parts/section1/01-title-page.tex](parts/section1/01-title-page.tex) — Титульная страница
- [parts/section1/02-language-oriented.tex](parts/section1/02-language-oriented.tex) — ПОЯ + история DSL и ИИ
- ...

[продолжение по аналогии]
```

**Скрипт генерации (опционально):**
```bash
#!/bin/bash
# scripts/generate_index.sh
# Автоматическая генерация INDEX.md из структуры репозитория

find . -name "*.tex" -o -name "*.md" -o -name "*.sh" -o -name "*.cmd" | sort > /tmp/files.txt
# [дальнейшая обработка]
```

#### Acceptance Criteria
- [ ] INDEX.md содержит все .tex файлы в корне (40+)
- [ ] INDEX.md содержит все файлы в parts/ (26)
- [ ] INDEX.md содержит все скрипты в scripts/
- [ ] INDEX.md содержит документацию (CLAUDE.md, AGENTS.md, codev/)
- [ ] Каждый файл имеет краткое описание (1-2 строки)
- [ ] Ссылки кликабельны и ведут на правильные файлы
- [ ] Таблица читаема и хорошо отформатирована
- [ ] Определён статус: Канонический/Альтернативный/Устаревший

#### Test Plan
- **Manual Testing**:
  1. Открыть INDEX.md в GitHub/GitLab
  2. Проверить все ссылки (клик на каждую)
  3. Убедиться, что описания точны
  4. Проверить, что все известные файлы присутствуют

#### Rollback Strategy
- Удалить INDEX.md (файл не влияет на компиляцию)
- Восстановить из Git истории, если нужно

#### Risks
- **Risk**: Описания файлов могут быть неточными
  - **Mitigation**: Проверить описания по CLAUDE.md и самим файлам
- **Risk**: INDEX.md может быстро устареть при добавлении файлов
  - **Mitigation**: Добавить напоминание в CLAUDE.md обновлять INDEX.md

---

### Phase 2: Использование агента architecture-documenter
**Dependencies**: Phase 1 (опционально)
**Duration**: 15 минут (1-2 минуты выполнение агента + review)
**Complexity**: Medium

#### Objectives
- Автоматически сгенерировать arch.md через агента `architecture-documenter`
- Получить визуальные диаграммы структуры репозитория
- Обнаружить аномалии (дубликаты, битые ссылки)

#### Deliverables
- [ ] `arch.md` в корне репозитория (автогенерируемый)
- [ ] Визуальные диаграммы структуры директорий
- [ ] Список утилит и инструментов (scripts/)
- [ ] Граф зависимостей между файлами (кто кого включает)
- [ ] Идентифицированные проблемы (дубликаты, битые ссылки)

#### Implementation Details

**Вызов агента:**
```
Invoke architecture-documenter agent with:
- Target directory: /srv/disser
- Output file: arch.md
- Include: Directory structure, utilities, design patterns
- Analyze: LaTeX \input{} dependencies
```

**Ожидаемая структура arch.md** (по спецификации агента):
1. **Overview** — краткое описание проекта
2. **Directory Structure** — древовидная структура с описаниями
3. **Utilities and Tools** — скрипты в scripts/
4. **Design Patterns** — используемые паттерны (LaTeX includes, модульность)
5. **Key Components** — основные компоненты (dissertation.tex, parts/, codev/)
6. **Dependencies** — граф \input{} зависимостей
7. **Development Workflow** — workflow сборки и разработки

**Постобработка:**
- Review сгенерированного arch.md
- Исправить неточности (если агент ошибся)
- Добавить комментарии по архитектурным решениям

#### Acceptance Criteria
- [ ] arch.md создан и содержит все секции
- [ ] Directory structure полная (все директории описаны)
- [ ] Utilities перечислены (все скрипты в scripts/)
- [ ] Граф зависимостей корректен (проверить 2-3 include вручную)
- [ ] Проблемы идентифицированы (дубликаты chapters/ vs корень)
- [ ] Markdown форматирование корректно
- [ ] Файл читаем и понятен

#### Test Plan
- **Automated**: architecture-documenter имеет встроенную валидацию
- **Manual Testing**:
  1. Прочитать arch.md полностью
  2. Проверить 5-10 случайных путей файлов
  3. Проверить корректность графа зависимостей (выбрать 3 файла)
  4. Убедиться, что все директории первого уровня описаны

#### Rollback Strategy
- Удалить arch.md
- Агент не модифицирует другие файлы, только создаёт arch.md

#### Risks
- **Risk**: Агент может некорректно интерпретировать LaTeX \input{}
  - **Mitigation**: Проверить граф зависимостей вручную, исправить
- **Risk**: arch.md может быть слишком детализированным или наоборот
  - **Mitigation**: Можно переинвоцировать агента с другими параметрами
- **Risk**: Агент может не обнаружить все дубликаты
  - **Mitigation**: Дополнить вручную из спецификации 0001

---

### Phase 3: Определение канонических версий и очистка дубликатов
**Dependencies**: Phase 1, Phase 2
**Duration**: 1-2 часа
**Complexity**: High

#### Objectives
- Чётко определить, какая версия каждого файла является канонической
- Решить судьбу директории chapters/ (удалить, синхронизировать, или архивировать)
- Устранить дублирование контента

#### Deliverables
- [ ] Документ с маппингом канонических версий (таблица)
- [ ] Обновлённый CLAUDE.md с явным указанием канонических версий
- [ ] Решение по chapters/:
  - Option A: Удалить chapters/ (если устарела)
  - Option B: Синхронизировать chapters/ с корнем (если используется)
  - Option C: Переместить в copy/ как архив
- [ ] Обновлённый .gitignore (если chapters/ удаляется)
- [ ] Git commit с обоснованием изменений

#### Implementation Details

**Анализ текущего состояния:**
1. Сравнить файлы в корне vs chapters/:
   ```bash
   diff section1.tex chapters/section1.tex
   diff section2.tex chapters/section2.tex
   # и т.д. для всех глав
   ```

2. Определить, какая версия новее (по git log):
   ```bash
   git log --follow section1.tex | head -5
   git log --follow chapters/section1.tex | head -5
   ```

3. Проверить, есть ли ссылки на chapters/ в основных документах:
   ```bash
   grep -r "chapters/" *.tex
   ```

**Решение (предварительное, требует одобрения):**

Согласно CLAUDE.md:
> Главные файлы (`dissertation.tex`, `dissertation_.tex`, `autoref*.tex`) лежат в корне и подключают главы из корневых `sectionX*.tex`; зеркальные копии в `chapters/` поддерживайте синхронно до полной миграции.

**Рекомендуемое решение:**
- **Канонические версии**: файлы в **корне** (`section1.tex`, `section2.tex`, etc.)
- **chapters/**: архивировать в `copy/chapters-archive-2025-10-20/`
- **Причина**: основные документы ссылаются на корневые файлы, chapters/ не используется

**Таблица канонических версий** (добавить в CLAUDE.md):

| Тип файла | Каноническая версия | Альтернативная версия | Статус альтернативной |
|-----------|---------------------|------------------------|----------------------|
| Диссертация | `dissertation.tex` | `dissertation_.tex` | Поддерживается |
| Автореферат | `autoref.tex` | `autorefq.tex` | Поддерживается |
| Глава 1 | `section1.tex` | `section1_.tex`, `section_1.tex`, `section__1.tex` | Устарели? |
| Глава 1 (модули) | `parts/section1/*.tex` | — | Каноническая для подразделов |
| Глава 1 (автореферат) | `section1q.tex` | — | Специализированная |
| ... | ... | ... | ... |

**Действия:**
1. Создать `copy/chapters-archive-2025-10-20/`
2. Переместить `chapters/` → `copy/chapters-archive-2025-10-20/`
3. Обновить CLAUDE.md с таблицей канонических версий
4. Обновить INDEX.md с пометками статуса
5. Git commit с подробным сообщением

#### Acceptance Criteria
- [ ] Таблица канонических версий создана и добавлена в CLAUDE.md
- [ ] chapters/ перемещена в copy/ (или удалена, или синхронизирована)
- [ ] Основные документы (dissertation.tex, autoref.tex) компилируются без ошибок
- [ ] INDEX.md обновлён статусами (Канонический/Альтернативный/Архив)
- [ ] Git history сохранена (файлы перемещены через `git mv`, а не удалены)
- [ ] CLAUDE.md содержит ясное руководство "какой файл редактировать"

#### Test Plan
- **Compilation Test**:
  ```bash
  pdflatex -interaction=nonstopmode -output-directory=build dissertation.tex
  pdflatex -interaction=nonstopmode -output-directory=build autoref.tex
  # Проверить, что оба компилируются без ошибок
  ```
- **Manual Test**:
  1. Открыть dissertation.pdf — все главы на месте?
  2. Открыть autoref.pdf — корректно?
  3. Проверить INDEX.md — статусы точны?

#### Rollback Strategy
```bash
# Если что-то пошло не так:
git reset --hard HEAD~1  # Откатить коммит
git mv copy/chapters-archive-2025-10-20 chapters  # Вернуть chapters/
```

#### Risks
- **Risk**: Удаление chapters/ может сломать неизвестные зависимости
  - **Mitigation**: Сначала переместить в copy/, а не удалять; проверить компиляцию
- **Risk**: Неясно, какая версия section1_.tex vs section_1.tex актуальнее
  - **Mitigation**: Использовать `git log` и `diff`; спросить пользователя при неоднозначности
- **Risk**: Потеря важного контента из альтернативных версий
  - **Mitigation**: Ничего не удалять, только перемещать в copy/

---

### Phase 4: Обновление документации и автоматизация
**Dependencies**: Phase 3
**Duration**: 30 минут
**Complexity**: Medium

#### Objectives
- Обновить CLAUDE.md и AGENTS.md с новой структурой
- Добавить напоминания о поддержке документации
- (Опционально) Создать скрипт для автоматического обновления arch.md

#### Deliverables
- [ ] Обновлённый CLAUDE.md:
  - [ ] Таблица канонических версий
  - [ ] Ссылка на INDEX.md и arch.md
  - [ ] Напоминание обновлять документацию при структурных изменениях
- [ ] Обновлённый AGENTS.md:
  - [ ] Краткая ссылка на INDEX.md и arch.md
- [ ] (Опционально) Скрипт `scripts/update_docs.sh`:
  - Реинвоцирует architecture-documenter
  - Обновляет timestamp в INDEX.md
- [ ] (Опционально) Git hook pre-commit для проверки актуальности docs

#### Implementation Details

**Обновления в CLAUDE.md:**

```markdown
## Навигация по репозиторию

Для быстрой навигации используйте:
- **INDEX.md** — полный индекс всех файлов с описаниями
- **arch.md** — архитектурный обзор (автогенерируется agent ом architecture-documenter)
- **codev/specs/0001-*.md** — полная спецификация репозитория

## Канонические версии файлов

| Тип | Канонический файл | Назначение |
|-----|-------------------|------------|
| Диссертация | `dissertation.tex` | Основной документ для защиты |
| Автореферат | `autoref.tex` | Автореферат (26 страниц, ГОСТ) |
| Глава 1 | `section1.tex` | Включается в dissertation.tex |
| Глава 1 (модули) | `parts/section1/*.tex` | Подключаются в section1.tex |
| ... | ... | ... |

**Правило**: Всегда редактируйте канонический файл. Альтернативные версии (*_.tex) для экспериментов.

## Поддержка документации

При изменении структуры репозитория (добавление/удаление директорий, файлов):
1. Обновите INDEX.md вручную (добавьте новый файл в соответствующую категорию)
2. Реинвоцируйте architecture-documenter для обновления arch.md:
   ```
   "Update arch.md using architecture-documenter agent"
   ```
3. Обновите эту секцию CLAUDE.md, если изменились соглашения
```

**Скрипт update_docs.sh (опционально):**
```bash
#!/bin/bash
# scripts/update_docs.sh
# Обновление документации репозитория

echo "Updating documentation..."

# 1. Update timestamp in INDEX.md
sed -i "s/Последнее обновление: .*/Последнее обновление: $(date +%Y-%m-%d)/" INDEX.md

# 2. Remind to re-invoke architecture-documenter
echo "✓ INDEX.md timestamp updated"
echo "⚠️  Reminder: Re-invoke architecture-documenter to update arch.md"
echo "    Command: 'Update arch.md using architecture-documenter agent'"

# 3. List changes since last commit
echo ""
echo "Recent changes:"
git status --short

echo ""
echo "✓ Documentation update complete"
```

#### Acceptance Criteria
- [ ] CLAUDE.md содержит секцию "Навигация по репозиторию"
- [ ] CLAUDE.md содержит таблицу канонических версий
- [ ] CLAUDE.md содержит инструкции по поддержке документации
- [ ] AGENTS.md обновлён (опционально, краткая ссылка)
- [ ] Скрипт update_docs.sh создан и работает (опционально)
- [ ] Скрипт исполняем (`chmod +x scripts/update_docs.sh`)

#### Test Plan
- **Manual Test**:
  1. Прочитать обновлённый CLAUDE.md — ясны ли инструкции?
  2. Попробовать найти файл через INDEX.md — быстро?
  3. Запустить `./scripts/update_docs.sh` — работает?

#### Rollback Strategy
- Откатить изменения в CLAUDE.md через Git
- Удалить скрипт, если он создаёт проблемы

#### Risks
- **Risk**: Скрипт может не работать на Windows
  - **Mitigation**: Создать также update_docs.cmd для Windows (или отметить, что это Linux-only)
- **Risk**: Инструкции могут быть слишком сложными
  - **Mitigation**: Упростить, сделать чеклист

---

## Dependency Map

```
Phase 1 (INDEX.md)
    ↓
Phase 2 (arch.md via agent) ──┐
    ↓                         │
Phase 3 (Canonical versions)  │
    ↓                         │
Phase 4 (Update CLAUDE.md) ←──┘
```

**Критический путь**: Phase 1 → Phase 3 → Phase 4
**Параллельно возможно**: Phase 2 может выполняться независимо от Phase 1

## Resource Requirements

### Development Resources
- **Engineers**: 1 (Claude или диссертант)
- **Expertise**:
  - Bash scripting (для update_docs.sh)
  - Markdown (для INDEX.md, CLAUDE.md)
  - LaTeX (для понимания \input{} зависимостей)
- **Environment**:
  - Claude Code (для вызова architecture-documenter)
  - Git (для перемещения файлов с историей)
  - Bash (для скриптов)

### Infrastructure
- **No infrastructure changes required**
- **Tools needed**:
  - `find`, `grep`, `diff` (уже доступны)
  - Git (уже настроен)
  - Claude Code agents (уже установлены)

## Integration Points

### External Systems
- **architecture-documenter agent**:
  - **Integration Type**: API call через Claude Code
  - **Phase**: Phase 2
  - **Fallback**: Создать arch.md вручную, если агент недоступен

### Internal Systems
- **CLAUDE.md**: Обновляется в Phase 4
- **INDEX.md**: Создаётся в Phase 1, обновляется в Phase 3
- **Git**: Используется во всех фазах для коммитов

## Risk Analysis

### Technical Risks

| Risk | Probability | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|
| architecture-documenter генерирует некорректный arch.md | Medium | Low | Проверить вручную, исправить неточности | Claude |
| Удаление chapters/ ломает компиляцию | Low | High | Сначала переместить в copy/, проверить компиляцию | Claude |
| Потеря контента при очистке дубликатов | Low | Medium | Ничего не удалять, только перемещать в copy/ | Claude |
| INDEX.md быстро устаревает | High | Low | Добавить напоминание в CLAUDE.md, создать update_docs.sh | Диссертант |

### Schedule Risks

| Risk | Probability | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|
| Phase 3 занимает больше времени из-за неопределённости | Medium | Low | Разрешить пользователю принимать решения по неоднозначностям | Claude |
| Ожидание одобрения между фазами | Medium | Medium | Чётко сформулировать вопросы, требующие одобрения | Claude |

## Validation Checkpoints

### After Phase 1 (INDEX.md created)
- **Validate**:
  - INDEX.md содержит все известные файлы
  - Ссылки кликабельны
  - Описания точны
- **Approval**: Пользователь подтверждает корректность INDEX.md

### After Phase 2 (arch.md generated)
- **Validate**:
  - arch.md читаем и понятен
  - Граф зависимостей корректен (проверить 3-5 include)
  - Проблемы идентифицированы (дубликаты)
- **Approval**: Пользователь подтверждает качество arch.md

### After Phase 3 (Canonical versions defined)
- **Validate**:
  - Таблица канонических версий ясна
  - Основные документы компилируются
  - chapters/ обработана согласно решению
- **Approval**: Пользователь одобряет изменения структуры

### After Phase 4 (Documentation updated)
- **Validate**:
  - CLAUDE.md содержит все обновления
  - Скрипт update_docs.sh работает (если создан)
  - Документация comprehensive и актуальна
- **Approval**: Пользователь подтверждает завершение плана

## Monitoring and Observability

### Metrics to Track
- **Documentation coverage**: Процент файлов, описанных в INDEX.md (цель: 100%)
- **arch.md freshness**: Дата последнего обновления arch.md (не старше 1 месяца)
- **Compilation success**: dissertation.tex и autoref.tex компилируются без ошибок
- **User queries**: Частота вопросов "где находится X?" (должна снизиться)

### Logging Requirements
- **Git commits**: Каждая фаза — один коммит с подробным сообщением
- **Change log**: Обновлять CLAUDE.md с датами изменений структуры

### Alerting
- **Manual alert**: Если добавлен новый файл, напомнить обновить INDEX.md
- **CI alert** (будущее): Если структура изменилась, но INDEX.md не обновлён за > 7 дней

## Documentation Updates Required

- [x] Спецификация 0001 создана ✅
- [ ] INDEX.md создан (Phase 1)
- [ ] arch.md создан (Phase 2)
- [ ] CLAUDE.md обновлён:
  - [ ] Таблица канонических версий
  - [ ] Инструкции по навигации
  - [ ] Инструкции по поддержке документации
- [ ] AGENTS.md обновлён (опционально, краткая ссылка)

## Post-Implementation Tasks

- [ ] **Validation**: Попросить пользователя попробовать найти файл через INDEX.md
- [ ] **User feedback**: Спросить, помогла ли документация
- [ ] **Continuous improvement**: Если INDEX.md устарел, обновить
- [ ] **Share with team**: Если есть соавторы, поделиться INDEX.md и arch.md
- [ ] **Create review**: Создать 0001-dissertation-repository-documentation-review.md

## Self-Review (SPIDER-SOLO Protocol)

### Completeness Check
- [x] **Executive Summary** — выбран подход, обоснован
- [x] **Success Metrics** — скопированы из spec + добавлены implementation-specific
- [x] **Phase Breakdown** — 4 фазы с полной детализацией
- [x] **Dependencies** — чётко указаны для каждой фазы
- [x] **Risks** — идентифицированы и mitigated
- [x] **Validation Checkpoints** — определены для каждой фазы

### Feasibility Check
- [x] **Phase 1 (INDEX.md)** — очень feasible, простой Markdown
- [x] **Phase 2 (arch.md)** — feasible, агент уже установлен
- [x] **Phase 3 (Canonical versions)** — требует решений пользователя, но feasible
- [x] **Phase 4 (Update docs)** — straightforward обновления

### Clarity Check
- [x] **Deliverables** — конкретные, измеримые
- [x] **Acceptance Criteria** — чёткие, testable
- [x] **Implementation Details** — достаточно подробно для реализации

### Consistency Check
- [x] **Соответствие спецификации** — реализует Approach 3 (гибридный)
- [x] **Соответствие Codev** — следует структуре плана SPIDER-SOLO
- [x] **Соответствие IDE циклу** — каждая фаза может следовать Implement → Defend → Evaluate

### Gaps Identified
1. ⚠️ **Не определена точная структура INDEX.md** — нужен mock-up?
   - **Mitigation**: Добавлен пример структуры в Phase 1
2. ⚠️ **Неясно, как обрабатывать section1_.tex vs section_1.tex** — какая версия актуальнее?
   - **Mitigation**: Добавлено использование `git log` и `diff`; спросить пользователя
3. ⚠️ **Скрипт update_docs.sh может быть избыточным**
   - **Mitigation**: Отмечен как опциональный

### Recommendations
1. **Начать с Phase 1** — quick win, даст немедленную пользу
2. **Запросить одобрение после Phase 1** — убедиться, что INDEX.md полезен
3. **Быть гибким в Phase 3** — пользователь может иметь предпочтения по chapters/
4. **Документировать решения** — каждое неоднозначное решение (какую версию выбрать) документировать в review

## Approval

- [ ] **Self-Review Complete** — проведён выше ✅
- [ ] **User Approval** — требуется одобрение плана пользователем
- [ ] **Ready for Implementation** — после одобрения начать Phase 1

## Change Log

| Date | Change | Reason | Author |
|------|--------|--------|--------|
| 2025-10-20 | Plan created | User approved spec 0001 | Claude (Anthropic) |
| — | — | — | — |

## Notes

### Приоритеты выполнения

**Must-have** (обязательно):
- ✅ Phase 1 (INDEX.md) — quick win, немедленная польза
- ✅ Phase 3 (Canonical versions) — решает ключевую проблему дублирования

**Should-have** (желательно):
- Phase 2 (arch.md) — очень полезно, но INDEX.md уже даёт навигацию
- Phase 4 (Update docs) — улучшает поддерживаемость

**Could-have** (опционально):
- Скрипт update_docs.sh
- Git hook pre-commit

### Гибкость плана

План спроектирован с учётом гибкости:
- Фазы могут выполняться по отдельности
- Можно пропустить Phase 2, если агент недоступен (создать arch.md вручную позже)
- Phase 4 можно упростить (только обновить CLAUDE.md без скрипта)

### Следующие шаги после плана

1. ⏳ **User approval of plan** — пользователь одобряет план
2. ⏳ **Phase 1 Implementation** — создать INDEX.md
3. ⏳ **Phase 1 Validation** — проверить INDEX.md, получить feedback
4. ⏳ **Phase 2-4 Implementation** — выполнить остальные фазы
5. ⏳ **Review creation** — создать 0001-review.md с lessons learned

### Оценка времени

**Оптимистичная** (всё идёт гладко):
- Phase 1: 30 минут
- Phase 2: 15 минут
- Phase 3: 1 час
- Phase 4: 30 минут
- **Total**: ~2.5 часа

**Реалистичная** (с обсуждениями и проверками):
- Phase 1: 45 минут
- Phase 2: 30 минут (включая review arch.md)
- Phase 3: 2 часа (обсуждения, решения, тестирование)
- Phase 4: 45 минут
- **Total**: ~4 часа

**Пессимистичная** (много неопределённости, переделки):
- Phase 1-4: 6-8 часов

**Рекомендация**: Разбить на сессии, делать по 1-2 фазы за раз.

---

**Контекст управляет разработкой.**

*План создан согласно протоколу SPIDER-SOLO методологии Codev.*

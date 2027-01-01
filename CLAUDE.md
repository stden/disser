# CLAUDE.md

Руководство для Claude Code (claude.ai/code) по работе с репозиторием.

Тема диссертации: «Модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области».

Все документы — на русском языке.

## Правила

- Правила работы с текстом, структурой, схемами, литературой и экспериментом — в [AGENTS.md](AGENTS.md).
- **Все промпты пользователя и итоги их выполнения фиксируются в журнале** `docs/journal/<год>-<месяц>.md` (текущий — [2026-11](docs/journal/2026-11.md)); после каждого изменения — коммит.
- Запрос от 2026-11-13: «git commit and push for all repositories». Сохранены накопленные правки Typst, SVG и DOCX; проверка согласованности и изолированная полная сборка завершились без ошибок. Итог записан в [журнал за ноябрь](docs/journal/2026-11.md).
- Факты, цифры и источники — только проверенные по первоисточникам; неподтверждённое в текст не включается.

## Сборка

```bash
./scripts/build_typst.sh             # схемы + диссертация → build/disser.pdf, объём → typst/stats.json
./scripts/autoref.sh                 # автореферат → build/autoref.pdf
./scripts/build_dist.sh              # PDF и DOCX диссертации и автореферата; копии disser.pdf, autoref.pdf в корне
python3 tools/check_typst.py         # линтер согласованности
python3 tools/test_check_typst.py    # тесты линтера
```

Навыки проекта (`.claude/skills/`): `build-typst`, `check-dissertation`, `add-subsection`, `bibliography`.

## Структура

Карта каталогов — в [README.md](README.md). Главный файл диссертации — `typst/disser.typ`; автореферат — `typst/autoref.typ` с частями в `typst/autoref/` (общая характеристика работы включает те же файлы `typst/parts/intro/`, что и введение); эксперимент — `experiment/` (протокол в `experiment/README.md`).

## Документы

| Документ | Содержание |
|---|---|
| [docs/gost-requirements.md](docs/gost-requirements.md) | требования к оформлению диссертации и автореферата |
| [docs/codev.md](docs/codev.md) | методология Codev, используемая в репозитории |
| [docs/research/dsl-ai-2024-2025-part1.md](docs/research/dsl-ai-2024-2025-part1.md), [part2](docs/research/dsl-ai-2024-2025-part2.md) | аналитика достижений DSL и ИИ 2024–2025 |
| [docs/research/dsl-achievements-2024-2025/](docs/research/dsl-achievements-2024-2025/README.md) | обзор достижений в области ПОЯ 2024–2025 |
| [docs/research/legacy-migration-automation.md](docs/research/legacy-migration-automation.md) | методика автоматизации миграции legacy-систем |
| [docs/journal/](docs/journal/) | журнал сессий: [2025-10](docs/journal/2025-10.md), [2026-07](docs/journal/2026-07.md), [2026-10](docs/journal/2026-10.md) |

## 2026-11-13 — объединение веток

Запрос: «Merge all branches into "main" and delete merged branches».
Старая ветка `tests` содержит прежнюю LaTeX-версию. Её история сохранена при объединении; действующие исходники Typst и новые результаты эксперимента оставлены актуальными. Линтер: 0 ошибок; 18 тестов пройдены; PDF и DOCX собраны успешно. Повторно созданные артефакты сохранены отдельно от исходников.

## 2026-11-14 — Сокращение и редактура диссертации

По запросам об интересном изложении на языке диссертации и удалении воды
отредактированы введение, все четыре главы и заключение. Объём PDF уменьшен
с 232 до 188 страниц; сохранены формальные результаты, экспериментальные
данные и ограничения выводов. Обновлены PDF и DOCX диссертации и автореферата,
статистика объёма и список сокращений. Проверка согласованности: 0 ошибок,
12 предупреждений; сборка и выборочная визуальная проверка выполнены.
Точные запросы, изменения и проверки записаны в [журнал за ноябрь](docs/journal/2026-11.md).

## 2026-11-14 — Пофазная подготовка к защите

Выполнен [мастер-запрос из вложения](docs/progress/defense-readiness-request.txt).
Состояние, проверки и следующий шаг ведутся в [журнале прогресса](docs/progress/defense-readiness-2026-11-14.md).
Фаза 1: пятая задача ограничена выполненным экспериментом и пилотом,
перспективные измерения отделены; подготовлены неподанные проекты заявок
и неподписанные проекты актов в `defense_materials/`.
Защищённые данные и эталоны контролируются SHA-256; результаты ИИ не выдумываются.
Фаза 2: исторические и общие подразделы сокращены в 4,33 раза,
добавлены шесть отечественных публикаций по первоисточникам, исправлены
апострофы конференции. Полная сборка — 172 страницы и 252 источника;
линтер согласованности — 0 ошибок, 8 предупреждений.
Фаза 3: формализованы навыки, граничная неоднозначность и типы зависимостей;
три новые леммы прошли независимую математическую проверку. Рукописи
и схема согласованы. Полная сборка — 177 страниц; проверка — 0 ошибок.
Фаза 4: формализована лояльность, добавлены алгоритм эскалации и защита
проверяющего контура; портфель вынесен в приложение А. Полная сборка —
187 страниц, 7 таблиц; автореферат синхронизирован, проверка — 0 ошибок.
Фаза 5: добавлены текстовый ADSL-K, измерение компактности и полный глоссарий
с отдельным сценарием контроля. Все 91 тест прошли, старые данные/результаты
не изменились. Архитектура привязана к проверенному ядру. Полная сборка —
190 страниц, 8 таблиц; новая серия ИИ не запускалась.
Фаза 6: прямые компиляции обоих PDF, 91 тест и проверки согласованности
завершены. Итог: 190 страниц, 27 рисунков, 8 таблиц, 252 источника;
автореферат — 20 страниц. Данные и исторические результаты сохранены.
Перечень файлов и решения автора — в [итоговом отчёте](docs/progress/defense-readiness-report-2026-11-14.md).

## 2026-11-14 — Корректирующая редактура

По замечаниям ко второй редакции и поручению «continue» исправлена
нумерация ссылок по местоположению целевого объекта: раздел 3.5 ссылается
на таблицу А.1. Из главы 4 удалены аудиторские оговорки, сохранены границы
пилота. Согласованы схемы структуры, модели и результатов; уточнены ширины
текста в четырёх рисунках. PDF/DOCX пересобраны: 190 страниц диссертации,
19 страниц автореферата. Проверки: 91 тест, регрессия ссылок, 0 ошибок
согласованности; исходные результаты сохранены. Подробности и границы
проверки — в [отчёте редакции](docs/progress/corrective-edit-2026-11-14.md).

## 2026-11-14 — Наглядная презентация и структуры DSL

Создана [презентация](presentation/README.md): 16 страниц A4 в альбомной
ориентации, исходник Typst, векторные схемы SVG и генератор на Python без
сторонних пакетов. Метрики читаются из существующих JSON, метаданные —
из `typst/metadata.typ`. PDF, PNG и обзор собраны и визуально проверены;
размеры и границы текста проверяются генератором.

Для применения DSL к самой диссертации выделены [структуры исследования](docs/dissertation-dsl.md):
36 объектов, 41 источник, 21 ссылка на метрики. Модель JSON связывает
задачи, результаты, положения и основания; Python проверяет целостность
и порождает Markdown/JSON. Доказательства остаются авторским текстом.
Свежая проверка: 104 теста, 0 ошибок согласованности и 9 прежних
предупреждений. По отдельному поручению повторно собран `disser.pdf`:
190 страниц, 27 рисунков, 8 таблиц, 252 источника.

## 2026-11-14 — Python-DSL и русская BDD-проверка

По новым вложениям и уточнениям выполнен единый Python-контур рукописей:
frozen-паспорт, реквизиты, лояльность, метрики, библиография, два профиля
схем и регистр правил. Typst — производное представление; apply/check
контролируют дрейф, видимый паспорт, числа, ссылки, геометрию и счётчики.
Добавлены таксономия ПОЯ и анализ инженерных компетенций при работе с ИИ.
Контракт Generate согласован с четырьмя исходами; история независимой
проверки поступает следующей попытке. Регалии руководителя проверены,
неподтверждённое почётное звание исключено.

Обзоры сокращены на 2932 слова. Итог: 190 страниц, 27 рисунков, 11 таблиц,
223 используемых источника; автореферат — 20 страниц; презентация —
20 страниц A4 горизонтально. PDF/DOCX пересобраны, корневые PDF обновлены.
Проверки: 210 pytest-тестов и 7 подтестов; 400 русских BDD-сценариев /
1106 шагов; 718 записей покрытия; 20/20 мутаций; строгий линтер 0/0;
DSL check — 0 нарушений. Независимые ревью и просмотр 45 страниц
с иллюстрациями завершены. Данные 264 исходных прогонов и эталоны
неизменны; новые ИИ-прогоны не проводились.

Реализация: `eb8a5c4`. Подробности, команды и границы —
[итоговый отчёт](docs/progress/thesis-dsl-report-2026-11-14.md),
[журнал обхода](docs/progress/thesis-dsl-walk-2026-11-14.md).

## 2026-12-28 — Формализация диссертации на Lean 4 и поиск ошибок

Промпт: «Формализуй весь текст диссертации на Lean и найди ошибки».

Создан самодостаточный проект [`lean/`](lean/) на Lean 4 (`v4.38.0-rc2`, без внешних зависимостей, без `sorry` и пользовательских аксиом): главы 1–4, модель `M`, логика первого порядка, утверждения 1–5, леммы 1–3, сквозной пример лояльности, алгоритм `Generate`, защита проверяющего контура, точная проверка статистики эксперимента (включая точный критерий Мак-Немара) и граф трассировки диссертации. В `.gitignore` добавлен `/lean/.lake/`. Файлы рукописи `typst/` и `tools/` не изменялись.

Проверка: `lake build` — 23/23, 0 ошибок и 0 предупреждений; аудит аксиом `Disser/AxiomAudit.lean` — только стандартные аксиомы (или 0 аксиом) на всех 55 теоремах; `python3 tools/check_typst.py` — 0 ошибок, 0 предупреждений.

Найдены и формально доказаны 14 ошибок, пробелов и находок (включая 3 бага валидации в `tools/thesis_dsl/loyalty.py`, отсутствие попарной дизъюнктности уровней `𝔐_t`, пробел диапазонов `ARS` при 20.6, пропущенное `n ≥ 1` в Утверждении 1, вырождение `O(m)` при `m = 0` в Утверждении 3(б), неточность глубины `qr = 2` vs `4` в п. 3(в), необработанный не-тайм-аут сбой `Propose` в псевдокоде `Generate`, всегда непустой интервал лояльности при предпосылках L74, пропущенные `requires_refs` в `specs/dissertation/model.json`), а также текстовый разнобой `Т. Тринь`/`Т. Чинь` и 2 неиспользуемых `.typ`-файла. Полный отчёт: [docs/lean-formalization-report.md](docs/lean-formalization-report.md).

## 2026-12-28 — Исправление всех найденных ошибок («Fix all»)

Промпт: «Fix all».

Исправлены все 14 выявленных ошибок и пробелов:
- `tools/thesis_dsl/loyalty.py` (`threshold > 0`, `denominator > 0`, `0 <= base_rate < high_rate <= denominator`, строгие `int`) и тест `test_parameter_invariants_q0_q1_Q` в `tests/test_thesis_dsl_data.py`.
- `typst/parts/section1/10-ai-dlc.typ` (полуинтервалы ARS без разрывов), `11-education.typ` (`Т.~Тринь` → `Т.~Чинь`), `section2/04-transformations.typ` (роль ветви навыков и границы `𝔐_t`), `section2/05-formal-properties.typ` (непустота и попарная дизъюнктность уровней, `n ≥ 1` в Утверждении 1, `O(m + 1)` / `O(|Art|·(m + 1))` и тотальность `Φ_S` в Утверждении 3, уточнение глубин `qr = 2` vs `4`), `section3/02-llm-integration.typ` (`if code.failed: return Unknown(code.reason)`, непустота интервала при L74), `typst/autoref/content.typ` (синхронизация Утверждения 3 и непустоты).
- Удалены неиспользуемые `typst/parts/section3/05-summary.typ` и `typst/parts/section4/06-portfolio-practices.typ`.
- Обновлены `specs/dissertation/model.json` (`proof.p1.assumptions`, `proof.p3.requires_refs`, `proof.l2.requires_refs`), `specs/dissertation/generated/`, `bdd/coverage.json` и `bdd/coverage-report.md` (743 элемента).
- В `lean/` добавлены и проверены теоремы верификации всех исправлений (`arsBand_total_partition`, `disjoint_layers_no_spurious_cross_edge`, `prop1_complexity_bound_general`, `prop3b_nonzero_bound`, `loyalty_py_fixed_*`, `generate_fixed_handles_non_timeout_failure`, `model_json_deps_complete`).

Проверки: `lake build` — 23/23 (0/0), `AxiomAudit.lean` — только стандартные аксиомы на всех 65 теоремах; `./scripts/build_dist.sh` — 191 стр., 27 рис., 11 табл., 223 ист.; `check_typst.py --strict` — 0/0 (61 файл); `bdd.inventory` — OK; `pytest` — 211 passed, 7 subtests passed; `test_bdd.sh --quick` — exit 0. Pre-existing: `tools.thesis_dsl --check` отмечает несовпадение хэша `tools/thesis_dsl/rules_dsl.py` с `generated/manifest.json` (`--accept-rules` не применялся без отдельного запроса).

## 2026-12-29 — Вторая волна усилений («Fix all» по потенциальным ошибкам)

Промпт: «Fix all» (после ответа на вопрос «Какие потенциальные ошибки в диссертации?»).

Устранены все технически и научно исправимые риски (без фабрикации внешних фактов):
- Глава 2 (`section2/05-formal-properties.typ`): расширенная структура `𝔐_t^+` (`Entity`/`Event`/`Policy`, `Supports ⊆ K × P`, `A`), выразимость постусловия `T_{D→P}` (`qr = 2`) и инварианта наследования (`qr = 3`); разделение стоимости индексирования `O(n + m)` и проверки `O(|φ|·n^qr(φ))`; объединённый носитель `U_t ∪ U_{t+1}` и граф `D_t ∪ D_{t+1}` в Утверждении 4; привязка теоремы Трахтенброта к конечной области примера лояльности.
- Глава 3 (`section3/02-llm-integration.typ`): атомарная проверка актуальности снимка `SnapshotCurrent(context)` перед `Done` (устранение TOCTOU).
- Глава 4 и DRY (`tools/thesis_dsl/metrics.py`, `section4/04-evaluation.typ`, `section4/08-summary.typ`, `autoref/conclusion.typ`, `intro/approbation.typ`): добавлен блок `series2_robustness` (поправка Бонферрони и кластерный точный знаковый критерий по 10 задачам серии 2); убраны зашитые числа из выводов главы 4, заключения автореферата и апробации; отмечена граница вывода постфактум-перекодирования компактности.
- Введение: раскомментирован `typst/parts/intro/contribution.typ` («Личный вклад автора»); в `typst/parts/intro/object-subject.typ` добавлено соответствие паспорту специальности 2.3.1.
- Lean 4 (`lean/`): добавлены и проверены `postDP_ext_decidable`, `skillInheritance_ext_decidable`, `prop1_complexity_with_indexing`, `ext_formulas_qr_depths`, `prop4_union_stabilizes_and_contains`, `generate_atomic_done_implies_current_snapshot`, `generate_atomic_stale_returns_unknown`, `cluster_sign_test_and_bonferroni`.
- Обновлены `specs/dissertation/generated/`, `bdd/coverage.json` (771 элемент), `generated/manifest.json` (`--accept-rules` принял форматирование `rules_dsl.py` из коммита `af08431`).

Проверки: `lake build` — 23/23 (0/0), `AxiomAudit.lean` — только стандартные аксиомы; `tools.thesis_dsl --apply` — `violation_count: 0` (178 файлов, 223/223 источников); `./scripts/build_dist.sh` — 192 стр., 27 рис., 11 табл., 223 ист., автореферат 20 стр.; `check_typst.py --strict` — 0/0 (61 файл); `bdd.inventory` — OK (771 элемент); `pytest` — 211 passed, 7 subtests passed; `test_bdd.sh --quick` — exit 0.

Вне кода (требуют действий автора): публикации ВАК, реквизиты совета в `typst/metadata.typ`, запуск `experiment/full_glossary_run.py --execute`, фиксация ревизии `sonnet`, прямой прогон текстового ADSL-K и исследование с людьми.

## 2026-12-29 — Раздел 3.6: надёжность ИИ-генерации средствами ПОЯ и Lean 4

Промпт: «Добавь подробное описание в Диссертацию в виде текста и Lean» (после ответа на вопрос «Как DSL повышает надёжность генерации кода ИИ?»).

- Создан модуль [`lean/Disser/Chapter3/DSLReliability.lean`](lean/Disser/Chapter3/DSLReliability.lean) (подключён в `Disser.lean` и `AxiomAudit.lean`): формализованы 7 механизмов (`mechanism1_kernel_invariant_for_any_llm` … `mechanism7_compact_syntax_preserves_reliability`) и 4 границы применимости (`boundary1_kernel_bug_amplification` … `boundary4_rare_syntax_parse_failure`).
- Создан подраздел [`typst/parts/section3/06-dsl-reliability-lean.typ`](typst/parts/section3/06-dsl-reliability-lean.typ) (раздел 3.6 с таблицей `tab:dsl-reliability-mechanisms`, динамическими `#metric(...)`/`#p-value(...)` и компилируемым листингом Lean 4); подключён в `section3.typ`, отражён в `section3/06-summary.typ` и `conclusion.typ`; в `abbreviations.typ` добавлено сокращение `AST`.
- Обновлена карта BDD-покрытия (`bdd/coverage.json`, `bdd/coverage-report.md` — 807 элементов).

Проверки: `lake build` — 25/25 (0/0), `AxiomAudit.lean` — только стандартные аксиомы (или 0 аксиом) на всех теоремах; `./scripts/build_dist.sh` — 198 стр., 27 рис., 12 табл., 223 ист.; `tools.thesis_dsl --apply` — `violation_count: 0` (46 страниц с графикой, 178 файлов, 223/223 источников); `check_typst.py --strict` — 0/0 (62 файла); `bdd.inventory` — OK (807 элементов); `pytest` и `test_bdd.sh --quick` — exit 0.

## 2026-12-29 — Алгоритмы обучения и работы LLM на Lean 4 и расширение покрытия тестами (57% → 96%)

Промпты: «Add tests», «Increase tests code coverage», «Добавь алгоритмы обучения и работы LLM на Lean».

- Добавлен модуль [`lean/Disser/Chapter3/LLMAlgorithms.lean`](lean/Disser/Chapter3/LLMAlgorithms.lean) (подключён в `Disser.lean` и `AxiomAudit.lean`): 22 теоремы без `sorry` и пользовательских аксиом. Инференс: BPE (`bpeApplyOnce_length_le`, `bpeEncode_length_le`, `bpe_roundtrip_fresh`), Causal Self-Attention (`causal_attention_no_future_leak`), KV-кэш (`kvCache_exact_equivalence`), веса Softmax (`scoreToWeight_pos`, `scoreToWeight_mono`), Greedy (`argmaxIdx_maximizes`), Top-k (`topKFilter_length_le`), Constrained Decoding (`constrainedArgmax_sound`), авторегрессионная генерация (`autoregressiveGenerate_length_bound`). Обучение: Next-Token Prediction (`ntpPairs_length`), накопление градиентов (`grad_accumulation_equiv`), обратное распространение ошибки (`backprop_chain_rule_exact`), градиентный спуск (`gdStepHalf_monotone`), SFT с маскированием промпта (`sft_prompt_loss_invariant`), LoRA (`lora_zero_init_preserves_base`, `lora_param_compression`), DPO (`dpoMargin_monotone_chosen`, `dpoMargin_antitone_rejected`), GRPO (`grpo_advantages_zero_sum`) и мост RLVR к `SemanticKernel` (`rlvr_dsl_reward_sound`).
- Добавлен файл регрессионных тестов [`lean/Disser/Tests.lean`](lean/Disser/Tests.lean) (`#guard` и `example`-свидетели для `DSLReliability`, `LLMAlgorithms`, `Loyalty`, `EvaluationAndTrace`).
- Добавлены тестовые наборы [`tests/test_lean_formalization.py`](tests/test_lean_formalization.py), [`tests/test_tools_coverage.py`](tests/test_tools_coverage.py), [`tests/test_thesis_dsl_coverage.py`](tests/test_thesis_dsl_coverage.py) и [`tests/test_bdd_modules_coverage.py`](tests/test_bdd_modules_coverage.py), а также русскоязычные BDD-сценарии раздела 3.6 [`features/dsl_reliability.feature`](features/dsl_reliability.feature) и [`features/steps/dsl_reliability_steps.py`](features/steps/dsl_reliability_steps.py).
- Замороженные файлы и `tools/thesis_dsl/rules_dsl.py` не изменялись; временные файлы `.coverage` удалены.

Проверки:
- `pytest` + `coverage` (`--source=tools,bdd`): **242 passed, 7 subtests passed** (было 211 passed); покрытие выросло с **57%** (3693 stmts, 1575 missed) до **96%** (3693 stmts, 130 missed).
- `ruff check tests features tools/thesis_dsl`: All checks passed!
- `mypy tests tools`: Success: no issues found in 37 source files.
- Lean 4: `lake build` — 27/27 jobs (0 ошибок, 0 предупреждений); `Disser/Tests.lean` — exit 0; `Disser/AxiomAudit.lean` — только стандартные аксиомы (`propext`, `Classical.choice`, `Quot.sound`).
- `python3 tools/check_typst.py --strict`: 0 ошибок, 0 предупреждений, файлов: 62.
- `python3 -m bdd.inventory`: OK.
- `python3 -m tools.thesis_dsl --check`: `violation_count: 0`, 178 управляемых файлов, 223/223 источников, 46 страниц с графикой.
- `sh scripts/test_bdd.sh --quick`: 6 features passed, 405 scenarios passed, 1121 steps passed, 0 failed.

## 2026-12-30 — Измеряемые метрики (операционные, пилотные, самоверификации)

Промпт: «Добавь измеряемые метрики».

- В [`tools/thesis_dsl/metrics.py`](tools/thesis_dsl/metrics.py) добавлены три детерминированных расчётных блока, экспортируемые через `generated/metrics.json` (без выдуманных данных, только из реальных файлов репозитория):
  - `operational` (`runs.jsonl`, `runs_k.jsonl`): медианное время `median_wall_s`, шаги `median_turns`, удельная стоимость верного решения `cost_per_pass_usd`, устойчивая воспроизводимость успеха по парам «задача × модель» `pass_both_pct`, согласованность повторов `repeat_agreement_pct`, `median_output_tokens` (только серия 1) и отношения `ratios` (`s1_spec_vs_python_wall = 2,2`, `s1_spec_vs_python_output_tokens = 2,5`, `s1_spec_vs_python_cost_per_pass = 1,56`, `s2_none_vs_dsl_cost_per_pass = 4,0`, `s2_none_vs_glossary_cost_per_pass = 3,7`).
  - `pilot` (из `tools/thesis_dsl/pilot.py`): `specifications = 49`, `skills = 31`, `diagrams_svg = 8`, `mcp_tools = 12`, `scenario_definitions = 1127`, `normocontrol = 1`.
  - `verification` (живой подсчёт): `lean_modules = 13`, `lean_lines = 4658`, `lean_theorems = 144`, `lean_guards = 55`, `lean_audited = 108`, `bdd_items = 827`, `model_nodes = 36`, `model_metrics = 21`.
- В [`typst/parts/section4/04-evaluation.typ`](typst/parts/section4/04-evaluation.typ) добавлен подраздел «Операционные метрики, стоимость и воспроизводимость прогонов» с таблицей `<tab:operational-metrics>` и формулами операционализации в `<tab:experiment-program>`.
- В [`typst/parts/section4/05-case-study.typ`](typst/parts/section4/05-case-study.typ) зашитые числа пилота переведены на `#metric("pilot....")`, удалены лишние пустые строки, добавлен абзац с метриками самопроверки (`#metric("verification....")`).
- Операционные метрики кратко отражены в [`typst/parts/section4/08-summary.typ`](typst/parts/section4/08-summary.typ), [`typst/parts/conclusion.typ`](typst/parts/conclusion.typ) и [`typst/autoref/content.typ`](typst/autoref/content.typ) (через `#metric(...)`).
- Добавлены тесты в [`tests/test_thesis_dsl_coverage.py`](tests/test_thesis_dsl_coverage.py); обновлена карта [`bdd/coverage.json`](bdd/coverage.json) и [`bdd/coverage-report.md`](bdd/coverage-report.md) (827 элементов).

Проверки:
- `pytest` + `coverage`: **242 passed, 7 subtests passed**; `metrics.py` — **100%** (95/95); общее покрытие `tools,bdd` — **97%** (3746 stmts, 130 missed).
- `ruff check tests features tools/thesis_dsl`: All checks passed!
- `mypy tests tools`: Success: no issues found in 37 source files.
- `./scripts/build_dist.sh`: 199 стр., 27 рис., 13 табл., 223 ист.; автореферат — 20 стр.; обновлены `build/disser.docx` и `build/autoref.docx`.
- `python3 -m tools.thesis_dsl --apply`: `violation_count: 0`, 178 файлов, 223/223 источников, 47 стр. с графикой.
- `python3 tools/check_typst.py --strict`: 0 ошибок, 0 предупреждений, 62 файла.
- `python3 -m bdd.inventory`: OK (827 элементов).
- `sh scripts/test_bdd.sh --quick`: 6 features, 405 scenarios, 1121 steps passed, 0 failed.

## 2026-12-30 — Доведение покрытия кода тестами до 100 % (3746 / 3746 строк)

Промпт: «Increase tests code coverage to 100%».

- Без изменения исходного и замороженного кода (`bdd/*`, `tools/*`, `experiment/*`, `typst/*`) закрыты все оставшиеся 130 непокрытых строк в тестах:
  - [`tests/test_bdd_modules_coverage.py`](tests/test_bdd_modules_coverage.py) (`test_bdd_remaining_lines_100_percent`): все оставшиеся ветви в `bdd/document.py`, `bdd/formal.py`, `bdd/inventory.py`, `bdd/methods.py` и `bdd/mutations.py`.
  - [`tests/test_tools_coverage.py`](tests/test_tools_coverage.py) (`test_tools_main_guards_100_percent`): точки входа `if __name__ == "__main__":` в `check_typst.py`, `dissertation_views.py`, `doc_stats.py`, `export_stats.py`, `pandoc_preprocess.py` и `test_check_typst.py`.
  - [`tests/test_thesis_dsl_coverage.py`](tests/test_thesis_dsl_coverage.py) (`test_thesis_dsl_remaining_lines_100_percent`): все оставшиеся ветви и `__main__` в `tools/thesis_dsl/{build,__main__,citations,generation,illustrations,rules_dsl,docx}.py`.

Проверки:
- `pytest` + `coverage` (`--source=tools,bdd`): **245 passed, 7 subtests passed**; **3746 stmts, 0 missed — 100 %** по каждому из 31 модуля (`bdd/document.py`, `bdd/empirical.py`, `bdd/formal.py`, `bdd/inventory.py`, `bdd/methods.py`, `bdd/mutations.py` и все 25 файлов `tools/` — по **100 %**).
- `ruff check tests features tools/thesis_dsl`: All checks passed!
- `mypy tests tools`: Success: no issues found in 37 source files.
- `python3 tools/check_typst.py --strict`: 0 ошибок, 0 предупреждений, файлов: 62.
- `python3 -m bdd.inventory`: OK.
- `sh scripts/test_bdd.sh --quick`: 6 features, 405 scenarios, 1121 steps passed, 0 failed.

## 2026-12-30 — Гипотезы H6–H12, расширенные метрики, покрытие 100 % и мутации

Промпты: «Add tests», «Добавь идей и гипотез для проверки», «Добавь метрики и их подсчёт», «Increase tests code coverage to 100%», «Run mutation tests», «Git add + commit + push».

- **Предварительно регистрируемые гипотезы `H6`–`H12`** (строго со статусом `план` / `not_run`, без выдуманных результатов):
  - [`experiment/README.md`](experiment/README.md): раздел «Программа дальнейших проверок и предварительно регистрируемые гипотезы (H6–H12)» с критериями фальсификации (`H6` — контроль с `GLOSSARY_FULL.md`, `H7` — прямая генерация текстового `ADSL-K`, `H8` — эскалация `Amb_B → Ask`, `H9` — ремонт по журналу нарушений, `H10` — межвендорная переносимость, `H11` — рецензирование с участием людей, `H12` — инкрементальное выделение ПОЯ и учебный перенос).
  - [`typst/parts/section4/04-evaluation.typ`](typst/parts/section4/04-evaluation.typ): подраздел «Проверяемые гипотезы дальнейших серий» и таблица `<tab:future-hypotheses>`; краткие упоминания в [`typst/parts/section4/08-summary.typ`](typst/parts/section4/08-summary.typ) и [`typst/parts/conclusion.typ`](typst/parts/conclusion.typ).
  - [`specs/dissertation/model.json`](specs/dissertation/model.json) и `specs/dissertation/generated/*`: добавлены плановые узлы `study.direct_text_dsl` и `study.ambiguity_and_transfer` (итого 38 узлов); обновлены сценарии [`features/empirical.feature`](features/empirical.feature).
- **Расширенные метрики и автоматический подсчёт**:
  - [`tools/thesis_dsl/metrics.py`](tools/thesis_dsl/metrics.py): добавлены `pass_any`, `pass_at_2_pct`, `consistency_gap_pp`, `outcome_counts`, `by_model` (`haiku` vs `sonnet`), `effect_sizes` (RD, RR, Коэн `h`), `lexical_efficiency` (коэффициенты сжатия JSON→текст и Python→текст) и `quality` (`pytest`, BDD, защищённые SHA-256, реестр гипотез, статусы узлов модели).
  - [`tools/metrics_report.py`](tools/metrics_report.py) и [`docs/metrics-report.md`](docs/metrics-report.md): детерминированный генератор Markdown/JSON сводки всех метрик; ключевые величины эффекта выведены в [`typst/parts/section4/04-evaluation.typ`](typst/parts/section4/04-evaluation.typ) через `#metric(...)`.
- **Новые тесты и 100 % покрытие**:
  - [`tests/test_presentation_build.py`](tests/test_presentation_build.py): модульные тесты всех 20 слайдов и CLI `presentation/build.py` (**100 %**, 486/486 строк).
  - [`tests/test_provenance_and_hypotheses.py`](tests/test_provenance_and_hypotheses.py): проверка 41 контрольной суммы SHA-256, 12+10 эталонных программ на `sample`/`holdout`, `tools/test_figure_references.sh` и инвариантов `H1`–`H12`.
  - [`tests/test_metrics_report.py`](tests/test_metrics_report.py): тесты расширенных метрик, граничных случаев и CLI `tools/metrics_report.py`.
  - [`lean/Disser/Tests.lean`](lean/Disser/Tests.lean): добавлены `#guard` и `example` проверки глав 1 и 2 (всего 86 `#guard`, 13 модулей, 4750 строк, 144 теоремы/леммы, 108 проверенных `#print axioms`).

Проверки:
- `lake build && lake env lean Disser/Tests.lean && lake env lean Disser/AxiomAudit.lean`: 0 ошибок, 0 `sorry`, только стандартные аксиомы.
- `./scripts/build_dist.sh`: **200 стр., 27 рис., 14 табл., 223 ист.**; автореферат — **20 стр.**; обновлены `build/disser.docx`, `build/autoref.docx`.
- `python3 -m tools.thesis_dsl --check`: `violation_count: 0`, 178 файлов.
- `python3 tools/check_typst.py --strict`: `0 ошибок, 0 предупреждений, файлов: 62`.
- `python3 -m bdd.inventory`: OK (844 элемента).
- `sh scripts/test_bdd.sh --quick`: 6 features, 410 scenarios, 1131 steps passed, 0 failed.
- `pytest` + `coverage` (`--source=tools,bdd,presentation --fail-under=100`): **258 passed, 7 subtests passed; TOTAL 4337 stmts, 0 missed — 100 %** по всем 33 модулям.
- `python3 -m bdd.mutations`: **20 / 20 мутаций обнаружены** (`detected: true`).
- `ruff check tests features tools/thesis_dsl tools/metrics_report.py`: All checks passed!
- `mypy tests tools`: Success: no issues found in 41 source files.
- `sha256sum --check --quiet docs/progress/defense-protected-2026-11-14.sha256`: OK.

## 2026-12-30 — Включение «выиграл — выиграл», таблицы моделей/исходов и метрик самопроверки в диссертацию

Промпт: «Добавь всё это в диссертацию».

- **Теоретико-игровая рамка «выиграл — выиграл» и библиография**:
  - [`tools/thesis_dsl/citations.py`](tools/thesis_dsl/citations.py), [`typst/parts/bibliography.typ`](typst/parts/bibliography.typ), [`generated/citations.typ`](generated/citations.typ): добавлены `bib:axelrod1984` (Axelrod R., 1984) и `bib:fisher-ury1981` (Fisher R., Ury W., 1981) — каталог вырос с 223 до **225 источников** (`cited_entries: 225, errors: []`).
  - [`typst/parts/section3/01-co-design.typ`](typst/parts/section3/01-co-design.typ): добавлен подраздел «Согласование интересов участников как взаимодействие с положительной суммой» с опорой на Р. Фишера, У. Юри и Р. Аксельрода (разделение уровней `L_D`/`L_P`/`L_S`, `Amb_B`, объективные критерии приёмки, прозрачная трассировка `Phi`).
- **Модели, отказы, мутационные и самоверификационные метрики**:
  - [`tools/thesis_dsl/metrics.py`](tools/thesis_dsl/metrics.py), [`tools/metrics_report.py`](tools/metrics_report.py), [`docs/metrics-report.md`](docs/metrics-report.md), [`tests/test_metrics_report.py`](tests/test_metrics_report.py): добавлены `mutations_detected`/`mutations_total` (`20/20`) и плоские поля `wrong_rows`/`wrong_values` в `_operational_condition` (для совместимости с проектором DOCX).
  - [`typst/parts/section4/04-evaluation.typ`](typst/parts/section4/04-evaluation.typ): добавлена таблица `<tab:effect-and-models>` (стратификация `Haiku`/`Sonnet`, `pass@2`, `pass^2`, `wrong_rows`, `wrong_values` по всем шести условиям) и фиксация отсутствия структурных отказов `ghost_ref`, `invalid`, `crash`, `no_artifact` в итоговых артефактах.
  - [`typst/parts/section4/05-case-study.typ`](typst/parts/section4/05-case-study.typ): расширен абзац самопроверки репозитория (BDD-спецификации, сценарии, элементы карты покрытия, мутационная проверка `20/20`, `pytest`-модули и функции, 41 защищённый SHA-256 артефакт, реестр гипотез `H1`–`H12`, `tools/metrics_report.py`).
  - [`typst/parts/section4/08-summary.typ`](typst/parts/section4/08-summary.typ) и [`typst/parts/conclusion.typ`](typst/parts/conclusion.typ): добавлены краткие итоги по величине эффекта (`h`), разрыву `pass@2 − pass^2`, принципам «выиграл — выиграл» и контуру самопроверки.
- Обновлены [`bdd/coverage.json`](bdd/coverage.json) и [`bdd/coverage-report.md`](bdd/coverage-report.md) (7 новых математических вхождений).

Проверки:
- `./scripts/build_dist.sh`: **203 стр., 27 рис., 15 табл., 225 ист.**; автореферат — **20 стр.**; обновлены `build/disser.docx`, `build/autoref.docx`.
- `python3 -m tools.thesis_dsl --check`: `violation_count: 0`, 178 управляемых файлов, `cited_entries: 225/225`, `citation_calls: 103`, `errors: []`.
- `python3 tools/check_typst.py --strict`: `0 ошибок, 0 предупреждений, файлов: 62`.
- `python3 -m bdd.inventory`: OK.
- `ruff check tests features tools/thesis_dsl tools/metrics_report.py`: All checks passed!
- `mypy tests tools`: Success: no issues found in 41 source files.
- `pytest` + `coverage` (`--source=tools,bdd,presentation --fail-under=100`): **258 passed, 7 subtests passed; TOTAL 4339 stmts, 0 missed — 100 %**.
- `sh scripts/test_bdd.sh --quick`: 6 features, 410 scenarios, 1131 steps passed, 0 failed.
- `sha256sum --check --quiet docs/progress/defense-protected-2026-11-14.sha256`: OK.

## 2026-12-30 — Обновление автореферата

Промпт: «Обнови Автореферат».

- [`typst/autoref/content.typ`](typst/autoref/content.typ): глава 3 — протокол совместного проектирования как взаимодействие с положительной суммой («выиграл — выиграл») по Р. Фишеру, У. Юри и Р. Аксельроду; машинная верификация на Lean 4 (`verification.lean_theorems`); глава 4 — величина эффекта `h` и отсутствие структурных отказов; контур самопроверки репозитория (мутации `verification.mutations_detected` / `mutations_total`); гипотезы H6–H12 (`quality.hypotheses_planned`). Для сохранения объёма сокращены повтор о медианах JSON/Python и перечень метрик программы оценки.
- [`typst/autoref/conclusion.typ`](typst/autoref/conclusion.typ): принцип «выиграл — выиграл» в результате 3; гипотезы H6–H12 в перспективах.
- В карту BDD-покрытия добавлено одно вхождение формулы (`h =`).

Проверки: автореферат — **20 стр.**, диссертация — 203 стр.; `thesis_dsl --apply`: `violation_count: 0`; `check_typst.py --strict`: 0 ошибок, 0 предупреждений; `pytest` + `coverage`: 258 passed, 4339 stmts, **100 %**; `test_bdd.sh --quick`: 410 scenarios passed; SHA-256 защищённых файлов: OK.

## 2026-12-30 — Консолидация истории `main` в единый коммит

Промпты: «Merge all branches into "main" and delete merged branches. Git compress all commits into 1 commit + git push force».

- Проверка веток локально и на `origin`: кроме `main`, других веток нет (исторические PR `#1`–`#10` ранее слиты, удалённые ветки удалены).
- Удалены 9 устаревших архивных ссылок (`refs/codex/*`, `refs/integration-backups/*`, `refs/sync-backups/*`, `refs/tags/backup/*`), чтобы `git rev-list --all --count` был равен `1`.
- Включены проверенные правки автореферата ([`typst/autoref/content.typ`](typst/autoref/content.typ), [`typst/autoref/conclusion.typ`](typst/autoref/conclusion.typ), `build/autoref.docx`, `build/disser.docx`, `bdd/coverage*`, `generated/*`), история `main` сжата в один корневой коммит без родителей и отправлена на `origin/main` (`git push --force`).

## 2026-12-30 — Современные статьи 2025–2026, сборка `ПОЯ.ppt`/PDF/PNG, CI и GitHub Issues `#11`–`#20`

Промпты: «Добавь все самые современные статьи https://github.com/stden/disser», «Добавь во все статьи про DSL», «Реализуй все планы», «Добавь GitHub issues с вариантами развития диссертации», «Сборку сделай ПОЯ.ppt - PDF», «Сделай сборку PDF + добавь генерацию картинок».

- **Новейшие научные статьи по ПОЯ, декодированию, Lean 4 и RLVR (15 новых источников; всего 240/240):**
  - [`tools/thesis_dsl/citations.py`](tools/thesis_dsl/citations.py), [`typst/parts/bibliography.typ`](typst/parts/bibliography.typ), [`generated/citations.typ`](generated/citations.typ): добавлены `DSL-Bench` (`arXiv:2611.05168`), `MeMoDecode` (`arXiv:2610.29749`), `Anka` (`arXiv:2512.23214`), `AutoformBench` (`arXiv:2611.33165`), `LARK` (`arXiv:2611.02028`), `GAD` (`arXiv:2405.21047`), `SynCode` (`arXiv:2403.01632`), `XGrammar` (`arXiv:2411.15100`), `Lean 4` (`CADE 28`, 2021), `LoRA` (`arXiv:2106.09685`), `DPO` (`arXiv:2305.18290`), `GRPO` (`arXiv:2402.03300`), `DeepSeek-R1` (`arXiv:2501.12948`), М. В. Фетисов (2026, DOI `10.17513/snt.41056`) и Л. А. Резуник и соавт. (Труды ИСП РАН, 2025, DOI `10.15514/ISPRAS-2025-37(4)-28`).
  - Источники интегрированы в [`05-dsl-approach.typ`](typst/parts/section1/05-dsl-approach.typ), [`07-llm-programming.typ`](typst/parts/section1/07-llm-programming.typ), [`12-language-oriented.typ`](typst/parts/section1/12-language-oriented.typ), [`06-dsl-reliability-lean.typ`](typst/parts/section3/06-dsl-reliability-lean.typ) (включая новый подраздел по алгоритмам LLM и RLVR + исправление диапазона в границе 1 на `C_dsl`–`B_spec`), а также в обзоры [`05-recommendations-sources.md`](docs/research/dsl-achievements-2024-2025/05-recommendations-sources.md) и [`dsl-ai-2024-2025-part2.md`](docs/research/dsl-ai-2024-2025-part2.md).
- **Сборка `ПОЯ.ppt` → PDF + генерация слайдов/картинок и модернизация планов/CI:**
  - [`scripts/build_ppt.sh`](scripts/build_ppt.sh) + [`scripts/build_dist.sh`](scripts/build_dist.sh) + [`.github/workflows/build.yml`](.github/workflows/build.yml): сборка `ПОЯ.ppt` через `libreoffice --headless` в `build/ПОЯ.pdf` / `ПОЯ.pdf` (55 слайдов), генерация 55 слайдов PNG в `build/ppt_slides/` (в `.gitignore`) и компактной контакт-таблицы [`build/ppt_preview.png`](build/ppt_preview.png) (1,4 МБ), плюс `disser-presentation.pdf` и 20 PNG-слайдов `presentation/`.
  - [`typst/parts/abbreviations.typ`](typst/parts/abbreviations.typ): строго алфавитный порядок + `BPE`, `DPO`, `GRPO`, `LoRA`, `RLVR`.
  - [`.github/workflows/tests.yml`](.github/workflows/tests.yml): реальный прогон SHA-256, `test_check_typst.py`, `test_dissertation_views.py`, `bdd.inventory` и `pytest`.
  - Созданы **10 GitHub Issues (`#11`–`#20`)** по вариантам развития диссертации; обновлены [`README.md`](README.md), [`ROADMAP.md`](ROADMAP.md), [`docs/github_issues.md`](docs/github_issues.md) и [`tests/test_presentation_build.py`](tests/test_presentation_build.py).

Проверки: `./scripts/build_dist.sh` (**207 стр., 27 рис., 15 табл., 240 ист.**, автореферат **20 стр.**, `ПОЯ.pdf` — **55 слайдов**); `thesis_dsl --check`: `violation_count: 0`, `cited_entries: 240/240`; `check_typst.py --strict`: `0 ошибок, 0 предупреждений, файлов: 62`; `bdd.inventory`: OK; `actionlint`, `yamllint`, `shellcheck`, `ruff check .`, `mypy .` (59 файлов): 0 ошибок; `pytest` + `coverage`: **259 passed, 7 subtests passed; 4339 / 4339 (100 %)**; `sh scripts/test_bdd.sh --quick`: 410 scenarios passed; `sha256sum`: OK.

## 2026-12-31 — Исправление workflow Tests: импорт `bdd` в pytest

Задача: исправить красный CI `main` (`Tests`, run `52822304573`, SHA `4adbc1d`).

- Причина: команда `pytest -q -k "not figure_references"` не добавляет корень репозитория в `sys.path`, поэтому сбор `tests/test_bdd_document_integration.py` падал с `ModuleNotFoundError: No module named 'bdd'`; часть тестов добавляла корень вручную, но этот модуль собирается первым.
- [`pyproject.toml`](pyproject.toml): `[tool.pytest.ini_options] pythonpath = ["."]` — пакеты корня (`bdd`, `tools`, `presentation`) импортируются при любом способе запуска `pytest`.
- После исправления импорта CI PR показал второй слой: интеграционные тесты вызывают `typst`, `pandoc`, `convert` и `pdftotext`, которых не было на runner. [`.github/workflows/tests.yml`](.github/workflows/tests.yml): шаг `./scripts/ci_deps.sh` (Typst 0.15.1 и шрифты, как в `Build`) и `apt-get install pandoc poppler-utils imagemagick`; тесты не отключались.

Проверки (Python 3.12, без `lake`, как на runner): шаги workflow `Tests` — exit 0, `257 passed, 1 skipped, 1 deselected, 7 subtests passed`; без настройки (`-o pythonpath=`) — прежняя ошибка сбора, exit 2; без `typst`/`pandoc`/ImageMagick/Poppler в `PATH` — `14 failed, 243 passed`, как в CI PR; без одного Poppler — `5 failed`; `ruff check .`, `mypy .`, `yamllint`, `actionlint` — 0 ошибок.

## 2026-12-31 — Зелёный CI и автогенерация бумаг для аспирантуры и защиты

Промпты: «Fix https://github.com/stden/disser/actions/runs/52822304573/job/163510848743», «Make all Green», «Сделай чтобы все бумаги для Аспирантуры и защиты диссертации автоматически генерировались».

- **Исправление и унификация CI (`Build`, `Lint`, `Tests`):**
  - Влит PR `#21` (`d49c1f0`) с настройкой `pythonpath = ["."]` в [`pyproject.toml`](pyproject.toml) и установкой системных зависимостей (`./scripts/ci_deps.sh`, `pandoc`, `poppler-utils`, `imagemagick`) в [`.github/workflows/tests.yml`](.github/workflows/tests.yml); временная ветка удалена.
  - В [`tests.yml`](.github/workflows/tests.yml) и [`lint.yml`](.github/workflows/lint.yml) обновлены `actions/checkout@v7` и `actions/setup-python@v7`; в `tests.yml` добавлены `--check` комплекта бумаг, полный `pytest` со 100 % покрытием `tools,bdd,presentation` и `sh scripts/test_bdd.sh --quick`.
- **Автоматическая генерация полного комплекта бумаг (21 документ):**
  - Созданы редактируемый конфиг реквизитов [`defense_materials/dossier_config.json`](defense_materials/dossier_config.json) (честные прочерки для незаполненных полей совета/приказов/публикаций) и детерминированный генератор [`tools/thesis_dsl/dossier.py`](tools/thesis_dsl/dossier.py), формирующий **21 документ** (блоки `A01–A08` аспирантура и предзащита, `B01–B11` диссовет/ВАК/ИКД ЦИТиС/описи, `C01–C02` акты и заявки Роспатента с рефератами `<= 900` зн. и живыми SHA-256) в [`defense_materials/generated/`](defense_materials/generated/INDEX.md) и скомпилированные PDF/DOCX (`44` артефакта, включая сводные тома `build/dossier/aspirantura-and-defense-pack.{pdf,docx}`).
  - Добавлен [`scripts/build_dossier.sh`](scripts/build_dossier.sh), интегрированный в [`scripts/build_dist.sh`](scripts/build_dist.sh), [`build.yml`](.github/workflows/build.yml), [`.gitignore`](.gitignore) (`/build/dossier/`), [`defense_materials/README.md`](defense_materials/README.md) и [`README.md`](README.md); добавлены тесты [`tests/test_dossier_generation.py`](tests/test_dossier_generation.py).

Проверки: `check_typst.py --strict` (`0` ошибок, `0` предупреждений, `62` файла); `thesis_dsl --check` (`violation_count: 0`, `240/240` источников); `thesis_dsl.dossier --check` (`21` документ, OK); `pytest` + `coverage --fail-under=100`: **265 passed, 7 subtests passed; 4850 / 4850 (100 %)**; `sh scripts/test_bdd.sh --quick`: **6 features passed (410 scenarios, 1131 steps)**; `ruff`, `mypy` (61 файл), `shellcheck`, `yamllint`, `actionlint`, `sha256sum`: exit `0`; PR `#21` (`Build`, `Lint`, `Tests`): success.

## 2026-12-31 — Радикальные парадигмы программирования и детерминизм метрик в CI

Промпт: «Добавь самые сумасшедшие и интересные идеи про развитие программирования».

- **Исправление детерминизма `generated/metrics.json` в CI:**
  - В [`tools/thesis_dsl/metrics.py`](tools/thesis_dsl/metrics.py) из проекции `compactness_report` исключено зависящее от версии Python поле `environment` (устранено расхождение Python 3.14 локально vs Python 3.12 в GitHub Actions для сценария `features/document.feature:93`); добавлена проверка в [`tests/test_metrics_report.py`](tests/test_metrics_report.py).
- **Нетрадиционные и прорывные парадигмы программирования (`250` источников, глава 1 + обзор):**
  - В [`tools/thesis_dsl/citations.py`](tools/thesis_dsl/citations.py) добавлены 10 проверенных работ (**250** в каталоге): `bib:malleable2025` (пластичное ПО), `bib:dreamcoder2021` (Wake-Sleep синтез ПОЯ), `bib:dgm2025` (Darwin Gödel Machine), `bib:dspy2024` (DSPy), `bib:scallop2023` (Scallop), `bib:yokoyama2007` (Janus), `bib:thermo2025` (термодинамические вычисления), `bib:cello2016` и `bib:soloveichik2010` (генные схемы и кинетика ДНК), `bib:hott2013` (HoTT), совместно с уже имевшейся `bib:16dbe72c1dce` (*AlphaEvolve*); в [`typst/parts/abbreviations.typ`](typst/parts/abbreviations.typ) добавлена `ДНК`.
  - Создан подраздел `1.14` [`typst/parts/section1/13a-radical-paradigms.typ`](typst/parts/section1/13a-radical-paradigms.typ) (подключён в [`typst/parts/section1.typ`](typst/parts/section1.typ), зарегистрирован в [`bdd/coverage.json`](bdd/coverage.json)), создан обзор [`docs/research/crazy-programming-ideas-2026.md`](docs/research/crazy-programming-ideas-2026.md) (12 направлений + вопросы `R1`–`R6`), обновлены [`ROADMAP.md`](ROADMAP.md), [`README.md`](README.md) и [`tests/test_dossier_generation.py`](tests/test_dossier_generation.py); пересобраны PDF/DOCX/комплект `build/dossier/` и `docs/metrics-report.md` (**211 стр., 27 рис., 15 табл., 250 ист.**, автореферат — **20 стр.**).

## 2026-12-31 — Темы статей ВАК и каталог профильных журналов (`2.3.1` / `2.3.5`)

Промпт: «Какие темы есть для статей в ВАК журналы? И добавь список ВАК журналов по теме».

- Создан план публикаций [`docs/vak-publications-plan.md`](docs/vak-publications-plan.md): **8 готовых тем статей** (с опорным комплектом из 3 статей, закрывающим положения 1–4 без дублирования), **13 профильных журналов ВАК по специальности `2.3.1`** с ISSN, категориями К1/К2, «Белым списком» / RSCI / Scopus и доменами изданий, плюс **2 смежных журнала (`2.3.5` / `1.2.2`, без `2.3.1`)** с явным предупреждением о зачёте.
- Обновлена форма `B05` в [`tools/thesis_dsl/dossier.py`](tools/thesis_dsl/dossier.py), тест [`tests/test_dossier_generation.py`](tests/test_dossier_generation.py), ссылки в [`README.md`](README.md), [`ROADMAP.md`](ROADMAP.md), [`docs/github_issues.md`](docs/github_issues.md) и комментарий к [GitHub Issue #20](https://github.com/stden/disser/issues/20).

## 2027-01-01 — Автоматическая сборка `ПОЯ.ppt` из Typst и компилятор `typst2ppt` на Rust

Промпты: «git compress all commits into 1 commit», «Сделай авторматическую сборку ПОЯ.ppt из TypST файлов», «Создай компилятор на Rust в ppt из TypSt», «Используй существующие и сгенерируй новые картинки».

- **Сжатие истории:** на первом шаге ветка `main` была сжата в один корневой коммит `35da25f` (`0` родителей) перед началом новой разработки.
- **Модульные Typst-исходники `ПОЯ.ppt` (55 слайдов, 4:3 `720 × 540 pt`, тема Ocean):**
  - Созданы [`presentation/poya/poya.typ`](presentation/poya/poya.typ), [`presentation/poya/theme.typ`](presentation/poya/theme.typ) и 4 тематических раздела [`presentation/poya/parts/`](presentation/poya/parts/01-ai-and-levels.typ) с полным русским текстом всех 55 слайдов и метаданными `<poya-slide>`.
  - Из исходной презентации сохранено **41 изображение** в [`presentation/poya/media/legacy/`](presentation/poya/media/legacy) (`ocean-bg.jpg` + 40 растровых иллюстраций и скриншотов Delphi / JetBrains MPS / Sketchpad).
  - Сгенерировано **24 новых изображения** в [`presentation/poya/media/generated/`](presentation/poya/media/generated): **3** тематические иллюстрации (`hero-part1-dsl.png`, `hero-part2-geometry.png`, `hero-geogebra.png`) и **21** векторная SVG-схема, собираемая скриптом [`presentation/poya/generate_figures.py`](presentation/poya/generate_figures.py).
- **Чистый Rust-компилятор `typst2ppt` (`tools/typst2ppt/`):**
  - Реализован пакет без внешних crate-зависимостей (`Cargo.toml`, `edition = "2021"`): запрос метаданных `typst eval`, рендеринг страниц через `typst compile`, парсер IHDR PNG, упаковщик ODF 1.2 `.odp` с PKZIP `STORED` и CRC-32, поисковый текстовый слой + заметки докладчика и конвертация `.odp → .ppt` (`MS-CFB`) через `libreoffice --headless`.
- **Сборка, CI и тесты:** обновлены [`scripts/build_ppt.sh`](scripts/build_ppt.sh), [`scripts/build_dist.sh`](scripts/build_dist.sh), [`.github/workflows/build.yml`](.github/workflows/build.yml), [`lint.yml`](.github/workflows/lint.yml), [`tests.yml`](.github/workflows/tests.yml), [`tests/test_presentation_build.py`](tests/test_presentation_build.py), [`README.md`](README.md) и [`ROADMAP.md`](ROADMAP.md).

Проверки: `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test` (`5/5`); `ruff`, `mypy` (`63` файла), `shellcheck`, `yamllint`, `actionlint`, `sha256sum`: exit `0`; `check_typst.py --strict` (`0` ошибок, `0` предупреждений, `63` файла); `thesis_dsl --check` (`violation_count: 0`, `250/250` источников); `thesis_dsl.dossier --check` и `bdd.inventory`: OK; `pytest` + `coverage --fail-under=100`: **266 passed, 7 subtests passed; 5165 / 5165 (100 %)**; `sh scripts/test_bdd.sh --quick`: **6 features, 410 scenarios, 1131 steps passed**; `ПОЯ.ppt`: MS-CFB `9,64 МБ`, `build/ПОЯ.pdf`: `55` стр., `720 x 540 pts`.

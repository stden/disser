# Декларативная карта диссертации

Расширяемая заготовка декларативного описания структур диссертации; не полная формализация текста и доказательств.

Порождено tools/dissertation_views.py; изменения вносить в model.json и первичные источники.

| ID | Структура | Статус | Источники |
|---|---|---|---|
| research.problem | Разрыв между автоматическим созданием артефактов и согласованием их предметного смысла | — | typst/parts/intro/problem.typ |
| research.goal | Согласование знаний и автоматизация преобразования предметных описаний в программные артефакты | — | typst/parts/intro/goal-tasks.typ |
| task.1 | Выявить разрывы коммуникации и требования к поддержке | — | typst/parts/intro/goal-tasks.typ |
| task.2 | Построить многоуровневую модель представления знаний | — | typst/parts/intro/goal-tasks.typ |
| task.3 | Разработать методику проектирования и эволюции ПОЯ | — | typst/parts/intro/goal-tasks.typ |
| task.4 | Создать методы синтеза и проверки решений | — | typst/parts/intro/goal-tasks.typ |
| task.5 | Разработать критерии оценки, провести эксперимент и пилот | — | typst/parts/intro/goal-tasks.typ |
| result.model | Модель M, неоднозначность и типизированное распространение изменений | — | typst/parts/intro/novelty.typ |
| result.method | Методика совместного проектирования и эволюции ПОЯ | — | typst/parts/intro/novelty.typ, typst/parts/section3/01-co-design.typ |
| result.synthesis | Синтез и верификация с обращением к эксперту и защитой проверки | — | typst/parts/intro/novelty.typ |
| result.platform | Эталонная архитектура, пилотное ядро и методика оценки | — | typst/parts/intro/novelty.typ, typst/parts/section4/01-architecture.typ |
| position.1 | Многоуровневая модель и проверка согласованности в пределах формализации | — | typst/parts/intro/positions.typ |
| position.2 | Методика совместного проектирования и эволюции ПОЯ | — | typst/parts/intro/positions.typ |
| position.3 | Синтез и верификация с формальными ограничениями и защитой проверки | — | typst/parts/intro/positions.typ |
| position.4 | Архитектура с пилотным ядром и результаты вычислительного эксперимента | — | typst/parts/intro/positions.typ |
| formal.m | M = ⟨L_D, L_P, L_S, Φ, Ψ⟩ | предложено | typst/parts/section2/02-knowledge-model.typ |
| formal.skill | Навык k = ⟨p, I_k, O_k, pre_k, A_k, post_k, stop_k⟩ | предложено | typst/parts/section2/02-knowledge-model.typ |
| proof.p1 | Утверждение 1: разрешимость и сложность проверки | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.p2 | Утверждение 2: точность журнала нарушений | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.p3 | Утверждение 3: трассируемость при композиции отображений | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.p4 | Утверждение 4: завершаемость и точность анализа влияния | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.p5 | Утверждение 5: сохранение фиксированных инвариантов | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.l1 | Лемма 1: проверка граничной неоднозначности | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.l2 | Лемма 2: точность типизированного обхода | доказано | typst/parts/section2/05-formal-properties.typ |
| proof.l3 | Лемма 3: согласованность параметрической регенерации | доказано | typst/parts/section2/05-formal-properties.typ |
| method.generate | Generate: четыре исхода и конечный бюджет | предложено | typst/parts/section3/02-llm-integration.typ |
| method.guard | Защищённый проверяющий контур | предложено | typst/parts/section3/05-guarded-process.typ, typst/parts/appendix-a.typ |
| study.series1 | Историческая серия 1: полная постановка | измерено | experiment/README.md, experiment/results/runs.jsonl, typst/figures/exp_summary.json, typst/parts/section4/04-evaluation.typ |
| study.series2 | Историческая серия 2: краткая постановка и доступное знание | измерено | experiment/README.md, experiment/results/runs_k.jsonl, typst/figures/exp_summary_k.json, typst/parts/section4/04-evaluation.typ |
| study.sensitivity | Последующий анализ чувствительности двух краевых соглашений | измерено | experiment/sensitivity_k.py, experiment/results/sensitivity_k.json, typst/parts/section4/04-evaluation.typ |
| study.compactness | Последующее перекодирование сохранённых AST в текстовый ADSL-K | измерено | experiment/derived/compactness.json, experiment/README.md, typst/parts/section4/04-evaluation.typ |
| study.pilot | Пилот: аналитическое приложение и квалификационная работа | пилот | typst/parts/section4/05-case-study.typ |
| study.full_glossary | Новый контроль с полным текстовым глоссарием | план | experiment/FULL_GLOSSARY_PROTOCOL.md, experiment/README.md |
| study.direct_text_dsl | Прямая генерация компактного текстового синтаксиса ADSL-K и ремонт по журналу нарушений (H7, H9) | план | experiment/README.md, typst/parts/section4/04-evaluation.typ |
| study.ambiguity_and_transfer | Проверка эскалации граничной неоднозначности и межвендорной переносимости (H8, H10) | план | experiment/README.md, typst/parts/section4/04-evaluation.typ |
| study.projects | Программа сравнения серии проектов | план | typst/parts/section4/04-evaluation.typ |
| study.people | Исследование усилий рецензирования с участием людей | план | typst/parts/section4/04-evaluation.typ |
| document.structure | Источники и производные представления документа | — | typst/disser.typ, typst/autoref.typ, typst/parts/introduction.typ, typst/autoref/general.typ, typst/parts/section1.typ, typst/parts/section2.typ, typst/parts/section3.typ, typst/parts/section4.typ, typst/parts/conclusion.typ, typst/parts/appendix-a.typ, typst/parts/bibliography.typ, typst/metadata.typ, typst/template.typ, typst/figures/model-m.typ, tools/export_stats.py, tools/check_typst.py |

## Значения из первичных JSON

| ID | Значение | Единица | Источник и JSON Pointer |
|---|---|---|---|
| metric.series1.n | 144 | прогоны | typst/figures/exp_summary.json#/n_runs |
| metric.series1.python | 0.9375 | доля | typst/figures/exp_summary.json#/by_condition/A_python/rate |
| metric.series1.spec | 0.9583333333333334 | доля | typst/figures/exp_summary.json#/by_condition/B_spec/rate |
| metric.series1.dsl | 0.9166666666666666 | доля | typst/figures/exp_summary.json#/by_condition/C_dsl/rate |
| metric.series2.none | 0.225 | доля | typst/figures/exp_summary_k.json#/by_condition/K_A_none/rate |
| metric.series2.glossary | 0.775 | доля | typst/figures/exp_summary_k.json#/by_condition/K_B_glossary/rate |
| metric.series2.dsl | 0.975 | доля | typst/figures/exp_summary_k.json#/by_condition/K_C_dsl/rate |
| metric.series2.p | 0.0078125 | p | typst/figures/exp_summary_k.json#/pairs/K_C_dsl vs K_B_glossary/p_mcnemar |
| metric.sensitivity.one.none | 0.325 | доля | experiment/results/sensitivity_k.json#/by_condition/K_A_none/rate |
| metric.sensitivity.one.glossary | 0.9 | доля | experiment/results/sensitivity_k.json#/by_condition/K_B_glossary/rate |
| metric.sensitivity.one.dsl | 0.975 | доля | experiment/results/sensitivity_k.json#/by_condition/K_C_dsl/rate |
| metric.sensitivity.both.none | 0.375 | доля | experiment/results/sensitivity_k.json#/both/by_condition/K_A_none/rate |
| metric.sensitivity.both.glossary | 0.95 | доля | experiment/results/sensitivity_k.json#/both/by_condition/K_B_glossary/rate |
| metric.sensitivity.both.dsl | 0.975 | доля | experiment/results/sensitivity_k.json#/both/by_condition/K_C_dsl/rate |
| metric.compact.json | 385.5 | лексемы | experiment/derived/compactness.json#/conditions/K_C_dsl/original_median |
| metric.compact.text | 84.0 | лексемы | experiment/derived/compactness.json#/conditions/K_C_dsl/compact_median |
| metric.compact.reference | 77.0 | лексемы | experiment/derived/compactness.json#/reference_summary/compact_median |
| metric.document.pages | 199 | страницы | typst/stats.json#/pages |
| metric.document.figures | 27 | рисунки | typst/stats.json#/figures |
| metric.document.tables | 13 | таблицы | typst/stats.json#/tables |
| metric.document.sources | 223 | источники | typst/stats.json#/sources |

Связи задача → результат и результат → положение являются редакционной картой для навигации по исходным формулировкам. Они не заменяют авторское обоснование. Статус доказательства или измерения не наследуется составным результатом либо положением целиком.

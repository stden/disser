# Итог пофазной доработки диссертации

Дата: 14 ноября 2026 года. Репозиторий: `/srv/disser`.
Исходное состояние мастер-запроса: `747f1ef`, PDF 188 страниц.
Полный запрос сохранён в [defense-readiness-request.txt](defense-readiness-request.txt),
ход работы — в [журнале прогресса](defense-readiness-2026-11-14.md).

## Результат

Все шесть фаз выполнены в пределах проверяемых материалов. Диссертация —
**190 страниц, 27 рисунков, 8 таблиц, 252 источника**; автореферат — 20 страниц.
Исторический и общий обзор сокращён в 4,33 раза; освободившийся объём
использован для формальной модели, методов и воспроизводимого стенда.
Объём в автореферате получен из фактической компиляции через `typst/stats.json`.

Артефакты: [диссертация PDF](../../disser.pdf), [автореферат PDF](../../autoref.pdf),
[диссертация DOCX](../../build/disser.docx), [автореферат DOCX](../../build/autoref.docx).
PDF не включены в git согласно регламенту; актуальные файлы находятся в корне и `build/`.

| Фаза | Выполнено | Коммит |
|---|---|---|
| 1 | Пятая задача согласована с выполненной оценкой; перспективы отделены; создан черновой пакет заявок и актов | `7cb2729` |
| 2 | Обзор 4860 → 1122 слов, шесть отечественных публикаций, исправленные апострофы | `707b4bc` |
| 3 | Контракт навыка, неоднозначность, типы зависимостей и три леммы; синхронизация рукописей | `d126d9a` |
| 4 | Формализация лояльности, РБНФ, контрольные случаи, Generate, защита контура; приложение А | `3b39ff8` |
| 5 | Реальное ядро платформы; текстовый ADSL-K; измерение компактности; дополненный глоссарий и сценарий контроля | `14abe45` |
| 6 | Свежая компиляция, тесты, контроль неизменности, проверка вёрстки и этот отчёт | Коммит приёмки, содержащий данный файл |

## Проверки после окончательной правки рукописей

| Проверка | Результат |
|---|---|
| `typst compile typst/disser.typ build/disser.pdf` | Успешно, без предупреждений; 190 страниц |
| `python3 tools/export_stats.py` | 190 / 27 / 8 / 252 |
| `typst compile typst/autoref.typ build/autoref.pdf` | Успешно, без предупреждений; 20 страниц |
| `scripts/build_docx.sh` | Оба DOCX собраны |
| `python3 -m pytest -q` | **91 passed**, 2 прежних DeprecationWarning |
| `python3 tools/test_check_typst.py` | 18 тестов успешны; они входят в число 91 |
| `python3 tools/check_typst.py` | **0 ошибок**, 9 предупреждений по именам и сокращениям |
| `git diff --check` | Без замечаний |
| SHA-256 защищённых файлов | Все значения совпадают с исходным манифестом |
| Diff защищённых каталогов и старых модулей относительно `747f1ef` | Пустой |
| Повторное выполнение `measure_compactness.py` | JSON и Markdown воспроизведены побайтово |
| CLI текстового языка | JSON → текст → исходный AST, check и исполнение на sample успешны |
| Подготовка полного глоссария | Отдельная копия и манифест проверены; журнал прогонов отсутствует |

Проверенная среда: Python 3.14.4, pandas 3.1.1, NumPy 2.5.4, pytest 9.2.0,
Typst 0.15.1. Пакеты закреплены в `experiment/requirements.txt`.
В текущей машине тесты выполнялись с `PYTHONPATH=/srv/disser-reading-review-20261114/python-deps`,
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` и временным каталогом в `/srv` из-за
исчерпания inode `/tmp`. Инструкция для отдельного venv находится в README стенда.

Полная сборка `scripts/build_dist.sh` выполнена для каждой содержательной фазы
в изолированной копии исходников. Это исключило включение в коммиты случайной
перегенерации неизменённых схем. После последней правки отдельно повторены
прямые команды компиляции, экспорт статистики, DOCX и все проверки выше.

Визуально просмотрены обновлённая схема модели, пример и РБНФ, псевдокод,
пороговая таблица, схема ядра, таблица компактности и таблица А.1. Вёрстка
выборочно проверена по PNG из фактического PDF; сплошной постраничный
нормоконтроль всех 190 страниц не заявляется.

## Что именно измерено

Текстовый синтаксис переводится в существующий AST ADSL-K и обратно;
семантика старого интерпретатора не менялась. Автотесты проверяют десять
эталонов на sample и holdout; дополнительно при внутреннем review
сопоставлены 80 исполнений сорока сохранённых DSL-артефактов.

| Артефакты | Число | Медиана исходника | Медиана нового текста |
|---|---:|---:|---:|
| Python без знания | 40 | 238,5 | — |
| Python с глоссарием | 40 | 240 | — |
| Старые DSL-программы агента | 40 | 385,5 | 84 |
| Эталонные DSL-программы | 10 | 388 | 77 |

Это **последующее детерминированное перекодирование**, а не новый эксперимент
по генерации кода агентом. Учтены все 120 исторических записей второй серии,
включая ошибочные решения. Счётчик — прежний `harness.lexical_tokens`;
лексемы не приравниваются к токенам модели или времени человека.
Текст глоссария, интерпретатор и стоимость проектирования языка в этот
объём не включены. Подробности — в [отчёте компактности](../../experiment/derived/compactness.md).

`GLOSSARY_FULL.md` дополняет исходный текст двумя известными соглашениями:
исключение региона без строк ДТП и сохранение строки с пустым изменением 0→0.
Исходный глоссарий и эталоны не исправлялись. Новый протокол фиксируется
в репозитории до будущих прогонов. Сценарий по умолчанию только готовит
стенд; `--execute` в этой работе **не вызывался**. Новые результаты ИИ,
превосходство языка над дополненным глоссарием, снижение трудоёмкости людей
или эффект промышленного внедрения не заявляются.

Пример лояльности и его пороговые величины — расчётная иллюстрация, а не
результат запуска разработанного приложения. Доказательства действуют при
явных предпосылках; алгоритм с адресной эскалацией предложен как метод.

## Материалы и решения автора

[Пакет к защите](../../defense_materials/README.md) содержит три проекта заявок
на регистрацию программ, три реферата, два неподписанных проекта актов,
реестр оснований и вопросы. Заявки не поданы; актов о состоявшемся внедрении
не создавалось. Наличие кода не приравнено к подписи организации.

До окончательного оформления автору нужно определить:

1. Авторов, правообладателей и состав регистрируемых объектов, включая
   решение о включении нового текстового транслятора ADSL-K.
2. Организацию, уполномоченных подписантов, реальные сроки/версии пилота
   и документы-основания для актов. Численные эффекты допустимы только
   при наличии исходных измерений.
3. Подтверждённые публикации самого автора. В автореферате сохранена честная
   формулировка о стадии подготовки; вышедшие статьи не выдумывались.
4. Проведение нового контроля: доступность исторических идентификаторов
   моделей, бюджет и неизменность либо заранее оформленное изменение протокола.
5. Принятие научных формулировок, предпосылок и описания личного вклада.

Полный перечень — [questions-for-author.md](../../defense_materials/questions-for-author.md).
Основания новых отечественных записей находятся в
[russian-schools.md](../research/russian-schools.md), разногласия вторичных
ссылок — [в файле ручной выверки](../research/russian-schools-manual-review.md).
Проверка этих шести записей не объявляется аудитом всех 252 источников.
Реализованное ядро и опциональные технологии разграничены в
[platform-core-evidence.md](../research/platform-core-evidence.md).

## Организация следующих сессий

Для такого объёма изолированные фазы оправданы: отдельная цель, ограниченный
набор файлов, проверки, запись состояния и коммит. Журнал позволяет начать
новую сессию с конкретного этапа без повторного чтения всей рукописи.
Разбиение помогает экономить контекст, но само по себе не гарантирует
конкретный процент заполнения окна. Для возобновления достаточно указать
репозиторий, журнал и одну выбранную фазу или замечание.

## Перечень затронутых файлов

Изменения относительно `747f1ef` до коммита приёмки; PDF перечислены выше
как результаты сборки. `R092` означает перенос портфеля с сохранением материала.

```text
M	.gitignore
M	CLAUDE.md
M	build/autoref.docx
M	build/disser.docx
A	defense_materials/README.md
A	defense_materials/abstracts/01-adsl-k.txt
A	defense_materials/abstracts/02-regen-from-spec.txt
A	defense_materials/abstracts/03-normocontrol.txt
A	defense_materials/acts/01-pilot-review-draft.md
A	defense_materials/acts/02-use-results-draft.md
A	defense_materials/applications/01-adsl-k.md
A	defense_materials/applications/02-regen-from-spec.md
A	defense_materials/applications/03-normocontrol.md
A	defense_materials/evidence/registry.md
A	defense_materials/evidence/source-manifest.tsv
A	defense_materials/questions-for-author.md
M	docs/journal/2026-11.md
A	docs/progress/defense-protected-2026-11-14.sha256
A	docs/progress/defense-readiness-2026-11-14.md
A	docs/progress/defense-readiness-request.txt
A	docs/research/platform-core-evidence.md
A	docs/research/russian-schools-manual-review.md
A	docs/research/russian-schools.md
A	experiment/ADSL_K_TEXT.md
A	experiment/FULL_GLOSSARY_PROTOCOL.md
A	experiment/GLOSSARY_FULL.md
M	experiment/README.md
A	experiment/adsl_k_text.py
A	experiment/derived/compactness.json
A	experiment/derived/compactness.md
A	experiment/full_glossary_run.py
A	experiment/measure_compactness.py
A	experiment/requirements.txt
A	experiment/test_adsl_k_text.py
A	experiment/test_full_glossary_run.py
A	experiment/test_measure_compactness.py
M	scripts/build_docx.sh
M	typst/autoref/conclusion.typ
M	typst/autoref/content.typ
M	typst/autoref/general.typ
M	typst/disser.typ
M	typst/figures/model-m.png
M	typst/figures/model-m.svg
M	typst/figures/model-m.typ
M	typst/parts/abbreviations.typ
R092	typst/parts/section4/06-portfolio-practices.typ	typst/parts/appendix-a.typ
M	typst/parts/bibliography.typ
M	typst/parts/conclusion.typ
M	typst/parts/intro/development.typ
M	typst/parts/intro/goal-tasks.typ
M	typst/parts/intro/novelty.typ
M	typst/parts/intro/positions.typ
M	typst/parts/intro/significance.typ
M	typst/parts/introduction.typ
M	typst/parts/section1/02-history-languages.typ
M	typst/parts/section1/03-improvement-approaches.typ
M	typst/parts/section1/04-productivity.typ
M	typst/parts/section1/06-abstraction-levels.typ
M	typst/parts/section1/13-method-support.typ
M	typst/parts/section1/14-decomposition.typ
M	typst/parts/section2/02-knowledge-model.typ
M	typst/parts/section2/04-transformations.typ
M	typst/parts/section2/05-formal-properties.typ
M	typst/parts/section2/06-summary.typ
M	typst/parts/section3.typ
M	typst/parts/section3/01-co-design.typ
M	typst/parts/section3/02-llm-integration.typ
M	typst/parts/section3/03-verification.typ
M	typst/parts/section3/04-automation.typ
A	typst/parts/section3/05-guarded-process.typ
D	typst/parts/section3/05-summary.typ
A	typst/parts/section3/06-summary.typ
M	typst/parts/section4.typ
M	typst/parts/section4/01-architecture.typ
M	typst/parts/section4/02-components.typ
M	typst/parts/section4/03-operational.typ
M	typst/parts/section4/04-evaluation.typ
M	typst/parts/section4/05-case-study.typ
M	typst/parts/section4/08-summary.typ
M	typst/stats.json
M	typst/template.typ
A	docs/progress/defense-readiness-report-2026-11-14.md
```

Коммит приёмки дополнительно обновляет этот отчёт, журнал прогресса,
`CLAUDE.md`, журнал сессии и актуальные DOCX.

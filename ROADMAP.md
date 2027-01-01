# Дорожная карта развития диссертационного проекта

Актуальный статус на **30 декабря 2026 г.** (репозиторий `stden/disser`).

## Выполненные ключевые вехи

- [x] **Полный текст диссертации и автореферат (Typst ГОСТ Р 7.0.11-2011):** главы 1–4, введение, заключение, приложение А, автореферат на **20 стр.**, **27** векторных схем, актуальная библиография 2021–2026 гг. (включая поздние работы 2026 г. по ПОЯ, декодированию и Lean 4).
- [x] **Формальная модель и машинная верификация на Lean 4 (`lean/`):** доказаны утверждения 1–5 и леммы 1–3, контракты алгоритма `Generate`, 7 механизмов и 4 границы применимости ПОЯ, а также алгоритмы вывода и обучения LLM (BPE, внимание, KV-кэш, LoRA, DPO, GRPO, связка RLVR с валидатором ПОЯ) без `sorry` и пользовательских аксиом.
- [x] **Воспроизводимый вычислительный эксперимент (`experiment/`):** 264 сохранённых прогона (серия 1 и серия 2), анализ чувствительности двух краевых соглашений, двусторонний текстовый синтаксис ADSL-K и замер лексической компактности (41 артефакт защищён SHA-256).
- [x] **Самопроверка, 100 % покрытие тестами и мутационный анализ:** `python3 -m tools.thesis_dsl --check` (0 нарушений), `check_typst.py --strict` (0 ошибок и предупреждений), `pytest` (258+ тестов, **100 %** покрытие `tools, bdd, presentation`), 410+ русских BDD-сценариев и **20/20** обнаруженных мутаций (`bdd.mutations`), детерминированный генератор отчёта `tools/metrics_report.py`.
- [x] **Сборка PDF, DOCX, презентации ПОЯ и генерация изображений:** `./scripts/build_dist.sh` собирает `disser.pdf`, `autoref.pdf`, `build/*.docx`, `presentation/disser-presentation.pdf` + 20 слайдов SVG/PNG + `preview.png`, а также `ПОЯ.ppt` и `ПОЯ.pdf` (`build/ПОЯ.pdf`, 55 слайдов) из модульных Typst-исходников `presentation/poya/` с помощью чистого Rust-компилятора `tools/typst2ppt` (с сохранением 41 исходного изображения и 24 новых SVG/PNG-иллюстраций) через `./scripts/build_ppt.sh`; обновлены workflows CI (`.github/workflows/build.yml`, `tests.yml`, `lint.yml`).
- [x] **Автоматическая генерация комплекта бумаг аспирантуры и защиты (21 документ):** `defense_materials/dossier_config.json` + `tools/thesis_dsl/dossier.py` + `./scripts/build_dossier.sh` формируют 21 структурированный документ (`A01–A08`, `B01–B11`, `C01–C02`) в Markdown (`defense_materials/generated/`) и 44 PDF/DOCX-артефакта в `build/dossier/`.
- [x] **Анализ радикальных и нетрадиционных парадигм программирования:** добавлены 10 новых проверенных источников (`250` в каталоге), новый подраздел [`typst/parts/section1/13a-radical-paradigms.typ`](typst/parts/section1/13a-radical-paradigms.typ) и исследовательский обзор [`docs/research/crazy-programming-ideas-2026.md`](docs/research/crazy-programming-ideas-2026.md).

## Варианты дальнейшего развития диссертации (GitHub Issues)

Дальнейшая программа исследований и развития инструментария зафиксирована в [GitHub Issues](https://github.com/stden/disser/issues) и [docs/github_issues.md](docs/github_issues.md):

| Трек | Задачи / гипотезы | Issue |
|---|---|---|
| Изоляция полноты текста | Контрольная серия `K_B_glossary_full` vs `K_C_dsl` (`GLOSSARY_FULL.md`) | [#11](https://github.com/stden/disser/issues/11) (`H6`) |
| Прямая генерация ПОЯ | Прямая генерация текстового `ADSL-K` vs JSON AST (`wall_s`, токены, стоимость) | [#12](https://github.com/stden/disser/issues/12) (`H7`) |
| Эскалация неоднозначности | Точность и полнота `Inspect` / `Ask` при намеренных пробелах `Amb_B` | [#13](https://github.com/stden/disser/issues/13) (`H8`) |
| Ремонт и декодирование | Схождение ремонта по журналу нарушений и метамодельное декодирование | [#14](https://github.com/stden/disser/issues/14) (`H9`) |
| Межвендорный перенос | Воспроизводимость на независимых и открытых семействах LLM (`holdout`) | [#15](https://github.com/stden/disser/issues/15) (`H10`) |
| Исследование с людьми | Перекрёстный эксперимент рецензирования (8–12 пар, дефекты, NASA-TLX) | [#16](https://github.com/stden/disser/issues/16) (`H11`) |
| Проекты и обучение | Инкрементальное выделение ПОЯ на серии проектов и учебный практикум | [#17](https://github.com/stden/disser/issues/17) (`H12`) |
| Инструментальная платформа | Адаптеры MPS / Xtext / Langium и редактор разрешимого фрагмента ЛПП | [#18](https://github.com/stden/disser/issues/18) |
| Верификация и RLVR | Lean 4 job в CI, доказательство дешугаринга ADSL-K и стенд RLVR | [#19](https://github.com/stden/disser/issues/19) |
| Публикации и права | 3 статьи ВАК ([8 тем и 13 журналов 2.3.1](docs/vak-publications-plan.md)), SLE/MODELS и заявки Роспатента | [#20](https://github.com/stden/disser/issues/20) |

## Дальний исследовательский горизонт: нетрадиционные и радикальные парадигмы программирования

В главе~1 ([`typst/parts/section1/13a-radical-paradigms.typ`](typst/parts/section1/13a-radical-paradigms.typ)) и аналитическом обзоре [`docs/research/crazy-programming-ideas-2026.md`](docs/research/crazy-programming-ideas-2026.md) зафиксированы **8 научно обоснованных прорывных направлений** (пластичное/эфемерное ПО, Wake-Sleep синтез ПОЯ в DreamCoder, эволюция кода и агентов AlphaEvolve / Darwin Gödel Machine, компилируемые LLM-графы DSPy и дифференцируемая логика Scallop, обратимые вычисления Janus, термодинамические вычисления Мелансона, компиляция спецификаций в генные цепи Cello / ДНК-кинетику и гомотопическая теория типов HoTT) и **4 поисковых горизонтных концепта** (*Multiverse Spec Debugging*, теоретико-игровые компиляторы, стигмергические кодовые базы и zero-syntax петли «намерение → контрпример») со списком фальсифицируемых вопросов `R1`–`R6`.

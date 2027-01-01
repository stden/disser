# Диссертация: модели и методы компьютерной поддержки взаимодействия эксперта и программиста

Исходные тексты диссертации и автореферата (Typst), схем, воспроизводимого
вычислительного эксперимента, формальной верификации на Lean 4 и инструментов проверки.

## Сборка PDF, DOCX и генерация изображений

```bash
./scripts/build_typst.sh   # Python-DSL → схемы SVG/PNG + build/disser.pdf + typst/stats.json
./scripts/autoref.sh       # автореферат → build/autoref.pdf
./scripts/build_docx.sh    # DOCX диссертации и автореферата (build/*.docx)
./scripts/build_ppt.sh     # Typst + Rust typst2ppt → ПОЯ.ppt, build/ПОЯ.pdf, ПОЯ.pdf, PNG и превью
./scripts/build_dossier.sh # 21 документ аспирантуры и защиты → defense_materials/generated/, build/dossier/*.{pdf,docx}
./scripts/build_dist.sh    # полная сборка: disser.pdf, autoref.pdf, DOCX, presentation/, ПОЯ.pdf, dossier и PNG
python3 presentation/build.py  # 20 слайдов презентации защиты (SVG, PDF, PNG, preview.png)
```

Требуются `typst` 0.15.1, Rust (`cargo`), шрифт Times New Roman (`msttcorefonts`), `pandoc`, `libreoffice-impress`, `pdftoppm` (`poppler-utils`) и `imagemagick`; зависимости CI ставит `./scripts/ci_deps.sh`.

## Проверки и тесты

```bash
python3 tools/check_typst.py --strict   # согласованность текста, ссылок и библиографии
python3 -m tools.thesis_dsl --check     # декларативные правила и генерация метрик/проекций
python3 tools/metrics_report.py --output docs/metrics-report.md  # отчёт по всем метрикам
python3 -m bdd.inventory                # карта BDD-покрытия формул и контрактов
sh scripts/test_bdd.sh --quick          # 410+ русских BDD-сценариев
pytest -q                               # 258+ тестов (100 % покрытие tools, bdd, presentation)
python3 -m bdd.mutations                # 20/20 мутационных проверок
```

Для верификации формальных доказательств (каталог `lean/`): `cd lean && lake build && lake env lean Disser/Tests.lean && lake env lean Disser/AxiomAudit.lean`.

## Структура репозитория

| Путь | Назначение |
|---|---|
| `typst/disser.typ`, `typst/autoref.typ` | главные файлы диссертации и автореферата |
| `typst/template.typ`, `typst/metadata.typ` | оформление по ГОСТ (диссертация и автореферат) и метаданные |
| `typst/parts/` | введение (`intro/` — общее с авторефератом), главы 1–4, заключение, сокращения, литература |
| `typst/autoref/` | обложка, общая характеристика, содержание глав, заключение и публикации автореферата |
| `typst/figures/` | исходники векторных схем и их PNG/SVG-экспорт |
| `typst/stats.json` | объём диссертации (`pages`, `figures`, `tables`, `sources`) из `tools/export_stats.py` |
| `presentation/` | 20-слайдовая презентация защиты (SVG-диаграммы, PDF, PNG слайдов, `preview.png`) и исходники `presentation/poya/` (55 слайдов `ПОЯ.ppt`) |
| `ПОЯ.ppt`, `tools/typst2ppt/`, `scripts/build_ppt.sh` | презентация из 55 слайдов на Typst (`presentation/poya/poya.typ`), компилятор на Rust `typst2ppt` и сборка `ПОЯ.ppt`, `ПОЯ.pdf` и `build/ppt_slides/*.png` |
| `lean/` | машинная формализация на Lean 4 (главы 1–4, 7 механизмов и 4 границы ПОЯ, LLM/RLVR) |
| `experiment/` | воспроизводимый вычислительный эксперимент (ADSL/ADSL-K, `sample`/`holdout`, протоколы H1–H12) |
| `specs/dissertation/model.json` | декларативная модель диссертации, статусов обоснований и трассировки |
| `features/`, `bdd/` | русские BDD-сценарии Behave, адаптеры, карта покрытия и мутационная кампания |
| `tools/`, `tests/` | `thesis_dsl`, `metrics_report.py`, `check_typst.py`, `pandoc_preprocess.py` и автотесты |
| `scripts/` | сценарии сборки (`build_dist.sh`, `build_typst.sh`, `build_ppt.sh`, `ci.sh`, `test_bdd.sh`) |
| `docs/` | отчёты (`metrics-report.md`), [план публикаций ВАК 2.3.1](docs/vak-publications-plan.md), обзоры (в т.ч. [радикальные парадигмы программирования](docs/research/crazy-programming-ideas-2026.md)), журналы прогресса и список [GitHub Issues](docs/github_issues.md) |
| `defense_materials/` | редактируемый конфиг `dossier_config.json`, автогенерируемый комплект [`generated/`](defense_materials/generated/INDEX.md) (21 документ) и черновики Роспатента/актов |
| `build/` | скомпилированные PDF, DOCX (`build/*.docx` хранятся в git), слайды PNG и пакет `dossier/` |

План дальнейшего развития — в [ROADMAP.md](ROADMAP.md) и [docs/github_issues.md](docs/github_issues.md); правила работы — в [AGENTS.md](AGENTS.md); журнал сессий — в [CLAUDE.md](CLAUDE.md).

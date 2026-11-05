# Диссертация: модели и методы компьютерной поддержки взаимодействия эксперта и программиста

Исходные тексты диссертации и автореферата (Typst), схем, воспроизводимого
вычислительного эксперимента и инструментов проверки.

## Сборка

```bash
./scripts/build_typst.sh   # схемы + диссертация → build/disser.pdf; объём для автореферата → typst/stats.json
./scripts/autoref.sh       # автореферат → build/autoref.pdf
./scripts/build_dist.sh    # PDF и DOCX диссертации и автореферата; копии disser.pdf, autoref.pdf в корне
python3 tools/check_typst.py         # линтер согласованности текста и списка литературы
python3 tools/test_check_typst.py    # тесты линтера
```

Требуются `typst` 0.14, шрифт Times New Roman и `pandoc` (DOCX); для CI зависимости ставит `scripts/ci_deps.sh`.

## Структура

| Путь | Назначение |
|---|---|
| `typst/disser.typ` | главный файл диссертации |
| `typst/template.typ`, `typst/metadata.typ`, `typst/titlepage.typ` | оформление по ГОСТ (диссертация и автореферат), метаданные, титульный лист |
| `typst/parts/` | введение, главы 1–4 (`sectionN.typ` — обёртка главы, `sectionN/*.typ` — подразделы), заключение, сокращения, литература |
| `typst/parts/intro/` | элементы введения, общие с авторефератом (актуальность, цель и задачи, новизна, положения и др.) |
| `typst/autoref.typ`, `typst/autoref/` | автореферат: обложка, общая характеристика (из `parts/intro/`), содержание глав, заключение, публикации |
| `typst/stats.json` | объём диссертации (страницы, рисунки, таблицы, источники) — порождается `tools/export_stats.py` |
| `typst/figures/` | схемы и диаграммы (cetz/fletcher → SVG для PDF, PNG для DOCX); `style.typ` — общее оформление |
| `experiment/` | вычислительный эксперимент: ПОЯ ADSL/ADSL-K, задачи, стенд, данные, результаты, протокол (`experiment/README.md`) |
| `tools/` | линтер `check_typst.py`, статистика `doc_stats.py`, объём для автореферата `export_stats.py`, препроцессор DOCX `pandoc_preprocess.py` |
| `scripts/` | сборка (`build_typst.sh`, `build_figures.sh`, `autoref.sh`, `build_docx.sh`, `build_dist.sh`), CI (`ci_deps.sh`, `ci.sh`) |
| `docs/` | вспомогательные материалы |
| `codev/` | методология Codev: спецификации, планы, обзоры |
| `build/` | результаты сборки (`disser.pdf`, `disser.docx`, `autoref.pdf`, `autoref.docx`) |

Правила работы с репозиторием — в [AGENTS.md](AGENTS.md); журнал сессий и решений — в [CLAUDE.md](CLAUDE.md).

# Диссертация: модели и методы компьютерной поддержки взаимодействия эксперта и программиста

Исходные тексты диссертации (Typst), автореферата (LaTeX), схем, воспроизводимого
вычислительного эксперимента и инструментов проверки.

## Сборка

```bash
./scripts/build_typst.sh   # схемы + диссертация → build/disser.pdf
./scripts/build_dist.sh    # PDF и DOCX диссертации и автореферата; копии disser.pdf, autoref.pdf в корне
python3 tools/check_typst.py         # линтер согласованности текста и списка литературы
python3 tools/test_check_typst.py    # тесты линтера
```

Требуются `typst` 0.14, шрифт Times New Roman, `pdflatex` (автореферат) и `pandoc` (DOCX).

## Структура

| Путь | Назначение |
|---|---|
| `typst/disser.typ` | главный файл диссертации |
| `typst/template.typ`, `typst/metadata.typ`, `typst/titlepage.typ` | оформление по ГОСТ, метаданные, титульный лист |
| `typst/parts/` | введение, главы 1–4 (`sectionN.typ` — обёртка главы, `sectionN/*.typ` — подразделы), заключение, сокращения, литература |
| `typst/figures/` | схемы и диаграммы (cetz/fletcher → SVG для PDF, PNG для DOCX); `style.typ` — общее оформление |
| `autoref.tex`, `metadata.tex` | автореферат (LaTeX) |
| `experiment/` | вычислительный эксперимент: ПОЯ ADSL/ADSL-K, задачи, стенд, данные, результаты, протокол (`experiment/README.md`) |
| `tools/` | линтер `check_typst.py`, статистика `doc_stats.py`, препроцессор DOCX `pandoc_preprocess.py` |
| `scripts/` | сборка (`build_typst.sh`, `build_figures.sh`, `build_docx.sh`, `build_dist.sh`, `autoref.sh`) |
| `docs/` | вспомогательные материалы |
| `codev/` | методология Codev: спецификации, планы, обзоры |
| `build/` | результаты сборки (`disser.pdf`, `disser.docx`, `autoref.pdf`) |

Правила работы с репозиторием — в [AGENTS.md](AGENTS.md); журнал сессий и решений — в [CLAUDE.md](CLAUDE.md).

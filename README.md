# Диссертационный проект

Репозиторий содержит исходные файлы диссертации, автореферата и вспомогательных материалов. Все документы собираются с помощью LaTeX.

## Быстрый старт для контрибьюторов
- Ознакомьтесь с [руководством по репозиторию](AGENTS.md).
- Работайте в UTF-8 и проверяйте сборку перед коммитом.

## Структура репозитория

### Основные каталоги
| Путь          | Назначение |
|---------------|------------|
| `chapters/`   | Главы диссертации, разбитые по разделам. |
| `parts/`      | Текстовые фрагменты, на которые разнесены крупные разделы. |
| `images/`     | Иллюстрации и схемы, подключаемые в LaTeX. |
| `references/` | Справочные материалы и источники. |
| `scripts/`    | Скрипты для сборки документов. |
| `build/`      | Целевая папка для собранных PDF (не версионируется). |

### Ключевые документы
- `dissertation.tex`, `dissertation_.tex` — основные варианты диссертации.
- `autoref.tex`, `autorefq.tex` — версии автореферата.
- `titlepage.tex` — титульный лист.
- `section1*.tex` … `section4*.tex` — главы в каталоге `chapters/`, каждая поддерживает несколько редакций (`.tex`, `_.tex`, `q.tex`).

### Дополнительные материалы
- `block_diagram*.tex`, `table.tex` — схемы и табличные данные.
- `segments_iis.tex`, `str_*.tex` — вспомогательные разделы и приложения.
- `docs/`, `images/*.png|*.jpg` — сопутствующие документы и графика.

## Сборка PDF-файлов

### Базовые команды
Все результирующие файлы сохраняются в `build/`:

```bash
pdflatex -output-directory=build dissertation.tex
pdflatex -output-directory=build autoref.tex
pdflatex -output-directory=build block_diagram.tex
```

### Полная сборка
```bash
mkdir -p build
pdflatex -output-directory=build dissertation.tex
pdflatex -output-directory=build dissertation_.tex
pdflatex -output-directory=build autoref.tex
pdflatex -output-directory=build autorefq.tex
pdflatex -output-directory=build block_diagram.tex
pdflatex -output-directory=build block_diagram2.tex
```

### Скрипты автоматизации
- Linux: `./scripts/build_all.sh`, `./scripts/d.sh`, `./scripts/autoref.sh`, `./scripts/autorefq.sh`, `./scripts/block_diagram*.sh`.
- Windows: `scripts\\build_all.cmd`, `scripts\\r.bat`, `scripts\\a.cmd`, `scripts\\d.cmd`, `scripts\\update.cmd`.

## Инструменты профилирования

В каталоге [`tools/`](tools) расположен CLI-инструмент `disser-profiler` на Rust. Он помогает быстро выявлять «тяжёлые» файлы и директории, а также строит сводку по расширениям. Для запуска используйте:

```bash
cd tools
cargo run --release -- --top 15 ..
```

Ключ `--top` задаёт количество выводимых горячих точек, `--no-lines` отключает подсчёт строк ради максимальной скорости, а `--hidden` включает скрытые файлы. Перед коммитом можно выполнить `cargo test` для проверки внутренних функций форматирования.

## Известные проблемы
- **Переполнение в `dissertation.tex`** — проверьте параметры полей и размер текста (строки 22–23).
- **Кодировка `dissertation_.tex`** — сохраняйте файл в UTF-8 без BOM.
- **Неопределённые ссылки в `autoref*.tex`** — повторите сборку и убедитесь в корректности меток.

## Тематика исследования
Работа посвящена конфигурированию информационных систем и применению предметно-ориентированных языков (Domain-Specific Languages, DSL) для их проектирования и сопровождения.

## Миграция
Перестройка структуры проекта описана в документе [MIGRATION.md](MIGRATION.md); следуйте ему при обновлении существующих материалов.

## Testing

- Repository-wide testing/TDD guide: `TESTING_TDD_GUIDE.md`

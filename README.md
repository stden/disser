# Диссертационный проект

Данный репозиторий содержит исходные файлы для диссертации, автореферата и сопутствующих материалов. Проект использует LaTeX для создания PDF-документов диссертации и автореферата.

## Структура проекта

Проект организован в следующие директории:

```
/
├── chapters/      # Главы диссертации
├── images/        # Изображения и диаграммы
├── scripts/       # Скрипты сборки для разных платформ
├── references/    # Справочные материалы и источники
├── build/         # Директория для собранных PDF файлов
└── ...            # Корневые файлы проекта
```

### Основные файлы диссертации
- `dissertation.tex` - Основной файл диссертации
- `dissertation_.tex` - Альтернативная версия диссертации
- `autoref.tex` - Автореферат диссертации
- `autorefq.tex` - Альтернативная версия автореферата
- `titlepage.tex` - Титульная страница

### Разделы диссертации (директория `chapters/`)
- `section1.tex`, `section1_.tex`, `section1q.tex` - Первая глава диссертации (разные версии)
- `section2.tex`, `section2_.tex`, `section2q.tex` - Вторая глава диссертации
- `section3.tex`, `section3_.tex`, `section3q.tex` - Третья глава диссертации
- `section4.tex`, `section4_.tex`, `section4q.tex` - Четвертая глава диссертации

### Дополнительные материалы
- `block_diagram.tex`, `block_diagram2.tex` - Блок-схемы и диаграммы
- `table.tex` - Таблицы для диссертации
- `segments_iis.tex`, `str_1.tex`, `str_2.tex`, `str_last.tex` - Дополнительные разделы

### Справочные материалы (директория `references/`)
- `dsl_sources.tex` - Источники информации по теме предметно-ориентированных языков (DSL)

### Изображения и ресурсы (директория `images/`)
- `*.png`, `*.jpg` - Изображения, используемые в диссертации
- Папка `docs/` - Дополнительные документы и презентации (`.docx`, `.doc`, `.ppt`)

### Скрипты сборки (директория `scripts/`)
- `autoref.sh`, `autorefq.sh` - Скрипты для сборки автореферата
- `block_diagram.sh`, `block_diagram2.sh` - Скрипты для сборки блок-схем
- `a.cmd`, `d.cmd`, `r.bat`, `update.cmd` - Командные файлы для Windows
- `d.sh` - Скрипт для сборки в Linux

## Сборка PDF-файлов

Все собранные PDF файлы помещаются в директорию `build/`. Если директории не существует, она будет создана автоматически скриптами сборки.

### Сборка основной диссертации
```bash
pdflatex -output-directory=build dissertation.tex
```

### Сборка автореферата
```bash
pdflatex -output-directory=build autoref.tex
```

### Сборка блок-схем
```bash
pdflatex -output-directory=build block_diagram.tex
pdflatex -output-directory=build block_diagram2.tex
```

### Полная сборка всех PDF
```bash
# Создаем директорию для сборки, если она не существует
mkdir -p build

# Собираем все PDF файлы
pdflatex -output-directory=build dissertation.tex
pdflatex -output-directory=build dissertation_.tex
pdflatex -output-directory=build autoref.tex
pdflatex -output-directory=build autorefq.tex
pdflatex -output-directory=build block_diagram.tex
pdflatex -output-directory=build block_diagram2.tex
```

### Использование скриптов сборки

#### Новые универсальные скрипты сборки
Для удобства были созданы универсальные скрипты сборки всех PDF файлов:

```bash
# В Linux
./scripts/build_all.sh

# В Windows
scripts\build_all.cmd
```

#### Существующие скрипты сборки
```bash
# В Linux
./scripts/d.sh
./scripts/autoref.sh
./scripts/autorefq.sh
./scripts/block_diagram.sh
./scripts/block_diagram2.sh

# В Windows
scripts\r.bat
scripts\a.cmd
scripts\d.cmd
scripts\update.cmd
```

## Известные проблемы и их решения

### Ошибки переполнения в dissertation.tex
В файле `dissertation.tex` (строки 22-23) возникают ошибки переполнения, связанные с форматированием. Рекомендуется проверить параметры полей страницы и размер текста.

### Проблемы с кодировкой UTF-8
Файл `dissertation_.tex` может вызывать проблемы с кодировкой UTF-8. Убедитесь, что файл сохранен в кодировке UTF-8 без BOM.

### Неопределенные ссылки
В файлах `autoref.tex` и `autorefq.tex` могут возникать неопределенные ссылки. Для их исправления требуется повторная сборка или проверка правильности меток сносок и ссылок.

## Тема исследования

Данная диссертация посвящена исследованию информационных систем, их конфигурации и использованию предметно-ориентированных языков (Domain-Specific Languages, DSL) для решения задач в этой области.

## Миграция на новую структуру проекта

Проект был реорганизован для улучшения структуры и упрощения работы с файлами. Информация о том, как обновить существующие файлы для работы с новой структурой проекта, доступна в файле [MIGRATION.md](MIGRATION.md).
# CLAUDE.md

Руководство для Claude Code (claude.ai/code) по работе с репозиторием.

Тема диссертации: «Модели и методы компьютерной поддержки взаимодействия эксперта и программиста в рамках отдельной предметной области».

Все документы — на русском языке.

## Правила

- Правила работы с текстом, структурой, схемами, литературой и экспериментом — в [AGENTS.md](AGENTS.md).
- **Все промпты пользователя и итоги их выполнения фиксируются в журнале** `docs/journal/<год>-<месяц>.md` (текущий — [2026-10](docs/journal/2026-10.md)); после каждого изменения — коммит.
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

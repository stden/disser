# Презентация ПОЯ (`ПОЯ.ppt`) на базе Typst и Rust

Модульные редактируемые исходники презентации (55 слайдов, формат 4:3, `720 × 540 pt`) на Typst и их графические ресурсы.

## Структура каталога

- `poya.typ` — главный файл презентации, подключает тему и 4 раздела.
- `theme.typ` — оформление (тема Ocean, макрос `#poya-slide` с метаданными `<poya-slide>`, карточки, списки и рамки иллюстраций).
- `parts/01-ai-and-levels.typ` — слайды 1–14 (титул, ИИ, уровни и классификации языков).
- `parts/02-dsl-foundations.typ` — слайды 15–28 (определение ПОЯ, требования к ПО, виды, подходы к созданию, компиляция, «Журнал в журнале»).
- `parts/03-dynamic-geometry.typ` — слайды 29–36 (часть II: динамическая геометрия, интерфейсы учителя/ученика, модули).
- `parts/04-delphi-mps-geogebra.typ` — слайды 37–55 (Delphi, практикум в JetBrains MPS, GeoGebra, итог).
- `generate_figures.py` — генератор 21 векторной SVG-схемы в `media/generated/`.
- `media/legacy/` — 41 сохранённое изображение из исходной презентации (`ocean-bg.jpg` и 40 растровых кадров/скриншотов).
- `media/generated/` — 21 векторная SVG-схема и 3 тематических растровых иллюстрации (`hero-part1-dsl.png`, `hero-part2-geometry.png`, `hero-geogebra.png`).

## Сборка

Из корня репозитория:

```bash
./scripts/build_ppt.sh
```

Скрипт генерирует SVG-схемы, собирает компилятор на Rust (`tools/typst2ppt/`) и компилирует `presentation/poya/poya.typ` в `ПОЯ.ppt`, `build/ПОЯ.pdf`, `ПОЯ.pdf`, `build/ppt_slides/slide-*.png`, `build/ppt_preview.png` и `build/poya_ppt_manifest.json`.

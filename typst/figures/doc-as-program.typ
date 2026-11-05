// Принцип «документ как программа» в пилотном проекте (раздел 4.5).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let small(t) = text(size: 8.5pt)[#t]

#diagram(
  spacing: (12mm, 6mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0.5), width: 46mm, fill: soft, name: <sp1>, [*Предметные спецификации* \ #small[наборы данных и конвейеры (`data_specs`), диаграммы (`chart_specs`), реестр метрик, источники данных]]),
  node((0, 2.0), width: 46mm, fill: soft, name: <sp2>, [*Нормативные спецификации* \ #small[структура и оформление квалификационной работы, правила нормоконтроля]]),

  node((1, 1.25), width: 42mm, name: <gen>, [*Интерпретаторы и генераторы* \ #small[`data_runtime`, `regen_from_spec` (`--apply`, `--diff`), сценарии `compute_*`]]),

  node((2, 0), width: 40mm, name: <o1>, small[код и данные аналитического дашборда; в коде — помеченные блоки `spec:start` / `spec:end`]),
  node((2, 0.85), width: 40mm, name: <o2>, small[текст работы: числа и таблицы из порождаемых файлов `generated-*.typ`]),
  node((2, 1.7), width: 40mm, name: <o3>, small[презентация, справочные материалы]),
  node((2, 2.55), width: 40mm, name: <o4>, small[автоматические проверки и нормоконтроль]),

  edge(<sp1>, <gen>, "-|>"), edge(<sp2>, <gen>, "-|>"),
  edge(<gen>, <o1>, "-|>"), edge(<gen>, <o2>, "-|>"), edge(<gen>, <o3>, "-|>"), edge(<gen>, <o4>, "-|>"),

  node((1, 3.4), width: 110mm, stroke: 0.7pt + accent, name: <ci>,
    small[*непрерывная интеграция:* `regen_from_spec --check` — расхождение помеченного блока кода со спецификацией обнаруживается, `--apply` восстанавливает блок; файлы `generated-*.typ` пересобираются целиком]),
  edge(<o4>, <ci>, "-|>", stroke: (paint: accent)),
)

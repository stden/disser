// Схема вычислительного эксперимента (раздел 4.4).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let human = rgb("#fbeeee")
#let small(t) = text(size: 8.5pt)[#t]

#diagram(
  spacing: (16mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 5pt,

  node((0, 0.5), width: 34mm, fill: soft, name: <task>, [*Задача эксперта* \ #small[серия 1: 12 полных формулировок \ серия 2: 10 кратких]]),
  node((0, 2), width: 34mm, name: <sample>, [*Образец данных* \ #small[12 регионов, 2019–2023]]),

  node((1.25, 0), width: 50mm, name: <c1>, small[*1A* Python · *1B* Markdown-спецификация + Python · *1C* ПОЯ ADSL + валидатор]),
  node((1.25, 1), width: 50mm, fill: soft, name: <c2>, small[*2A* без знания · *2B* глоссарий + Python · *2C* знание в ПОЯ ADSL-K]),
  node((1.25, 2), width: 50mm, stroke: (dash: "dashed"), name: <kn>, small[*реестр знания эксперта* → глоссарий и описание ADSL-K (одно содержание — две формы)]),

  node((2.5, 0.5), width: 38mm, name: <agent>, [*Агент Claude Code* \ #small[Haiku 4.5, Sonnet 5.5; 2~повтора; ≤30 шагов; без пользовательских настроек]]),
  node((2.5, 2), width: 38mm, fill: human, name: <eval>, [*Автоматическая оценка* \ #small[исполнение на скрытых данных (15 регионов, граничные случаи) и сравнение с эталоном]]),

  edge(<task>, <c1>, "-|>"),
  edge(<task>, <c2>, "-|>"),
  edge(<kn>, <c2>, "-|>", stroke: (dash: "dashed")),
  edge(<c1>, <agent>, "-|>"),
  edge(<c2>, <agent>, "-|>"),
  edge(<sample>, (0.62, 2.62), (2.5, 2.62), "-", stroke: (paint: muted, dash: "dotted")),
  edge(<agent>, <eval>, "-|>", label: small[артефакт], label-side: left),
)
#v(1mm)
#align(center, text(size: 9pt, fill: muted)[264 прогона; протокол и гипотезы каждой серии зафиксированы в репозитории до её запуска])

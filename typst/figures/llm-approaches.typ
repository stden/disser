// Систематизация подходов к применению языковых моделей в программировании (раздел 1.7).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let small(t) = text(size: 8.5pt)[#t]
#let dsl = rgb("#fbeeee")

#diagram(
  spacing: (8mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 5pt,

  node((1.5, -0.75), stroke: none, text(weight: "bold")[Режимы взаимодействия — по росту автономии модели]),
  node((0, 0), width: 32mm, fill: soft, name: <m1>, [*автодополнение* \ #small[продолжение кода в редакторе]]),
  node((1, 0), width: 32mm, fill: soft, name: <m2>, [*диалог* \ #small[вопрос — ответ, правки по запросу]]),
  node((2, 0), width: 32mm, fill: soft, name: <m3>, [*генерация по спецификации* \ #small[код по описанию задачи]]),
  node((3, 0), width: 32mm, fill: dsl, name: <m4>, [*агентный режим* \ #small[план → действие → проверка]]),
  edge(<m1>, <m2>, "-|>"), edge(<m2>, <m3>, "-|>"), edge(<m3>, <m4>, "-|>"),

  node((1.5, 1.05), stroke: none, text(weight: "bold")[Технические приёмы — применяются в любом режиме]),
  node((0, 1.85), width: 32mm, fill: dsl, name: <t1>, [*обогащение контекстом* \ #small[документы, онтология, RAG]]),
  node((1, 1.85), width: 32mm, name: <t2>, [*адаптация модели* \ #small[дообучение на предметных корпусах]]),
  node((2, 1.85), width: 40mm, fill: dsl, name: <t3>, [*структурированная* \ *генерация* \ #small[грамматика, типы]]),
  node((3, 1.85), width: 32mm, fill: dsl, name: <t4>, [*синтез с обратной связью* \ #small[исполнение, тесты]]),
  node((1, 3.0), width: 32mm, fill: dsl, name: <t5>, [*модель как рецензент* \ #small[проверка чужого кода]]),
  node((2, 3.0), width: 32mm, name: <t6>, [*массовые преобразования* \ #small[миграции, сопровождение]]),
)
#v(1mm)
#align(center, block(width: 150mm, text(size: 9pt, fill: muted)[розовым выделены режим и приёмы, на которые опирается предлагаемый подход: грамматика ПОЯ — ограничение генерации, онтология — контекст, интерпретатор и проверки — обратная связь]))

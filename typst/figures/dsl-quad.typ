// Схема формальной модели ПОЯ = <АС, КС, Сем, Огр> и ролей участников (раздел 1.5).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let human = rgb("#fbeeee")
#let small(t) = text(size: 8.5pt)[#t]

#diagram(
  spacing: (14mm, 10mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 36mm, fill: human, name: <exp>, [*Эксперт* \ #small[читает и пишет программы в привычной нотации]]),
  node((1, 0), width: 40mm, name: <cs>, [*КС* — конкретный синтаксис \ #small[текст, диаграмма, таблица, форма; несколько нотаций]]),
  node((1, 1), width: 40mm, fill: soft, name: <as>, [*АС* — абстрактный синтаксис \ #small[метамодель: концепты, атрибуты, отношения]]),
  node((2, 1), width: 38mm, name: <con>, [*Огр* — ограничения \ #small[корректность структуры, предметные правила; валидатор]]),
  node((1, 2), width: 40mm, name: <sem>, [*Сем* — семантика \ #small[интерпретатор или генератор]]),
  node((2, 2), width: 38mm, name: <res>, [*Результат* \ #small[исполнение, код, документы, проверки]]),
  node((0, 1.5), width: 36mm, fill: soft, name: <prog>, [*Программист* \ #small[проектирует АС, Сем и Огр — язык и его инфраструктуру]]),

  edge(<exp>, <cs>, "<|-|>"),
  edge(<cs>, <as>, "-|>", label: small[разбор или проекция], label-side: left),
  edge(<con>, <as>, "-|>", stroke: (paint: accent), label: text(size: 8.5pt, fill: accent)[проверяет], label-side: right),
  edge(<as>, <sem>, "-|>"),
  edge(<sem>, <res>, "-|>"),
  edge(<prog>, <as>, "-|>", stroke: (dash: "dashed")),
  edge(<prog>, <sem>, "-|>", stroke: (dash: "dashed")),
)

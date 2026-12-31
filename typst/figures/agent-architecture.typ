// Устройство кодового агента: модель, обвязка, среда, человек в контуре (раздел 1.8).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let human = rgb("#fbeeee")
#let small(t) = text(size: 8.5pt)[#t]

#diagram(
  spacing: (12mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 34mm, fill: human, name: <exp>, [*Эксперт* \ #small[намерение, предметные правила, приёмка по смыслу]]),
  node((0, 1.4), width: 34mm, fill: human, name: <prog>, [*Программист* \ #small[проектирует обвязку, рецензирует, одобряет необратимое]]),

  node((1.35, -0.1), stroke: none, name: <title>, text(size: 9.5pt, weight: "bold", fill: bar-main)[Обвязка агента]),
  node((1.35, 0.5), width: 40mm, fill: soft, name: <model>, [*Языковая модель* \ #small[цикл: план → действие → наблюдение]]),
  node((1.35, 1.3), width: 40mm, name: <ctx>, small[*направляющие:* инструкции (AGENTS.md), навыки, спецификации, ПОЯ]),
  node((1.35, 2.0), width: 40mm, name: <sens>, small[*сенсоры:* тесты, линтеры, типы, валидатор ПОЯ, рецензент]),
  node(enclose: (<title>, <model>, <ctx>, <sens>), stroke: 0.9pt + bar-main, inset: 8pt, name: <harness>),

  node((2.75, 0.2), width: 36mm, name: <tools>, [*Инструменты (MCP)* \ #small[файлы, терминал, браузер, данные, внешние сервисы]]),
  node((2.75, 1.3), width: 36mm, name: <env>, [*Среда* \ #small[репозиторий, данные, песочница с ограниченными правами]]),

  edge(<exp>, <harness>, "-|>", label: small[задача], label-side: left),
  edge(<prog>, <harness>, "-|>", label: small[настройка], label-side: right),
  edge(<model>, <tools>, "<|-|>"),
  edge(<tools>, <env>, "<|-|>"),
  edge(<env>, <sens>, "-|>", stroke: (paint: accent), label: text(size: 8.5pt, fill: accent)[обратная \ связь], label-side: left, label-pos: 0.35),
  edge(<sens>, (1.35, 2.85), (0, 2.85), <prog>, "-|>", stroke: (dash: "dashed"), label: small[результат на ворота одобрения], label-side: left),
)

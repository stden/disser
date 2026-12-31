// Схема системы преобразований T_{D→P}, T_{P→S}, T_{S→C} с пред- и постусловиями и журналом нарушений (раздел 2.4).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent

#show: fig-page

#let lvl(t, s) = [#text(weight: "bold")[#t] \ #text(size: 8.5pt)[#s]]
#let chk(t) = text(size: 8.3pt, fill: accent)[#t]

#diagram(
  spacing: (12mm, 4mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 30mm, fill: soft, name: <d>, lvl[$L_D$][онтология $G_D$]),
  node((1, 0), width: 30mm, fill: soft, name: <p>, lvl[$L_P$][сценарии]),
  node((2, 0), width: 30mm, fill: soft, name: <s>, lvl[$L_S$][метамодель ПОЯ]),
  node((3, 0), width: 30mm, name: <c>, lvl[Код][код, конфигурации]),

  edge(<d>, <p>, "-|>", label: text(size: 9pt)[$T_(D -> P)$]),
  edge(<p>, <s>, "-|>", label: text(size: 9pt)[$T_(P -> S)$]),
  edge(<s>, <c>, "-|>", label: text(size: 9pt)[$T_(S -> C)$]),

  node((0.5, 0.9), width: 34mm, stroke: none, chk[*pre:* концепты классифицированы \ *post:* каждая сущность и политика покрыты сценарием]),
  node((1.5, 0.9), width: 34mm, stroke: none, chk[*pre:* у сценария формализованы входы и выходы \ *post:* метамодель корректна]),
  node((2.5, 0.9), width: 34mm, stroke: none, chk[*pre:* метамодель прошла проверку \ *post:* код собирается, тесты проходят]),

  node((1.5, 2.25), width: 120mm, stroke: 0.7pt + accent, name: <log>,
    text(size: 9pt)[*Проверка ограничений* $phi in cal(L)$ над всей моделью → *журнал нарушений* $chevron.l$элемент, формула, статус, комментарий$chevron.r$ \
    генераторы: шаблоны, модель-в-текст, языковые модели — результат принимается только после проверки]),
  edge((0.5, 1.45), (0.5, 1.98), "-|>", stroke: (paint: accent)),
  edge((1.5, 1.45), (1.5, 1.98), "-|>", stroke: (paint: accent)),
  edge((2.5, 1.45), (2.5, 1.98), "-|>", stroke: (paint: accent)),
)

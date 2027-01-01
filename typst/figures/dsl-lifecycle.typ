// Схема жизненного цикла ПОЯ с участием эксперта (раздел 2.3).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent

#show: fig-page

#let st(n, t, who, lay) = [#text(weight: "bold")[#n. #t] \ #text(size: 8.5pt)[#who] \ #text(size: 8.5pt, fill: accent)[#lay]]

#diagram(
  spacing: (9mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 38mm, name: <s1>, st(1, [Инициализация], [роли и цели языка], [границы предметной области])),
  node((1, 0), width: 38mm, fill: soft, name: <s2>, st(2, [Анализ предметной области], [эксперт + ИИ-ассистент], [наполнение $L_D$])),
  node((2, 0), width: 38mm, fill: soft, name: <s3>, st(3, [Итеративное проектирование ПОЯ], [программист + эксперт], [$L_P$, $L_S$, связи $Phi$])),
  node((2, 1), width: 38mm, fill: soft, name: <s4>, st(4, [Тестирование и валидация], [эксперт проверяет смысл], [проверки, сценарные тесты])),
  node((1, 1), width: 38mm, fill: soft, name: <s5>, st(5, [Внедрение и сопровождение], [эволюция языка], [версии $Psi$])),

  edge(<s1>, <s2>, "-|>"),
  edge(<s2>, <s3>, "-|>"),
  edge(<s3>, <s4>, "-|>"),
  edge(<s4>, <s3>, "-|>", bend: -45deg, stroke: (paint: accent, dash: "dashed"), label: text(size: 8.5pt, fill: accent)[замечания \ эксперта], label-side: left),
  edge(<s4>, <s5>, "-|>"),
  edge(<s5>, <s2>, "-|>", stroke: (dash: "dashed"), label: text(size: 8.5pt)[изменение предметной области], label-side: left),
)

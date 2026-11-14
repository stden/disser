// Схема принципа «модель предлагает — разрешимая проверка решает» (утверждение 5) и анализа влияния (утверждение 4).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let human = rgb("#fbeeee")

#let transition = diagram(
  spacing: (18mm, 14mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 34mm, fill: soft, name: <st>, [*Состояние* $frak(M)_t$ \ #text(size: 9pt)[удовлетворяет $Phi_("hard")$]]),
  node((1, 0), width: 38mm, name: <gen>, [*Генератор* \ #text(size: 9pt)[языковая модель или человек предлагает изменение]]),
  node((2, 0), width: 40mm, fill: human, name: <chk>, [*Разрешимая проверка* \ #text(size: 9pt)[синтаксис и типы ПОЯ; $frak(M)_(t+1) ⊨ and.big Phi_("hard")$ (утв.~1, 2)]]),
  node((2, 1), width: 40mm, fill: soft, name: <acc>, [*Принять:* $frak(M)_(t+1)$ \ #text(size: 9pt)[инвариант сохранён (утв.~5)]]),
  node((1, 1), width: 38mm, stroke: 0.7pt + accent, name: <rej>, [*Отклонить* \ #text(size: 9pt)[журнал нарушений — обратная связь генератору]]),

  edge(<st>, <gen>, "-|>"),
  edge(<gen>, <chk>, "-|>"),
  edge(<chk>, <acc>, "-|>", label: text(size: 8.5pt)[выполнено], label-side: left),
  edge(<chk>, <rej>, "-|>", stroke: (paint: accent), label: text(size: 8.5pt, fill: accent)[нарушено], label-side: right),
  edge(<rej>, <gen>, "-|>", stroke: (paint: accent, dash: "dashed")),
  edge(<acc>, (2, 1.75), (0, 1.75), <st>, "-|>", stroke: (dash: "dashed"), label: text(size: 8.5pt)[следующий шаг], label-side: right),
)
#transition
#v(2mm)
#context align(center, block(width: measure(transition).width, align(center, text(size: 9pt, fill: muted)[проверяющий контур находится вне досягаемости генератора: генератор не может изменить ни $Phi_("hard")$, ни саму проверку])))

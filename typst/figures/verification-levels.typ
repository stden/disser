// Уровни верификации артефактов (раздел 3.3) и сквозная трассировка требование → конструкция → код → тест.
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let small(t) = text(size: 8.5pt)[#t]

#diagram(
  spacing: (8mm, 5mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 70mm, fill: soft, name: <l1>, [*1. Статический анализ модели* \ #small[изолированные узлы, конфликты типов, ограничения — на каждую правку]]),
  node((0, 1), width: 70mm, fill: soft, name: <l2>, [*2. Семантическая валидация сценариев* \ #small[эксперт задаёт ожидаемое поведение → тесты по сценариям]]),
  node((0, 2), width: 70mm, fill: soft, name: <l3>, [*3. Сравнение версий* \ #small[разность моделей; изменения обязательных требований → задачи участникам]]),
  node((0, 3), width: 70mm, fill: soft, name: <l4>, [*4. Интеграционные тесты* \ #small[сгенерированный код в окружении с заглушками внешних сервисов]]),
  edge(<l1>, <l2>, "-|>"), edge(<l2>, <l3>, "-|>"), edge(<l3>, <l4>, "-|>"),

  node((1.25, 0.15), width: 40mm, stroke: none, small[*вычислительные* проверки: дёшевы, точны, автоматизированы]),
  node((1.25, 1.0), width: 40mm, stroke: none, small[*предметные* проверки: требуют знания эксперта]),
  node((1.25, 2.9), width: 40mm, stroke: none, small[*исполнение* — «достоверный тест» (SemaPLC)]),

  node((0, 4.2), width: 115mm, stroke: 0.7pt + accent, name: <tr>,
    small[*сквозная трассировка в отчёте:* требование → конструкция ПОЯ → код → тест (утверждение 3: вычисляется в обе стороны)]),
  edge(<l4>, <tr>, "-|>", stroke: (paint: accent)),
)

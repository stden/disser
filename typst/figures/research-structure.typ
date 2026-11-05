// Структура исследования: проблема → цель → задачи → главы → результаты и их обоснование (введение).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let human = rgb("#fbeeee")
#let small(t) = text(size: 8.5pt)[#t]
#let badge(t, c) = box(inset: (x: 3pt, y: 1.5pt), radius: 2pt, fill: c, text(size: 7.5pt, fill: white)[#t])
#let proof = badge("доказательство", bar-main)
#let expt = badge("эксперимент", accent)
#let pilot = badge("пилот", muted)

#diagram(
  spacing: (7mm, 5mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 5pt,

  node((0, 0), width: 40mm, fill: human, name: <prob>, [*Проблема* \ #small[семантический разрыв между знанием эксперта и программной реализацией; ИИ-агенты усиливают его без формальной опоры]]),
  node((0, 1.5), width: 40mm, fill: soft, name: <goal>, [*Цель* \ #small[модели и методы компьютерной поддержки взаимодействия эксперта и программиста на основе ПОЯ и интеллектуальных агентов]]),
  edge(<prob>, <goal>, "-|>"),

  node((1, 0), width: 44mm, name: <c1>, [*Глава 1. Анализ* \ #small[история абстракции, ПОЯ, LLM и агенты, SDD, AI-DLC, эффективность подходов (2026)]]),
  node((1, 1), width: 44mm, name: <c2>, [*Глава 2. Модель $M$* \ #small[уровни $L_D, L_P, L_S$, отображения $Phi, Psi$, преобразования, 5 утверждений]]),
  node((1, 2), width: 44mm, name: <c3>, [*Глава 3. Методы* \ #small[совместное проектирование ПОЯ, интеграция LLM, верификация, автоматизация]]),
  node((1, 3), width: 44mm, name: <c4>, [*Глава 4. Платформа и оценка* \ #small[эталонная архитектура, эксперимент (264 прогона), пилотный проект]]),
  edge(<goal>, <c1>, "-|>"), edge(<goal>, <c2>, "-|>"), edge(<goal>, <c3>, "-|>"), edge(<goal>, <c4>, "-|>"),

  node((2.05, 0), width: 50mm, stroke: none, small[постановка задачи; выявлен сдвиг узкого места к спецификации]),
  node((2.05, 1), width: 50mm, name: <r1>, [*Положение 1* — модель $M$ \ #proof #pilot]),
  node((2.05, 2), width: 50mm, name: <r2>, [*Положения 2, 3* — методика и методы \ #proof #expt #pilot]),
  node((2.05, 3), width: 50mm, name: <r4>, [*Положение 4* — архитектура и форма передачи знания \ #expt #pilot]),
  edge(<c2>, <r1>, "-|>"), edge(<c3>, <r2>, "-|>"), edge(<c4>, <r4>, "-|>"),
)

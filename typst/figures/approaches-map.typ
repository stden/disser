// Карта подходов: форма передачи предметного знания × степень автономии ИИ (схематично, раздел 1.14).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, soft, accent, bar-main, bar-alt

#show: fig-page

#let xs = ("неявная: \n у эксперта, в диалоге", "текст: документы, \n инструкции агенту", "полуформальная \n спецификация", "формальная модель \n или язык")
#let ys = ("без ИИ", "подсказки", "диалог", "агент", "автономный агент, \n весь цикл")
// (подпись, x 0..3, y 0..4, группа: 0 — классические, 1 — ИИ 2021–2026, 2 — предлагаемый)
#let pts = (
  ([разработка по ТЗ], 1.0, 0.0, 0),
  ([платформы знаний], 1.15, 0.45, 0),
  ([4GL, low-code], 2.1, 0.55, 0),
  ([MDA, MBSE], 2.75, 0.9, 0),
  ([воркбенчи, ПОЯ], 3.05, 0.05, 0),
  ([автодополнение], 0.15, 1.0, 1),
  ([диалоговые ассистенты], 0.35, 2.0, 1),
  ([вайб-кодинг], 0.05, 3.05, 1),
  ([инженерия контекста], 1.1, 3.0, 1),
  ([фоновые агенты], 0.95, 3.9, 1),
  ([SDD: Kiro, Spec Kit], 2.0, 3.05, 1),
  ([Tessl], 2.25, 3.5, 1),
  ([AI-DLC], 1.95, 4.05, 1),
  ([верифицированная генерация (Dafny, Lean)], 3.55, 2.7, 1),
  ([*ПОЯ + агенты + разрешимая проверка*], 3.55, 3.8, 2),
)

#canvas(length: 1cm, {
  import draw: *
  let cw = 3.4
  let rh = 1.15
  let W = 4 * cw
  let H = 5 * rh
  rect((0, 0), (W, H), stroke: 0.6pt + ink, fill: none)
  for i in range(1, 4) { line((i * cw, 0), (i * cw, H), stroke: (paint: grid-ink, dash: "dashed")) }
  for j in range(1, 5) { line((0, j * rh), (W, j * rh), stroke: (paint: grid-ink, dash: "dashed")) }
  for (i, t) in xs.enumerate() { content((i * cw + cw / 2, -0.45), align(center, text(size: 8.5pt)[#t])) }
  for (j, t) in ys.enumerate() { content((-0.15, j * rh + rh / 2), anchor: "east", align(right, text(size: 8.5pt)[#t])) }
  content((W / 2, -1.2), text(size: 9.5pt, weight: "bold")[форма передачи предметного знания →])
  content((-2.6, H / 2), angle: 90deg, text(size: 9.5pt, weight: "bold")[автономия ИИ-исполнителя →])
  for (label, x, y, g) in pts {
    let px = x * cw + cw * 0.12
    let py = y * rh + rh * 0.5
    let col = (bar-alt, bar-main, accent).at(g)
    circle((px, py), radius: if g == 2 { 0.2 } else { 0.12 }, fill: col, stroke: none)
    let left = x > 2.4
    content((if left { px - 0.25 } else { px + 0.25 }, py), anchor: if left { "east" } else { "west" }, text(size: if g == 2 { 8.8pt } else { 8.3pt }, fill: if g == 2 { accent } else { ink })[#label])
  }
  // легенда
  let ly = H + 0.45
  circle((0.2, ly), radius: 0.12, fill: bar-alt, stroke: none)
  content((0.4, ly), anchor: "west", text(size: 8.5pt)[классические подходы])
  circle((4.2, ly), radius: 0.12, fill: bar-main, stroke: none)
  content((4.4, ly), anchor: "west", text(size: 8.5pt)[подходы с ИИ, 2021–2026])
  circle((8.6, ly), radius: 0.15, fill: accent, stroke: none)
  content((8.8, ly), anchor: "west", text(size: 8.5pt)[предлагаемый подход])
})
#v(1mm)
#align(center, text(size: 8.5pt, fill: muted)[положение подходов качественное; правый верхний угол — высокая автономия при формально проверяемом знании])

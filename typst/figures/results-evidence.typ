// Что сделано в работе и чем подтверждено: результаты × типы обоснования (заключение).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, soft, accent, bar-main

#show: fig-page

#let cols = ([анализ \ литературы], [формальное \ доказательство], [вычисл. \ эксперимент], [пилотный \ проект], [люди и \ внедрения])
// 2 — выполнено, 1 — частично или косвенно, 0 — не применимо, -1 — запланировано (протокол готов)
#let rows = (
  ([модель $M$ и её формальные свойства], (2, 2, 0, 2, -1)),
  ([методика совместного проектирования ПОЯ], (2, 0, 0, 2, -1)),
  ([методы синтеза и верификации: LLM + ограничения ПОЯ], (2, 2, 2, 2, -1)),
  ([эталонная архитектура платформы (реализовано ядро)], (2, 0, 0, 1, -1)),
  ([принцип «документ как программа»], (1, 0, 0, 2, -1)),
  ([форма передачи знания агенту: ПОЯ против текста], (2, 0, 2, 0, -1)),
  ([сравнение подходов и навыков (2025–2026)], (2, 0, 0, 0, 0)),
)

#canvas(length: 1cm, {
  import draw: *
  let x0 = 8.2
  let cw = 2.15
  let rh = 0.62
  for (i, c) in cols.enumerate() {
    content((x0 + i * cw + cw / 2, 0.6), align(center, text(size: 8pt, weight: "bold")[#c]))
  }
  for (j, r) in rows.enumerate() {
    let (name, marks) = r
    let y = -j * rh
    if calc.rem(j, 2) == 0 { rect((0, y - rh / 2), (x0 + cols.len() * cw, y + rh / 2), fill: soft, stroke: none) }
    content((0.1, y), anchor: "west", text(size: 8.8pt)[#name])
    for (i, m) in marks.enumerate() {
      let cx = x0 + i * cw + cw / 2
      if m == 2 { circle((cx, y), radius: 0.17, fill: bar-main, stroke: none) }
      else if m == 1 { circle((cx, y), radius: 0.17, fill: white, stroke: 1.3pt + bar-main); arc((cx, y + 0.17), start: 90deg, stop: 270deg, radius: 0.17, mode: "PIE", fill: bar-main, stroke: none) }
      else if m == -1 { circle((cx, y), radius: 0.17, fill: white, stroke: (paint: accent, thickness: 1.1pt, dash: "dashed")) }
      else { content((cx, y), text(size: 9pt, fill: muted)[—]) }
    }
  }
  let ly = -rows.len() * rh - 0.15
  circle((0.3, ly), radius: 0.15, fill: bar-main, stroke: none); content((0.55, ly), anchor: "west", text(size: 8.3pt)[выполнено])
  circle((2.7, ly), radius: 0.15, fill: white, stroke: 1.2pt + bar-main); arc((2.7, ly + 0.15), start: 90deg, stop: 270deg, radius: 0.15, mode: "PIE", fill: bar-main, stroke: none)
  content((2.95, ly), anchor: "west", text(size: 8.3pt)[частично или косвенно])
  circle((6.3, ly), radius: 0.15, fill: white, stroke: (paint: accent, thickness: 1.1pt, dash: "dashed")); content((6.55, ly), anchor: "west", text(size: 8.3pt)[запланировано, протокол готов])
})

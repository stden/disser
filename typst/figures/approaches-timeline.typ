// Хронология: сближение траекторий языковых средств и ИИ (раздел 1.12).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, soft, accent, bar-main, bar-alt

#show: fig-page

// (год, подпись, дорожка: 0 — языки и модели, 1 — ИИ, уровень подписи)
#let ev = (
  (1957, [FORTRAN], 0, 0), (1959, [COBOL], 0, 1), (1974, [SQL], 0, 0), (1982, [4GL (Дж.~Мартин)], 0, 1),
  (2001, [MDA (OMG)], 0, 0), (2004, [языково-ориент. \ программирование], 0, 2), (2005, [языковые \ воркбенчи], 0, 4),
  (1972, [Prolog], 1, 0), (1980, [экспертные системы \ (1980-е)], 1, 1), (2017, [трансформеры], 1, 0),
  (2021, [GitHub Copilot], 1, 1), (2022, [ChatGPT], 1, 2), (2023, [SWE-bench], 1, 3),
  (2024, [MCP], 1, 0), (2025, [агенты, SDD, \ AI-DLC, навыки], 1, 1), (2026, [SWE-Bench Pro V2], 1, 2),
)
#let W = 15.5
// нелинейная шкала: 1950–2015 — 50 % ширины, 2015–2028 — 50 %
#let x(y) = if y <= 2015 { (y - 1950) / 65 * W * 0.5 } else { W * 0.5 + (y - 2015) / 13 * W * 0.5 }

#canvas(length: 1cm, {
  import draw: *
  let yL = 3.4
  let yA = 0.0
  let ruler = -0.38
  line((0, yA + 1.35), (W, yA + 1.35), stroke: 0.5pt + muted)
  line((0, yL), (W, yL), stroke: 1.6pt + bar-main)
  line((0, yA), (W, yA), stroke: 1.6pt + accent)
  content((-0.1, yL), anchor: "east", text(size: 9pt, weight: "bold", fill: bar-main)[языки и модели])
  content((-0.1, yA), anchor: "east", text(size: 9pt, weight: "bold", fill: accent)[искусственный \ интеллект])
  for d in (1950, 1960, 1970, 1980, 1990, 2000, 2010, 2015, 2020, 2025) {
    line((x(d), yA + 1.25), (x(d), yA + 1.45), stroke: 0.6pt + muted)
    content((x(d), yA + 1.7), text(size: 7.5pt, fill: muted)[#d])
  }
  for (yr, lbl, lane, lvl) in ev {
    let base = if lane == 0 { yL } else { yA }
    let dir = if lane == 0 { 1 } else { -1 }
    let ty = base + dir * (0.5 + lvl * 0.52)
    circle((x(yr), base), radius: 0.08, fill: if lane == 0 { bar-main } else { accent }, stroke: none)
    line((x(yr), base), (x(yr), ty - dir * 0.15), stroke: 0.4pt + grid-ink)
    content((x(yr), ty), align(center, text(size: 7.3pt)[#yr \ #lbl]))
  }
  // сближение
  let xc = x(2025.5)
  line((xc, yL), (x(2027.6), (yL + yA) / 2), stroke: (paint: bar-main, dash: "dashed"), mark: (end: ">"))
  line((xc, yA), (x(2027.6), (yL + yA) / 2), stroke: (paint: accent, dash: "dashed"), mark: (end: ">"))
  content((x(2027.8), (yL + yA) / 2), anchor: "west", text(size: 8.5pt, weight: "bold")[ПОЯ + \ агенты])
})

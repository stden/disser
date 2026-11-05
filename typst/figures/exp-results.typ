// Диаграмма итогов вычислительного эксперимента (данные — experiment/analyze.py).
// а) доли правильных решений с 95 % ДИ Уилсона; б) объём артефактов для рецензирования (медиана лексем).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt, accent

#show: fig-page

#let s1 = json("exp_summary.json")
#let s2 = json("exp_summary_k.json")
#let rows = (
  ("Серия 1", "Python", s1.by_condition.A_python),
  ("Серия 1", "Markdown-спецификация + Python", s1.by_condition.B_spec),
  ("Серия 1", "ПОЯ (ADSL) + валидатор", s1.by_condition.C_dsl),
  ("Серия 2", "без знания (Python)", s2.by_condition.K_A_none),
  ("Серия 2", "глоссарий + Python", s2.by_condition.K_B_glossary),
  ("Серия 2", "знание в ПОЯ (ADSL-K)", s2.by_condition.K_C_dsl),
)
#let pct(v) = str(calc.round(v * 100)) + "\u{a0}%"

#let panel-a = canvas(length: 1cm, {
  import draw: *
  let w = 6.5
  let x(v) = v * w
  let step = 0.62
  let top = rows.len() * step + 0.5
  for v in (0, 0.25, 0.5, 0.75, 1.0) {
    line((x(v), -0.1), (x(v), top - 0.2), stroke: 0.4pt + grid-ink)
    content((x(v), -0.38), text(size: 8.5pt, fill: muted)[#calc.round(v * 100)~%])
  }
  for (i, r) in rows.enumerate() {
    let (ser, name, d) = r
    let y = top - 0.5 - (i + 0.5) * step - (if i >= 3 { 0.25 } else { 0 })
    content((-0.15, y), anchor: "east", text(size: 9pt)[#name])
    line((x(d.ci.at(0)), y), (x(d.ci.at(1)), y), stroke: 1.4pt + bar-alt)
    circle((x(d.rate), y), radius: 0.1, fill: if i == 2 or i == 5 { bar-main } else { white }, stroke: 1.2pt + bar-main)
    content((x(1.0) + 0.15, y), anchor: "west", text(size: 8.5pt)[#pct(d.rate) (#d.pass/#d.n)])
  }
  content((-0.15, top - 0.35), anchor: "east", text(size: 9pt, weight: "bold")[Серия 1: полная формулировка])
  content((-0.15, top - 0.5 - 3 * step - 0.15), anchor: "east", text(size: 9pt, weight: "bold")[Серия 2: краткая формулировка])
})

#let panel-b = canvas(length: 1cm, {
  import draw: *
  let maxv = calc.max(..rows.map(r => r.at(2).review_tokens_median))
  let w = 6.5
  let step = 0.62
  let top = rows.len() * step + 0.5
  for (i, r) in rows.enumerate() {
    let (ser, name, d) = r
    let y = top - 0.5 - (i + 0.5) * step - (if i >= 3 { 0.25 } else { 0 })
    let v = d.review_tokens_median
    content((-0.15, y), anchor: "east", text(size: 9pt)[#name])
    rect((0, y - 0.17), (v / maxv * w, y + 0.17), fill: if i == 2 or i == 5 { bar-main } else { bar-alt }, stroke: none)
    content((v / maxv * w + 0.12, y), anchor: "west", text(size: 8.5pt)[#calc.round(v)])
  }
})

#text(weight: "bold")[а) Доля правильных решений на скрытых данных, 95~% доверительный интервал]
#v(1mm)
#panel-a
#v(4mm)
#text(weight: "bold")[б) Объём артефактов, подлежащих рецензированию человеком (медиана, лексем)]
#v(1mm)
#panel-b

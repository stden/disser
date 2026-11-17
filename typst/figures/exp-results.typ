// Диаграмма итогов вычислительного эксперимента (данные — experiment/analyze.py).
// а) историческая корректность; б) объём артефактов и отдельное post-hoc перекодирование.
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt, accent

#show: fig-page

#let s1 = json("exp_summary.json")
#let s2 = json("exp_summary_k.json")
// Снимок experiment/derived/compactness.json, conditions.K_C_dsl:
// 40 сохранённых JSON AST, compact_median = 84.0; новых прогонов ИИ нет.
// Источник вне корня сборки typst; исходные сводки не изменяются.
#let compact = (records: 40, median: 84)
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
    let label = if i == 5 { "ADSL-K (исторический JSON)" } else { name }
    content((-0.15, y), anchor: "east", text(size: 9pt)[#label])
    rect((0, y - 0.17), (v / maxv * w, y + 0.17), fill: if i == 2 or i == 5 { bar-main } else { bar-alt }, stroke: none)
    let value = if i == 5 { "385,5 (≈386)" } else { str(calc.round(v)) }
    content((v / maxv * w + 0.12, y), anchor: "west", text(size: 8.5pt)[#value])
  }
  let y = top - 0.5 - (rows.len() + 0.5) * step - 0.65
  line((-4.8, y + 0.45), (w + 0.7, y + 0.45), stroke: 0.5pt + grid-ink)
  content((-0.15, y), anchor: "east", text(size: 9pt)[ADSL-K (текст, post-hoc)])
  rect((0, y - 0.17), (compact.median / maxv * w, y + 0.17), fill: accent, stroke: none)
  content((compact.median / maxv * w + 0.12, y), anchor: "west", text(size: 8.5pt)[#compact.median])
})

#text(weight: "bold")[а) Доля правильных решений на скрытых данных, 95~% доверительный интервал]
#v(1mm)
#panel-a
#v(4mm)
#text(weight: "bold")[б) Объём сохранённых артефактов (медиана, лексем)]
#v(1mm)
#panel-b
#v(2mm)
#block(width: 145mm, text(size: 8.5pt, fill: muted)[
  Post-hoc: детерминированное перекодирование #compact.records сохранённых программ ADSL-K из JSON в текст.
  Новых генераций ИИ и повторной оценки корректности не проводилось.
  Для условия Markdown учтены спецификация и код; трудозатраты не измерялись.
])

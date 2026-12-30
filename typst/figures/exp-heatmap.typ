// Тепловая карта результатов эксперимента по задачам: число правильных решений из 4 (2 модели × 2 повтора).
#import "@preview/cetz:0.5.3": canvas, draw
#import "style.typ": fig-page, ink, muted

#show: fig-page

#let s1 = json("exp_summary.json")
#let s2 = json("exp_summary_k.json")
// последовательная шкала одного тона: 0 из 4 — светлый, 4 из 4 — тёмный
#let ramp = (rgb("#f1f4f9"), rgb("#c9d6ea"), rgb("#94acd0"), rgb("#5c7fb3"), rgb("#2f4b7c"))

#let panel(title, s, conds, names) = canvas(length: 1cm, {
  import draw: *
  let tasks = s.by_task.keys()
  let cw = 0.78
  let rh = 0.5
  let x0 = 0
  content((tasks.len() * cw / 2, 0.95), text(size: 9.5pt, weight: "bold")[#title])
  for (i, t) in tasks.enumerate() {
    content((i * cw + cw / 2, 0.45), text(size: 8pt)[#t])
  }
  for (j, c) in conds.enumerate() {
    let y = -j * rh
    content((-0.15, y), anchor: "east", text(size: 8.5pt)[#names.at(j)])
    for (i, t) in tasks.enumerate() {
      let k = int(s.by_task.at(t).at(c).split("/").at(0))
      rect((i * cw + 0.03, y - rh / 2 + 0.03), ((i + 1) * cw - 0.03, y + rh / 2 - 0.03), fill: ramp.at(k), stroke: none, radius: 1.5pt)
      content((i * cw + cw / 2, y), text(size: 8pt, fill: if k >= 3 { white } else { ink })[#k])
    }
  }
})

#panel([Серия 1: полная формулировка задачи], s1, ("A_python", "B_spec", "C_dsl"), ("Python", "спецификация + Python", "ПОЯ ADSL"))
#v(3mm)
#panel([Серия 2: краткая формулировка и знание эксперта], s2, ("K_A_none", "K_B_glossary", "K_C_dsl"), ("без знания", "глоссарий", "знание в ПОЯ"))
#v(1mm)
#align(center, text(size: 8.5pt, fill: muted)[в ячейке — число правильных решений из 4 (две модели × два повтора)])

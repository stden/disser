// Доля принятых запросов на изменение: люди и кодовые агенты.
// Данные: Li, Zhang, Hassan, arXiv:2507.15003 v1, табл. 5 (подмножество AIDev-pop, репозитории >500 звёзд).
#import "@preview/cetz:0.5.3": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt

#show: fig-page

#let rows = (
  ("Люди", 76.8, true),
  ("OpenAI Codex", 65.3, false),
  ("Claude Code", 52.5, false),
  ("Cursor", 51.4, false),
  ("Devin", 48.9, false),
  ("Агент GitHub Copilot", 38.2, false),
)
#let w = 9.0
#let x(v) = v / 100 * w

#canvas(length: 1cm, {
  import draw: *
  let step = 0.55
  let top = rows.len() * step
  for v in (0, 25, 50, 75, 100) {
    line((x(v), -0.1), (x(v), top), stroke: 0.4pt + grid-ink)
    content((x(v), -0.38), text(size: 8.5pt, fill: muted)[#v~%])
  }
  for (i, r) in rows.enumerate() {
    let (name, v, human) = r
    let y = top - (i + 0.5) * step
    content((-0.15, y), anchor: "east", text(size: 9.5pt)[#name])
    rect((0, y - 0.17), (x(v), y + 0.17), fill: if human { bar-main } else { bar-alt }, stroke: none, radius: (east: 2pt))
    content((x(v) + 0.12, y), anchor: "west", text(size: 9pt)[#str(v).replace(".", ",")~%])
  }
})

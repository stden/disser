// Общее оформление схем диссертации: монохром + один акцент, пригодно для печати.
#let ink = rgb("#1f1f1f")
#let muted = rgb("#6b6b6b")
#let grid-ink = rgb("#d4d4d4")
#let soft = rgb("#eef2f7")
#let accent = rgb("#b4232a")
#let bar-main = rgb("#2f4b7c")
#let bar-alt = rgb("#a9b8cf")

#let fig-page(body) = {
  set page(width: auto, height: auto, margin: 3mm, fill: white)
  set text(font: "Times New Roman", size: 11pt, lang: "ru", fill: ink)
  set par(justify: false, leading: 0.45em)
  body
}

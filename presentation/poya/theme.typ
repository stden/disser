// Тема и вспомогательные компоненты презентации ПОЯ (формат 4:3, 720pt x 540pt).

#let ocean-navy = rgb("#072442")
#let ocean-panel = rgb("#0A3057").transparentize(14%)
#let ocean-card = rgb("#104476").transparentize(12%)
#let ocean-cyan = rgb("#6BC5E8")
#let ocean-gold = rgb("#FFD166")
#let ocean-mint = rgb("#7AE582")
#let ocean-coral = rgb("#FF8C70")
#let ocean-white = rgb("#F8FBFF")
#let ocean-muted = rgb("#C8E1F5")

#let setup-poya-theme(body) = {
  set page(
    width: 720pt,
    height: 540pt,
    margin: (top: 22pt, bottom: 22pt, left: 26pt, right: 26pt),
    background: image("media/legacy/ocean-bg.jpg", width: 720pt, height: 540pt, fit: "cover"),
  )
  set text(
    font: ("Arial", "Liberation Sans", "DejaVu Sans"),
    fill: ocean-white,
    size: 14.5pt,
    lang: "ru",
  )
  set par(leading: 0.62em)
  body
}

#let card(title: none, accent: ocean-cyan, inset: 11pt, width: 100%, height: auto, body) = {
  box(
    width: width,
    height: height,
    fill: ocean-panel,
    stroke: (paint: accent.transparentize(30%), thickness: 1.2pt),
    radius: 8pt,
    inset: inset,
  )[
    #if title != none [
      #text(size: 13.5pt, weight: "bold", fill: accent)[#title]
      #v(4pt)
    ]
    #body
  ]
}

#let bullet-list(items, size: 13.5pt, gap: 6pt, accent: ocean-cyan) = {
  stack(
    dir: ttb,
    spacing: gap,
    ..items.map(item => grid(
      columns: (12pt, 1fr),
      column-gutter: 4pt,
      align: (left + top, left + top),
      text(size: size, weight: "bold", fill: accent)[•],
      text(size: size, fill: ocean-white)[#item],
    )),
  )
}

#let img-frame(img-content, caption: none, fill: white.transparentize(4%), accent: ocean-cyan, inset: 6pt, width: 100%, height: auto) = {
  box(
    width: width,
    height: height,
    fill: fill,
    stroke: (paint: accent.transparentize(35%), thickness: 1.1pt),
    radius: 8pt,
    inset: inset,
  )[
    #align(center + horizon)[
      #img-content
      #if caption != none [
        #v(3pt)
        #text(size: 10.5pt, fill: if fill == ocean-panel or fill == ocean-navy { ocean-muted } else { rgb("#102A43") })[#caption]
      ]
    ]
  ]
}

#let poya-slide(
  num,
  part: "",
  title: "",
  text-lines: (),
  legacy: (),
  generated: (),
  show-title: true,
  title-size: 21pt,
  body,
) = {
  if num > 1 {
    pagebreak()
  }
  [#metadata((
    number: num,
    part: part,
    title: title,
    text: text-lines,
    legacy_assets: legacy,
    generated_assets: generated,
  )) <poya-slide>]
  box(width: 100%, height: 100%)[
    #if show-title and title != "" [
      #box(
        width: 100%,
        fill: ocean-navy.transparentize(26%),
        stroke: (paint: ocean-cyan.transparentize(50%), thickness: 0.9pt),
        radius: 8pt,
        inset: (x: 12pt, y: 7pt),
      )[
        #grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          column-gutter: 12pt,
          [
            #if part != "" [
              #text(size: 9.5pt, weight: "bold", fill: ocean-cyan, tracking: 0.4pt)[#upper(part)]
              #v(-6pt)
            ]
            #text(size: title-size, weight: "bold", fill: ocean-gold)[#title]
          ],
          box(
            fill: ocean-navy.transparentize(10%),
            stroke: (paint: ocean-cyan.transparentize(40%), thickness: 0.9pt),
            radius: 10pt,
            inset: (x: 9pt, y: 4pt),
          )[
            #text(size: 10pt, weight: "bold", fill: ocean-muted)[#num / 55]
          ],
        )
      ]
      #v(8pt)
    ]
    #body
  ]
}

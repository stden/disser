// Смещение узкого места разработки (раздел 1.11): схематично, по сводке данных 2025–2026 годов.
#import "@preview/cetz:0.5.3": canvas, draw
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main, bar-alt

#show: fig-page

#let stage-col = (rgb("#c9d6ea"), rgb("#a9b8cf"), rgb("#e9c4c6"))

#canvas(length: 1cm, {
  import draw: *
  let W = 14.0
  let rows = (
    ("Без ИИ", (0.25, 0.5, 0.25)),
    ("С агентами", (0.38, 0.17, 0.45)),
  )
  let labels = ([постановка и \ спецификация], [написание \ кода], [проверка и \ рецензирование])
  for (i, r) in rows.enumerate() {
    let (name, parts) = r
    let y = 2.2 - i * 1.3
    content((-0.2, y), anchor: "east", text(size: 10pt, weight: "bold")[#name])
    let x = 0
    for (j, p) in parts.enumerate() {
      rect((x, y - 0.38), (x + p * W - 0.06, y + 0.38), fill: stage-col.at(j), stroke: none, radius: 2pt)
      content((x + p * W / 2, y), align(center, text(size: 8.5pt)[#labels.at(j)]))
      x += p * W
    }
  }
  // аннотации к нижней строке
  content((0.19 * W, 0.15), text(size: 8pt, fill: bar-main)[SpecFirst: +6,9–21,3~% тестов; \ HiL-Bench: 75–89~% → 4–24~%])
  content((0.465 * W, 0.15), text(size: 8pt, fill: muted)[генерация агентом])
  content((0.78 * W, 0.15), text(size: 8pt, fill: accent)[Faros 2026: время рецензирования ×5,4; \ дефекты +54~%; LinearB: ожидание ×4,6])
  content((W / 2, -0.55), text(size: 8.5pt, fill: muted)[доли условны; иллюстрируют направление сдвига, установленное в исследованиях, а не точные величины])
})

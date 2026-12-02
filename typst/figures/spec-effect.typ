// Диаграмма: влияние полноты спецификации на результат агента.
// (а) абляция SWE-Bench Pro (Deng et al., 2025, табл. 3; лимит 50 ходов и 2 долл.);
// (б) разрыв суждения HiL-Bench (Trinh et al., 2026): диапазоны по фронтирным моделям.
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt

#show: fig-page

// Горизонтальная шкала 0–100 % шириной w (см)
#let w = 9.0
#let x(v) = v / 100 * w

#let axis(y0, y1) = {
  import draw: *
  for v in (0, 25, 50, 75, 100) {
    line((x(v), y0), (x(v), y1), stroke: 0.4pt + grid-ink)
    content((x(v), y0 - 0.25), text(size: 9pt, fill: muted)[#v~%])
  }
}

#let hbar(y, v, color, label) = {
  import draw: *
  rect((0, y - 0.17), (x(v), y + 0.17), fill: color, stroke: none, radius: (east: 2pt))
  content((x(v) + 0.12, y), anchor: "west", text(size: 9.5pt)[#label])
}

#grid(
  columns: 1,
  row-gutter: 5mm,
  [
    #text(weight: "bold")[а) SWE-Bench Pro: задача с требованиями и интерфейсом и без них]
    #v(1mm)
    #canvas(length: 1cm, {
      import draw: *
      axis(-0.1, 3.0)
      content((-0.15, 2.45), anchor: "east", [GPT-5 (high)])
      hbar(2.62, 25.9, bar-main, [25,9~%])
      hbar(2.24, 8.4, bar-alt, [8,4~%])
      content((-0.15, 1.05), anchor: "east", [Claude Opus 4.1])
      hbar(1.22, 22.7, bar-main, [22,7~%])
      hbar(0.84, 8.2, bar-alt, [8,2~%])
      // легенда
      rect((x(55), 2.55), (x(55) + 0.35, 2.75), fill: bar-main, stroke: none)
      content((x(55) + 0.45, 2.65), anchor: "west", text(size: 9pt)[постановка + требования + интерфейс])
      rect((x(55), 2.15), (x(55) + 0.35, 2.35), fill: bar-alt, stroke: none)
      content((x(55) + 0.45, 2.25), anchor: "west", text(size: 9pt)[только постановка проблемы])
    })
  ],
  [
    #text(weight: "bold")[б) HiL-Bench: полная информация и самостоятельное решение «спросить»]
    #v(1mm)
    #canvas(length: 1cm, {
      import draw: *
      axis(-0.1, 1.9)
      content((-0.15, 1.35), anchor: "east", [вся информация дана])
      rect((x(75), 1.18), (x(89), 1.52), fill: bar-main, stroke: none, radius: 2pt)
      content((x(89) + 0.12, 1.35), anchor: "west", text(size: 9.5pt)[75–89~%])
      content((-0.15, 0.55), anchor: "east", [нужно решить, когда спросить])
      rect((x(4), 0.38), (x(24), 0.72), fill: bar-alt, stroke: none, radius: 2pt)
      content((x(24) + 0.12, 0.55), anchor: "west", text(size: 9.5pt)[4–24~%])
    })
  ],
)

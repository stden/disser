// «Лестница абстракции»: соотношение «что» и «как» (схематично, раздел 1.6).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt, accent

#show: fig-page

// (ступень, доля «что» в условных единицах 0..1, формальная семантика, кто читает)
#let rungs = (
  ("Естественный язык", 1.0, false, "все"),
  ("Модельно-ориентированные описания", 0.85, true, "аналитики, архитекторы"),
  ("Декларативные языки и ПОЯ", 0.75, true, "эксперт предметной области"),
  ("Языки четвёртого поколения", 0.6, true, "подготовленные пользователи"),
  ("Языки высокого уровня", 0.4, true, "программисты"),
  ("Языки ассемблера", 0.15, true, "системные программисты"),
  ("Машинный код", 0.03, true, "знающие архитектуру машины"),
)
#let w = 6.0

#canvas(length: 1cm, {
  import draw: *
  let step = 0.62
  let top = rungs.len() * step
  for (i, r) in rungs.enumerate() {
    let (name, what, formal, who) = r
    let y = top - (i + 0.5) * step
    let dsl = i == 2
    content((-0.2, y), anchor: "east", text(size: 9.5pt, weight: if dsl { "bold" } else { "regular" })[#name])
    rect((0, y - 0.2), (what * w, y + 0.2), fill: bar-main, stroke: none)
    rect((what * w, y - 0.2), (w, y + 0.2), fill: bar-alt, stroke: none)
    if dsl {
      rect((-0.05, y - 0.27), (w + 0.05, y + 0.27), stroke: 1.4pt + accent, fill: none)
    }
    content((w + 0.25, y), anchor: "west",
      text(size: 8.5pt, fill: if formal { ink } else { accent })[#if formal [формальная семантика] else [нет формальной семантики] · #who])
  }
  // легенда
  let ly = top + 0.45
  rect((0, ly - 0.12), (0.35, ly + 0.12), fill: bar-main, stroke: none)
  content((0.45, ly), anchor: "west", text(size: 9pt)[«что» — намерение в терминах задачи])
  rect((0, ly + 0.28), (0.35, ly + 0.52), fill: bar-alt, stroke: none)
  content((0.45, ly + 0.4), anchor: "west", text(size: 9pt)[«как» — способ вычисления])
  content((w / 2, -0.45), text(size: 8.5pt, fill: muted)[соотношение показано схематично])
})

// Схема: спектр формализации канала «намерение → код» и уровни SDD по Б. Бёккелер.
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main, bar-alt

#show: fig-page

#let stages = (
  ([Вайб-кодинг], [диалог; код — \ побочный продукт], [—]),
  ([Инженерия \ контекста], [AGENTS.md, \ CLAUDE.md, навыки], [—]),
  ([Сначала \ спецификация], [spec-first: Kiro \ (EARS), Spec Kit], [выводной]),
  ([Опора на \ спецификацию], [spec-anchored: \ OpenSpec, AI-DLC], [выводной]),
  ([Спецификация \ как исходный код], [spec-as-source: \ Tessl], [выводной]),
  ([ПОЯ], [грамматика, типы, \ интерпретатор], [вычисл.]),
)

#context canvas(length: 1cm, {
  import draw: *
  let n = stages.len()
  let w = 2.75
  let gap = 0.18
  // стрелка «рост формализации»
  line((0, -0.55), (n * (w + gap) - gap, -0.55), stroke: 1pt + muted, mark: (end: ">", fill: muted))
  content(((n * (w + gap) - gap) / 2, -0.95), text(size: 9pt, fill: muted)[рост формальности и проверяемости спецификации →])
  for (i, s) in stages.enumerate() {
    let (title, ex, ctrl) = s
    let x0 = i * (w + gap)
    let h = 2.75 + i * 0.25
    let is-dsl = i == n - 1
    let text-width = w * 1cm - 6pt
    rect((x0, 0), (x0 + w, h), radius: 3pt,
      fill: if is-dsl { bar-main } else if i >= 2 { soft } else { white },
      stroke: 0.7pt + (if is-dsl { bar-main } else { ink }))
    let tc = if is-dsl { white } else { ink }
    let title-block = block(width: text-width, text(size: 9pt, weight: "bold", fill: tc, align(center, title)))
    let examples-top = h - 0.15 - measure(title-block).height / 1cm - 0.25
    content((x0 + w / 2, h - 0.15), anchor: "north", title-block)
    content((x0 + w / 2, examples-top), anchor: "north", block(width: text-width, text(size: 7.8pt, fill: if is-dsl { white } else { muted }, align(center, ex))))
    content((x0 + w / 2, 0.42), block(width: text-width, align(center, text(size: 8pt, fill: if is-dsl { white } else { accent }, [контроль: \ #ctrl]))))
  }
  // скобка уровней Бёккелер
  let bx0 = 2 * (w + gap)
  let bx1 = 5 * (w + gap) - gap
  let top = 2.75 + 4 * 0.25 + 0.25
  line((bx0, top), (bx0, top + 0.2), (bx1, top + 0.2), (bx1, top), stroke: 0.7pt + ink)
  content(((bx0 + bx1) / 2, top + 0.6), block(width: (bx1 - bx0) * 1cm, align(center, text(size: 9pt)[уровни спецификационно-управляемой разработки (Б.~Бёккелер, 2025)])))
})

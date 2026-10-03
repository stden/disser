// Совместное проектирование ПОЯ: роли эксперта, программиста, ИИ-ассистента и платформы по шагам (разделы 3.1–3.2).
#import "@preview/cetz:0.3.4": canvas, draw
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main, grid-ink

#show: fig-page

#let lanes = ("Эксперт", "ИИ-ассистент", "Программист", "Платформа")
#let steps = ([1. Концепты], [2. Сценарии], [3. Абстрактный \ синтаксис], [4. Конкретный \ синтаксис], [5. Проверки])
// ячейки: (шаг, дорожка, текст, акцент)
#let cells = (
  (0, 0, "описывает понятия своими словами", false),
  (0, 1, "извлекает черновую онтологию", false),
  (0, 3, "проверка полноты $L_D$", true),
  (1, 0, "описывает типовые ситуации", false),
  (1, 1, "предлагает формализацию", false),
  (1, 2, "проверки целостности", false),
  (2, 1, "черновик метамодели", false),
  (2, 2, "утверждает метамодель", false),
  (2, 3, "трассировка $Phi$", true),
  (3, 0, "выбирает понятную нотацию", false),
  (3, 1, "черновик грамматики, примеры", false),
  (3, 2, "грамматика, редактор", false),
  (4, 0, "формулирует правила", false),
  (4, 2, "инварианты, тесты", false),
  (4, 3, "валидатор, журнал решений", true),
)

#canvas(length: 1cm, {
  import draw: *
  let cw = 3.0
  let lh = 0.95
  let x0 = 2.6
  for (j, s) in steps.enumerate() {
    content((x0 + j * cw + cw / 2, 0.45), align(center, text(size: 8.8pt, weight: "bold")[#s]))
  }
  for (i, l) in lanes.enumerate() {
    let y = -i * lh - 0.45
    rect((0, y - lh / 2 + 0.04), (x0 + steps.len() * cw, y + lh / 2 - 0.04), fill: if calc.rem(i, 2) == 0 { soft } else { white }, stroke: none)
    content((0.1, y), anchor: "west", text(size: 9.5pt, weight: "bold")[#l])
  }
  for (j, i, t, acc) in cells {
    let y = -i * lh - 0.45
    rect((x0 + j * cw + 0.08, y - 0.36), (x0 + (j + 1) * cw - 0.08, y + 0.36), radius: 2pt, fill: white,
      stroke: 0.6pt + (if acc { accent } else { ink }))
    content((x0 + j * cw + cw / 2, y), box(width: (cw - 0.3) * 1cm, align(center, text(size: 8pt)[#eval(t, mode: "markup")])))
  }
})
#v(1mm)
#align(center, text(size: 9pt, fill: muted)[ИИ-ассистент предлагает черновики; утверждают эксперт и программист; платформа проверяет и связывает результаты с моделью $M$])

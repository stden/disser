// Оформление диссертации по ГОСТ Р 7.0.11-2011.
// Параметры:
// поля 3/1.5/2/2 см, Times New Roman 14 pt, полуторный интервал,
// абзацный отступ 1,25 см, номер страницы сверху справа (кроме титульного листа),
// главы с новой страницы, заголовки по центру,
// нумерация таблиц и рисунков по главам (Таблица 1.1, Рисунок 2.3).

#let gost(doc) = {
  set page(
    paper: "a4",
    margin: (left: 3cm, right: 1.5cm, top: 2cm, bottom: 2cm),
    header: context {
      if counter(page).get().first() > 1 {
        align(right, counter(page).display("1"))
      }
    },
  )
  set text(font: "Times New Roman", size: 14pt, lang: "ru", hyphenate: true)
  set par(
    justify: true,
    leading: 1.05em,
    spacing: 1.05em,
    first-line-indent: (amount: 1.25cm, all: true),
  )

  set heading(numbering: "1.1.")
  show heading: set align(center)
  show heading: set block(above: 1.2em, below: 1em)
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    counter(figure.where(kind: table)).update(0)
    counter(figure.where(kind: image)).update(0)
    set text(size: 16pt)
    it
  }

  set list(indent: 1.25cm, marker: [–])
  set enum(indent: 1.25cm, numbering: "1.")

  set math.equation(numbering: none)
  // Рисунки и таблицы нумеруются по главам; в ненумерованных разделах верхнего уровня —
  // с буквенным префиксом: «В.1» во введении, «З.1» в заключении.
  set figure(numbering: n => context {
    let h = query(heading.where(level: 1).before(here())).last()
    if h.numbering == none {
      let title = if h.body.has("text") { h.body.text } else { "" }
      let prefix = if title.starts-with("ВВЕД") { "В" } else if title.starts-with("ЗАКЛ") { "З" } else { "" }
      if prefix == "" { str(n) } else { prefix + "." + str(n) }
    } else {
      numbering("1.1", counter(heading).get().first(), n)
    }
  })
  set figure.caption(separator: [. ])
  show figure.where(kind: table): set figure.caption(position: top)
  // Рисунок/таблица не отрываются от подписи (приём из miit-style.typ ВКР)
  show figure: set block(breakable: false)
  // Абзацный отступ не наследуется в ячейки таблиц
  show table.cell: set par(first-line-indent: 0pt)

  doc
}

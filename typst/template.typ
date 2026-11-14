// Оформление диссертации и автореферата по ГОСТ Р 7.0.11-2011.
// Общее (base): Times New Roman 14 pt, абзацный отступ 1,25 см, выравнивание по ширине,
// подпись «Рисунок 2.3. …», подпись таблицы сверху, рисунок не отрывается от подписи.
// Диссертация (gost): поля 3/1.5/2/2 см, полуторный интервал, номер страницы сверху справа
// (кроме титульного листа), главы с новой страницы, заголовки по центру,
// нумерация таблиц и рисунков по главам (Таблица 1.1, Рисунок 2.3).
// Автореферат (gost-autoref): поля 2/1.5/2/2 см, интервал 1,25, номер страницы сверху по центру
// начиная с третьей (обложка и её оборот не нумеруются), сквозная нумерация рисунков и таблиц.

#let base(doc, leading: 1.05em) = {
  set text(font: "Times New Roman", size: 14pt, lang: "ru", hyphenate: true)
  set par(
    justify: true,
    leading: leading,
    spacing: leading,
    first-line-indent: (amount: 1.25cm, all: true),
  )

  set list(indent: 1.25cm, marker: [–])
  set enum(indent: 1.25cm, numbering: "1.")

  set math.equation(numbering: none)
  // Кириллица в формулах берётся из Times New Roman, а не из запасного шрифта Typst
  show math.equation: set text(font: ("New Computer Modern Math", "Times New Roman"))
  set figure.caption(separator: [. ])
  show figure.where(kind: table): set figure.caption(position: top)
  // Рисунок/таблица не отрываются от подписи (приём из miit-style.typ ВКР)
  show figure: set block(breakable: false)
  // В ячейках нет абзацного отступа и растянутых межсловных пробелов
  show table.cell: set par(justify: false, first-line-indent: 0pt)

  doc
}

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

  // Рисунки и таблицы нумеруются по главам; в ненумерованных разделах верхнего уровня —
  // с буквенным префиксом: «В.1» во введении, «З.1» в заключении.
  // Typst передаёт контекст целевого рисунка и при ссылке на него; новый context
  // здесь подменил бы его местом печати ссылки и номером текущей главы.
  set figure(numbering: n => {
    let h = query(heading.where(level: 1).before(here())).last()
    if h.numbering == none {
      let title = if h.body.has("text") { h.body.text } else { "" }
      let prefix = if title.starts-with("ВВЕД") { "В" } else if title.starts-with("ЗАКЛ") { "З" } else if title.starts-with("ПРИЛОЖЕНИЕ А") { "А" } else { "" }
      if prefix == "" { str(n) } else { prefix + "." + str(n) }
    } else {
      numbering("1.1", counter(heading).get().first(), n)
    }
  })

  base(doc)
}

#let gost-autoref(doc) = {
  set page(
    paper: "a4",
    margin: (left: 2cm, right: 1.5cm, top: 2cm, bottom: 2cm),
    header: context {
      if counter(page).get().first() > 2 {
        align(center, counter(page).display("1"))
      }
    },
  )

  set heading(numbering: none)
  show heading: set align(center)
  show heading: set text(size: 14pt)
  show heading: set block(above: 1.4em, below: 1em)

  set figure(numbering: "1")

  base(doc, leading: 0.8em)
}

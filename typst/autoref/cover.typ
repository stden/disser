// Обложка автореферата и её оборотная сторона (ГОСТ Р 7.0.11-2011, раздел 9).
// Данные — typst/metadata.typ; сведения о защите, которых ещё нет, печатаются пропусками.
#import "../metadata.typ": meta

#set par(first-line-indent: 0cm, justify: false)
#set text(hyphenate: false)

// Пропуск под сведения, вписываемые после принятия диссертации к защите.
#let gap(width) = box(width: width, height: 0.8em, stroke: (bottom: 0.5pt))
#let filled(value, placeholder) = if value == none { placeholder } else { value }

// Обложка
#align(right)[На правах рукописи]

#v(3cm)
#align(center)[#meta.author]

#v(1.5cm)
#align(center)[*#meta.title*]

#v(1.5cm)
#align(center)[Специальность #meta.speciality-code. #meta.speciality-name]

#v(3cm)
#align(center)[
  АВТОРЕФЕРАТ \
  диссертации на соискание учёной степени \
  #meta.degree
]

#v(1fr)
#align(center)[#meta.city — #meta.year]

#pagebreak()

// Оборотная сторона обложки
Работа выполнена в #meta.organization-loc.

#v(0.8cm)
#grid(
  columns: (5.8cm, 1fr),
  row-gutter: 1.4em,
  [#meta.supervisor-role:],
  [#meta.supervisor-degree \ #meta.supervisor-position \ *#meta.supervisor-name*],

  [Официальные оппоненты:],
  if meta.opponents.len() == 0 [#gap(10cm) \ #gap(10cm)] else { meta.opponents.map(o => [#o]).join(linebreak()) },

  [Ведущая организация:],
  filled(meta.leading-org, gap(10cm)),
)

#v(1cm)
#set par(leading: 1.1em)
Защита состоится #filled(meta.defense-date, [«#gap(1cm)» #gap(3.5cm) #meta.year~г. в #gap(1cm)~ч]) на заседании диссертационного совета #filled(meta.council, gap(3cm)), созданного на базе #filled(meta.council-org, gap(9cm)), по адресу: #filled(meta.defense-address, gap(10cm)).

#v(0.6cm)
С диссертацией можно ознакомиться в библиотеке и на сайте #filled(meta.website, gap(7cm)).

#v(0.6cm)
Автореферат разослан #filled(meta.mailing-date, [«#gap(1cm)» #gap(3.5cm) #meta.year~г.])

#v(1fr)
#set par(justify: false)
Учёный секретарь \
диссертационного совета #filled(meta.council, gap(3cm)) #h(1fr) #filled(meta.secretary, gap(4.5cm))

#pagebreak()

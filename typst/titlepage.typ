// Титульный лист диссертации (данные — typst/metadata.typ)
#import "metadata.typ": meta

#set par(first-line-indent: 0cm, justify: false)
#set text(hyphenate: false)

#align(center)[
  #upper(meta.ministry) \
  #meta.organization
]

#v(0.3cm)

#align(right)[На правах рукописи]

#v(0.4cm)

#align(center)[
  #meta.author
  #v(0.8cm)
  *#meta.title*
]

#v(0.5cm)

#align(center)[
  Специальность #meta.speciality-code. #meta.speciality-name

  #v(0.7cm)
  #smallcaps[ДИССЕРТАЦИЯ] \
  на соискание учёной степени #meta.degree
]

#v(1cm)

#align(right)[
  #box(width: 8.5cm)[
    #align(center)[
      #meta.supervisor-role \
      #meta.supervisor-regalia \
      #meta.supervisor-degree \
      #meta.supervisor-name
    ]
  ]
]

#v(1fr)

#align(center)[
  #meta.city \
  #meta.year
]

#pagebreak()

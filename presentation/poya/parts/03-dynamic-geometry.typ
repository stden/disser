#import "../theme.typ": *

// Слайд 29: Часть II — Заставка
#poya-slide(
  29,
  part: "Часть II · Динамическая геометрия",
  title: "Часть II. Динамическая геометрия",
  text-lines: ("Часть II", "Динамическая геометрия"),
  generated: ("media/generated/hero-part2-geometry.png",),
  show-title: false,
)[
  #grid(
    columns: (1fr, 1.25fr),
    column-gutter: 16pt,
    align: (left + horizon, center + horizon),
    card(accent: ocean-gold, inset: 18pt)[
      #text(size: 13pt, weight: "bold", fill: ocean-cyan)[ЧАСТЬ II]
      #v(8pt)
      #text(size: 27pt, weight: "bold", fill: ocean-gold)[Динамическая геометрия]
      #v(10pt)
      #text(size: 13.5pt, fill: ocean-muted)[
        Применение предметно-ориентированного подхода при проектировании учебной среды динамической геометрии: интерфейсы учителя и ученика, модули и визуальные редакторы.
      ]
    ],
    img-frame(
      image("../media/generated/hero-part2-geometry.png", width: 100%, height: 390pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
      inset: 6pt,
    ),
  )
]

// Слайд 30
#poya-slide(
  30,
  part: "Часть II · Динамическая геометрия",
  title: "Модель среды динамической геометрии",
  text-lines: (
    "Динамическая геометрия как предметная область и ПОЯ: интерфейс учителя, геометрическое ядро и интерфейс ученика",
  ),
  generated: ("media/generated/gen-30-dynamic-geometry-model.svg",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/generated/gen-30-dynamic-geometry-model.svg", width: 100%, height: 395pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-mint,
      inset: 6pt,
    )
  ]
]

// Слайд 31
#poya-slide(
  31,
  part: "Часть II · Динамическая геометрия",
  title: "Интерфейс учителя",
  text-lines: ("Интерфейс учителя",),
  legacy: ("media/legacy/slide-31-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-31-01.png", width: 640pt, height: 390pt, fit: "contain"),
      accent: ocean-gold,
      width: auto,
    )
  ]
]

// Слайд 32
#poya-slide(
  32,
  part: "Часть II · Динамическая геометрия",
  title: "Интерфейс ученика",
  text-lines: ("Интерфейс ученика",),
  legacy: ("media/legacy/slide-32-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-32-01.png", width: 420pt, height: 390pt, fit: "contain"),
      accent: ocean-cyan,
      width: auto,
    )
  ]
]

// Слайд 33
#poya-slide(
  33,
  part: "Часть II · Динамическая геометрия",
  title: "Разбиение системы на модули",
  text-lines: ("Разбиение системы на модули",),
  legacy: ("media/legacy/slide-33-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-33-01.png", width: 620pt, height: 390pt, fit: "contain"),
      accent: ocean-mint,
      width: auto,
    )
  ]
]

// Слайд 34
#poya-slide(
  34,
  part: "Часть II · Динамическая геометрия",
  title: "Элементы редактора",
  text-lines: ("Элементы редактора",),
  legacy: ("media/legacy/slide-34-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-34-01.png", width: 650pt, height: 340pt, fit: "contain"),
      accent: ocean-cyan,
      width: auto,
    )
  ]
]

// Слайд 35
#poya-slide(
  35,
  part: "Часть II · Динамическая геометрия",
  title: "Редакторы",
  text-lines: ("Редакторы",),
  legacy: ("media/legacy/slide-35-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-35-01.png", width: 640pt, height: 385pt, fit: "contain"),
      accent: ocean-gold,
      width: auto,
    )
  ]
]

// Слайд 36
#poya-slide(
  36,
  part: "Часть II → Часть III · Переход к инструментариям",
  title: "От визуального конструктора к языковому инструментарию",
  text-lines: (
    "Переход от визуальных RAD-сред разработки (Delphi) к проекционным языковым воркбенчам (JetBrains MPS)",
  ),
  generated: ("media/generated/gen-36-rad-to-workbench.svg",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/generated/gen-36-rad-to-workbench.svg", width: 100%, height: 395pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
      inset: 6pt,
    )
  ]
]

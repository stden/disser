#import "../theme.typ": *

// Слайд 37
#poya-slide(
  37,
  part: "Часть III · Delphi и JetBrains MPS",
  title: "Delphi – предметная ориентированность",
  text-lines: (
    "Редактор интерфейса позволяет визуально (без программирования) нарисовать большую часть интерфейса. Процесс создания нагляден.",
    "Встроенные средства рефакторинга позволяют «переименовать» классы, методы, компоненты, модули в любой момент когда вы обнаружите несоответствие реального использования класса, метода, модуля и представления о нём.",
    "Среда разработки генерирует шаблон метода при выборе события в редакторе свойств, нужно писать только само тело обработчика.",
  ),
  generated: ("media/generated/gen-37-delphi-rad-cycle.svg",),
)[
  #stack(
    dir: ttb,
    spacing: 10pt,
    card(accent: ocean-cyan, inset: 13pt)[
      #bullet-list((
        "Редактор интерфейса позволяет визуально (без программирования) нарисовать большую часть интерфейса. Процесс создания нагляден.",
        "Встроенные средства рефакторинга позволяют «переименовать» классы, методы, компоненты, модули в любой момент когда вы обнаружите несоответствие реального использования класса, метода, модуля и представления о нём.",
        "Среда разработки генерирует шаблон метода при выборе события в редакторе свойств, нужно писать только само тело обработчика.",
      ), size: 13.5pt, gap: 8pt)
    ],
    img-frame(
      image("../media/generated/gen-37-delphi-rad-cycle.svg", width: 100%, height: 170pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
    ),
  )
]

// Слайд 38
#poya-slide(
  38,
  part: "Часть III · Delphi и JetBrains MPS",
  title: "Работа в среде Delphi",
  text-lines: ("Работа в среде Delphi",),
  legacy: ("media/legacy/slide-38-01.png",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-38-01.png", width: 620pt, height: 390pt, fit: "contain"),
      accent: ocean-cyan,
      width: auto,
    )
  ]
]

// Слайд 39
#poya-slide(
  39,
  part: "Часть III · JetBrains MPS",
  title: "JetBrains MPS",
  text-lines: ("http://www.jetbrains.com/mps/",),
  legacy: ("media/legacy/slide-39-01.png", "media/legacy/slide-39-02.png"),
  show-title: false,
)[
  #grid(
    columns: (1fr, auto),
    align: (left + horizon, right + horizon),
    column-gutter: 8pt,
    stack(
      dir: ttb,
      spacing: 4pt,
      img-frame(
        image("../media/legacy/slide-39-02.png", width: 560pt, height: 68pt, fit: "contain"),
        fill: white,
        accent: ocean-cyan,
        inset: 4pt,
        width: auto,
      ),
      align(right)[
        #text(size: 13pt, weight: "bold", fill: ocean-gold)[#raw("http://www.jetbrains.com/mps/")]
      ],
    ),
    box(
      fill: ocean-navy.transparentize(25%),
      stroke: (paint: ocean-cyan.transparentize(45%), thickness: 0.9pt),
      radius: 10pt,
      inset: (x: 9pt, y: 4pt),
    )[#text(size: 10pt, weight: "bold", fill: ocean-muted)[39 / 55]],
  )
  #v(6pt)
  #align(center)[
    #img-frame(
      image("../media/legacy/slide-39-01.png", width: 580pt, height: 365pt, fit: "contain"),
      accent: ocean-gold,
      width: auto,
    )
  ]
]

// Хелпер для серии слайдов-шагов JetBrains MPS (слайды 40–53)
#let mps-step-slide(num, title, img-path) = poya-slide(
  num,
  part: "Часть III · Практикум в JetBrains MPS",
  title: title,
  text-lines: (title,),
  legacy: (img-path,),
)[
  #align(center + horizon)[
    #img-frame(
      image("../" + img-path, width: 610pt, height: 388pt, fit: "contain"),
      accent: ocean-cyan,
      width: auto,
    )
  ]
]

// Слайды 40–53
#mps-step-slide(40, "Создание языка", "media/legacy/slide-40-01.png")
#mps-step-slide(41, "Создание редактора", "media/legacy/slide-41-01.png")
#mps-step-slide(42, "Использование — sandbox", "media/legacy/slide-42-01.png")
#mps-step-slide(43, "Создаём поле ввода данных", "media/legacy/slide-43-01.png")
#mps-step-slide(44, "И редактор для него", "media/legacy/slide-44-01.png")
#mps-step-slide(45, "Добавляем поле в калькулятор", "media/legacy/slide-45-01.png")
#mps-step-slide(46, "Генерируем и тестируем полученный язык", "media/legacy/slide-46-01.png")
#mps-step-slide(47, "Выходное поле и формула", "media/legacy/slide-47-01.png")
#mps-step-slide(48, "Можем использовать значение входных полей", "media/legacy/slide-48-01.png")
#mps-step-slide(49, "Создаем генератор кода", "media/legacy/slide-49-01.png")
#mps-step-slide(50, "Создание полей «в цикле»", "media/legacy/slide-50-01.png")
#mps-step-slide(51, "Ссылка на другой макрос", "media/legacy/slide-51-01.png")
#mps-step-slide(52, "Пример использования", "media/legacy/slide-52-01.png")
#mps-step-slide(53, "Готовая программа", "media/legacy/slide-53-01.png")

// Слайд 54: Практика по работе с GeoGebra
#poya-slide(
  54,
  part: "Часть IV · Практикум",
  title: "Практика по работе с GeoGebra",
  text-lines: ("Практика по работе с GeoGebra",),
  generated: ("media/generated/hero-geogebra.png", "media/generated/gen-54-geogebra-lab.svg"),
)[
  #grid(
    columns: (1.1fr, 1fr),
    column-gutter: 12pt,
    align: (center + horizon, center + horizon),
    img-frame(
      image("../media/generated/gen-54-geogebra-lab.svg", width: 100%, height: 375pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-mint,
    ),
    img-frame(
      image("../media/generated/hero-geogebra.png", width: 100%, height: 375pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
    ),
  )
]

// Слайд 55: Заключение
#poya-slide(
  55,
  part: "Заключение",
  title: "Спасибо за внимание!",
  text-lines: ("Спасибо за внимание!", "Вопросы?"),
  generated: ("media/generated/gen-55-summary-emblem.svg",),
  show-title: false,
)[
  #v(16pt)
  #card(accent: ocean-gold, inset: 22pt)[
    #align(center)[
      #text(size: 32pt, weight: "bold", fill: ocean-gold)[Спасибо за внимание!]
      #v(10pt)
      #text(size: 24pt, weight: "bold", fill: ocean-cyan)[Вопросы?]
    ]
  ]
  #v(16pt)
  #img-frame(
    image("../media/generated/gen-55-summary-emblem.svg", width: 100%, height: 215pt, fit: "contain"),
    fill: ocean-navy,
    accent: ocean-mint,
    inset: 6pt,
  )
  #v(1fr)
  #align(right)[
    #text(size: 10.5pt, fill: ocean-muted)[Слайд 55 из 55]
  ]
]

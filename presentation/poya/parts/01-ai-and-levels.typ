#import "../theme.typ": *

// Слайд 1: Титульный слайд
#poya-slide(
  1,
  part: "Титул",
  title: "Предметно-ориентированный подход к программированию на примере создания учебного ПО",
  text-lines: (
    "Предметно-ориентированный подход к программированию на примере создания учебного ПО",
    "Степулёнок Денис Олегович",
  ),
  legacy: ("media/legacy/ocean-bg.jpg",),
  generated: ("media/generated/gen-01-dsl-overview.svg",),
  show-title: false,
)[
  #v(10pt)
  #card(accent: ocean-gold, inset: 18pt)[
    #text(size: 11pt, weight: "bold", fill: ocean-cyan)[АВТОРСКАЯ ПРЕЗЕНТАЦИЯ ПО ТЕМЕ ИССЛЕДОВАНИЯ]
    #v(6pt)
    #text(size: 25pt, weight: "bold", fill: ocean-gold)[
      Предметно-ориентированный подход к программированию на примере создания учебного ПО
    ]
    #v(10pt)
    #text(size: 17pt, fill: ocean-white)[Степулёнок Денис Олегович]
  ]
  #v(14pt)
  #img-frame(
    image("../media/generated/gen-01-dsl-overview.svg", width: 100%, height: 190pt, fit: "contain"),
    fill: ocean-navy,
    accent: ocean-cyan,
    inset: 6pt,
  )
  #v(1fr)
  #align(right)[
    #text(size: 10.5pt, fill: ocean-muted)[Слайд 1 из 55]
  ]
]

// Слайд 2: Часть I — Заставка
#poya-slide(
  2,
  part: "Часть I · Введение в ПОЯ",
  title: "Предметно-ориентированное программирование",
  text-lines: ("Предметно-ориентированное программирование",),
  generated: ("media/generated/hero-part1-dsl.png",),
  show-title: false,
)[
  #grid(
    columns: (1fr, 1.25fr),
    column-gutter: 16pt,
    align: (left + horizon, center + horizon),
    card(accent: ocean-gold, inset: 18pt)[
      #text(size: 11.5pt, weight: "bold", fill: ocean-cyan)[ЧАСТЬ I]
      #v(8pt)
      #text(size: 26pt, weight: "bold", fill: ocean-gold)[
        Предметно-ориентированное программирование
      ]
      #v(10pt)
      #text(size: 13.5pt, fill: ocean-muted)[
        От задач искусственного интеллекта и уровней языков программирования к созданию предметно-ориентированных сред.
      ]
    ],
    img-frame(
      image("../media/generated/hero-part1-dsl.png", width: 100%, height: 390pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
      inset: 6pt,
    ),
  )
]

// Слайд 3
#poya-slide(
  3,
  part: "Часть I · Введение в ПОЯ",
  title: "Искусственный интеллект",
  text-lines: (
    "Автоматизация «рутинных» задач, «скучных» для человека",
    "Автономные системы",
    "«Быстрое» управление",
  ),
  legacy: ("media/legacy/slide-03-01.jpg",),
)[
  #grid(
    columns: (1.05fr, 1fr),
    column-gutter: 16pt,
    align: (left + top, center + horizon),
    card(title: "Ключевые направления", accent: ocean-cyan, inset: 16pt)[
      #bullet-list((
        "Автоматизация «рутинных» задач, «скучных» для человека",
        "Автономные системы",
        "«Быстрое» управление",
      ), size: 16pt, gap: 12pt)
    ],
    img-frame(
      image("../media/legacy/slide-03-01.jpg", width: 100%, height: 280pt, fit: "contain"),
      fill: ocean-panel,
      accent: ocean-gold,
    ),
  )
]

// Слайд 4
#poya-slide(
  4,
  part: "Часть I · Введение в ПОЯ",
  title: "Фантастика: разговор с компьютером",
  text-lines: (
    "«Идеальный» компьютер «понимает» естественный язык человека.",
    "«Программирование» на естественном языке",
  ),
  legacy: (
    "media/legacy/slide-04-01.jpg",
    "media/legacy/slide-04-02.jpg",
    "media/legacy/slide-04-03.jpg",
  ),
)[
  #grid(
    columns: (0.85fr, 1.5fr),
    column-gutter: 14pt,
    align: (center + horizon, left + top),
    img-frame(
      image("../media/legacy/slide-04-01.jpg", width: 100%, height: 390pt, fit: "contain"),
      fill: ocean-panel,
      accent: ocean-cyan,
    ),
    stack(
      dir: ttb,
      spacing: 12pt,
      card(accent: ocean-gold, inset: 14pt)[
        #text(size: 16.5pt, weight: "bold", fill: ocean-gold)[«Идеальный» компьютер «понимает» естественный язык человека.]
        #v(6pt)
        #text(size: 15pt, fill: ocean-white)[«Программирование» на естественном языке]
      ],
      grid(
        columns: (1.4fr, 0.9fr),
        column-gutter: 12pt,
        img-frame(
          image("../media/legacy/slide-04-02.jpg", width: 100%, height: 235pt, fit: "contain"),
          fill: ocean-panel,
          accent: ocean-cyan,
        ),
        img-frame(
          image("../media/legacy/slide-04-03.jpg", width: 100%, height: 235pt, fit: "contain"),
          fill: ocean-panel,
          accent: ocean-cyan,
        ),
      ),
    ),
  )
]

// Слайд 5
#poya-slide(
  5,
  part: "Часть I · Введение в ПОЯ",
  title: "Deep Blue – шахматный суперкомпьютер",
  text-lines: (
    "11 мая 1997 года одержал победу в матче из 6 партий с чемпионом мира по шахматам Гарри Каспаровым",
    "Разработан компанией IBM",
    "Название получил от «Deep Thought» (глубокая мысль) из романа Дугласа Адамса «Автостопом по галактике» и «клички» IBM: «Big Blue»",
    "После матча с чемпионом Deep Blue был разобран.",
    "В основе Deep Blue II находится сервер RS/6000 фирмы IBM, у которого имеется 31 процессор. Один процессор объявлен главным, а ему подчиняются 30 остальных. К каждому из этих 30 процессоров подключено 16 специализированных шахматных процессора. Таким образом всего имеется 480 шахматных процессоров",
  ),
  legacy: (
    "media/legacy/slide-05-01.jpg",
    "media/legacy/slide-05-02.jpg",
    "media/legacy/slide-05-03.png",
  ),
)[
  #grid(
    columns: (0.95fr, 1.15fr),
    column-gutter: 14pt,
    stack(
      dir: ttb,
      spacing: 8pt,
      align(center)[
        #img-frame(
          image("../media/legacy/slide-05-03.png", width: 110pt, height: 42pt, fit: "contain"),
          fill: white,
          accent: ocean-cyan,
          inset: 4pt,
          width: auto,
        )
      ],
      grid(
        columns: (1fr, 1fr),
        column-gutter: 8pt,
        img-frame(
          image("../media/legacy/slide-05-02.jpg", width: 100%, height: 320pt, fit: "contain"),
          fill: ocean-panel,
        ),
        img-frame(
          image("../media/legacy/slide-05-01.jpg", width: 100%, height: 320pt, fit: "contain"),
          fill: ocean-panel,
        ),
      ),
    ),
    card(accent: ocean-cyan, inset: 13pt)[
      #bullet-list((
        "11 мая 1997 года одержал победу в матче из 6 партий с чемпионом мира по шахматам Гарри Каспаровым",
        "Разработан компанией IBM",
        "Название получил от «Deep Thought» (глубокая мысль) из романа Дугласа Адамса «Автостопом по галактике» и «клички» IBM: «Big Blue»",
        "После матча с чемпионом Deep Blue был разобран.",
        "В основе Deep Blue II находится сервер RS/6000 фирмы IBM, у которого имеется 31 процессор. Один процессор объявлен главным, а ему подчиняются 30 остальных. К каждому из этих 30 процессоров подключено 16 специализированных шахматных процессора. Таким образом всего имеется 480 шахматных процессоров",
      ), size: 12.2pt, gap: 7pt)
    ],
  )
]

// Слайд 6
#poya-slide(
  6,
  part: "Часть I · Введение в ПОЯ",
  title: "Применение ИИ — турнир RoboCup",
  text-lines: ("Применение ИИ — турнир RoboCup",),
  legacy: ("media/legacy/slide-06-01.jpg",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-06-01.jpg", width: 540pt, height: 390pt, fit: "contain"),
      fill: ocean-panel,
      accent: ocean-gold,
      width: auto,
    )
  ]
]

// Слайд 7
#poya-slide(
  7,
  part: "Часть I · Введение в ПОЯ",
  title: "Гуманоидный робот",
  text-lines: ("Гуманоидный робот",),
  legacy: ("media/legacy/slide-07-01.jpg",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/legacy/slide-07-01.jpg", width: 320pt, height: 395pt, fit: "contain"),
      fill: ocean-panel,
      accent: ocean-cyan,
      width: auto,
    )
  ]
]

// Слайд 8
#poya-slide(
  8,
  part: "Часть I · Введение в ПОЯ",
  title: "Тест Тьюринга",
  text-lines: ("Тест Тьюринга",),
  legacy: ("media/legacy/slide-08-01.png", "media/legacy/slide-08-02.png"),
)[
  #grid(
    columns: (0.8fr, 1.2fr),
    column-gutter: 16pt,
    align: (center + horizon, center + horizon),
    img-frame(
      image("../media/legacy/slide-08-02.png", width: 100%, height: 360pt, fit: "contain"),
      caption: "Диаграмма теста Тьюринга",
    ),
    img-frame(
      image("../media/legacy/slide-08-01.png", width: 100%, height: 360pt, fit: "contain"),
      caption: "Области знаний и машинный разум",
    ),
  )
]

// Слайд 9
#poya-slide(
  9,
  part: "Часть I · Введение в ПОЯ",
  title: "Основные подходы к разработке ИИ",
  text-lines: (
    "нисходящий (англ. Top-Down AI), семиотический — создание экспертных систем, баз знаний и систем логического вывода, имитирующих высокоуровневые психические процессы: мышление, рассуждение, речь, эмоции, творчество и т. д.;",
    "восходящий (англ. Bottom-Up AI), биологический — изучение нейронных сетей и эволюционных вычислений, моделирующих интеллектуальное поведение на основе биологических элементов, а также создание соответствующих вычислительных систем, таких как нейрокомпьютер или биокомпьютер.",
  ),
  generated: ("media/generated/gen-09-ai-approaches.svg",),
)[
  #stack(
    dir: ttb,
    spacing: 10pt,
    card(accent: ocean-cyan, inset: 13pt)[
      #bullet-list((
        "нисходящий (англ. Top-Down AI), семиотический — создание экспертных систем, баз знаний и систем логического вывода, имитирующих высокоуровневые психические процессы: мышление, рассуждение, речь, эмоции, творчество и т. д.;",
        "восходящий (англ. Bottom-Up AI), биологический — изучение нейронных сетей и эволюционных вычислений, моделирующих интеллектуальное поведение на основе биологических элементов, а также создание соответствующих вычислительных систем, таких как нейрокомпьютер или биокомпьютер.",
      ), size: 13.5pt, gap: 9pt)
    ],
    img-frame(
      image("../media/generated/gen-09-ai-approaches.svg", width: 100%, height: 175pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-mint,
      inset: 5pt,
    ),
  )
]

// Слайд 10
#poya-slide(
  10,
  part: "Часть I · Уровни и языки",
  title: "Уровни языков программирования",
  text-lines: (
    "Естественные языки",
    "Терминология конкретной предметной области",
    "Высокоуровневые языки программирования",
    "Низкоуровневые языки программирования (напр. C)",
    "Ассемблер (мнемокоды)",
    "Машинный код (то, что исполняет процессор)",
  ),
  generated: ("media/generated/gen-10-language-levels.svg",),
)[
  #grid(
    columns: (1.1fr, 0.9fr),
    column-gutter: 16pt,
    align: (left + horizon, center + horizon),
    card(title: "Иерархия от человека к процессору", accent: ocean-gold, inset: 14pt)[
      #bullet-list((
        "Естественные языки",
        "Терминология конкретной предметной области",
        "Высокоуровневые языки программирования",
        "Низкоуровневые языки программирования (напр. C)",
        "Ассемблер (мнемокоды)",
        "Машинный код (то, что исполняет процессор)",
      ), size: 15pt, gap: 11pt)
    ],
    img-frame(
      image("../media/generated/gen-10-language-levels.svg", width: 100%, height: 375pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-cyan,
    ),
  )
]

// Слайд 11
#poya-slide(
  11,
  part: "Часть I · Уровни и языки",
  title: "Языки высокого / низкого уровня",
  text-lines: (
    "Языки высокого уровня – максимально приближены к задаче. Наиболее выражено в предметно ориентированных языках.",
    "Приоритет – что?",
    "Языки низкого уровня – в центре внимания не задача, а технология её реализации, связанная с языком / машиной. Привлекаются дополнительные понятия, не связанные с задачей.",
    "Приоритет – как?",
  ),
  generated: ("media/generated/gen-11-what-vs-how.svg",),
)[
  #stack(
    dir: ttb,
    spacing: 10pt,
    grid(
      columns: (1fr, 1fr),
      column-gutter: 14pt,
      card(title: "Высокий уровень", accent: ocean-mint, inset: 14pt)[
        #text(size: 13.5pt)[
          Языки высокого уровня – максимально приближены к задаче. Наиболее выражено в предметно ориентированных языках.
        ]
        #v(8pt)
        #text(size: 16pt, weight: "bold", fill: ocean-mint)[Приоритет – что?]
      ],
      card(title: "Низкий уровень", accent: ocean-coral, inset: 14pt)[
        #text(size: 13.5pt)[
          Языки низкого уровня – в центре внимания не задача, а технология её реализации, связанная с языком / машиной. Привлекаются дополнительные понятия, не связанные с задачей.
        ]
        #v(8pt)
        #text(size: 16pt, weight: "bold", fill: ocean-coral)[Приоритет – как?]
      ],
    ),
    img-frame(
      image("../media/generated/gen-11-what-vs-how.svg", width: 100%, height: 170pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
    ),
  )
]

// Слайд 12
#poya-slide(
  12,
  part: "Часть I · Уровни и языки",
  title: "Разнообразие языков программирования",
  text-lines: (
    "Со времени создания первых программируемых машин человечество придумало > 8500 языков программирования. Каждый год их число пополняется новыми.",
    "Некоторыми языками умеет пользоваться только небольшое число их собственных разработчиков, другие становятся известны миллионам людей.",
    "Профессиональные программисты иногда применяют в своей работе более десятка разнообразных языков программирования.",
  ),
  generated: ("media/generated/gen-12-language-diversity.svg",),
)[
  #stack(
    dir: ttb,
    spacing: 12pt,
    card(accent: ocean-cyan, inset: 14pt)[
      #bullet-list((
        "Со времени создания первых программируемых машин человечество придумало > 8500 языков программирования. Каждый год их число пополняется новыми.",
        "Некоторыми языками умеет пользоваться только небольшое число их собственных разработчиков, другие становятся известны миллионам людей.",
        "Профессиональные программисты иногда применяют в своей работе более десятка разнообразных языков программирования.",
      ), size: 14pt, gap: 9pt)
    ],
    img-frame(
      image("../media/generated/gen-12-language-diversity.svg", width: 100%, height: 185pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
    ),
  )
]

// Слайд 13
#poya-slide(
  13,
  part: "Часть I · Уровни и языки",
  title: "Парадигмы программирования",
  text-lines: (
    "Архитектура машины, ассемблер",
    "Формула-ориентированные",
    "Процедурное, структурное программирование",
    "Объектно-ориентированное программирование",
    "Языково-ориентированное программирование (Сейчас)",
  ),
  generated: ("media/generated/gen-13-paradigms-evolution.svg",),
)[
  #stack(
    dir: ttb,
    spacing: 10pt,
    card(accent: ocean-cyan, inset: 14pt)[
      #bullet-list((
        "Архитектура машины, ассемблер",
        "Формула-ориентированные",
        "Процедурное, структурное программирование",
        "Объектно-ориентированное программирование",
        [*Языково-ориентированное программирование* — #text(fill: ocean-gold, weight: "bold")[Сейчас]],
      ), size: 14.5pt, gap: 8pt)
    ],
    img-frame(
      image("../media/generated/gen-13-paradigms-evolution.svg", width: 100%, height: 195pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-gold,
    ),
  )
]

// Слайд 14
#poya-slide(
  14,
  part: "Часть I · Уровни и языки",
  title: "Классификации языков",
  text-lines: (
    "Языки программирования: Высокого уровня (Общего назначения: Perl, Java, Python; Предметно-ориентированные: Matlab, PL SQL, AutoLisp) и Низкого уровня (C / C++, Assembler)",
    "Императивные: C, Java, Perl",
    "Декларативные: Функциональные языки (LISP, Haskell), Языки логического программирования (Prolog)",
    "Мультипарадигменные: Ruby",
  ),
  generated: ("media/generated/gen-14-classifications.svg",),
)[
  #align(center + horizon)[
    #img-frame(
      image("../media/generated/gen-14-classifications.svg", width: 100%, height: 395pt, fit: "contain"),
      fill: ocean-navy,
      accent: ocean-cyan,
      inset: 6pt,
    )
  ]
]

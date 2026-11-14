// Модель M: уровни, трассировка и типизированное влияние изменения (разделы 2.2 и 2.5).
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page
#set text(size: 9pt)

#let card(title, body, fill: white, stroke: ink) = block(
  width: 100%, inset: 6pt, radius: 3pt,
  stroke: 0.7pt + stroke, fill: fill,
)[*#title* \ #body]
#let relation(body) = align(center, text(size: 9pt, fill: bar-main)[↑ #body])
#let ex(body) = text(size: 8pt, fill: muted, style: "italic")[#body]

#block(width: 155mm)[
  #align(center, text(size: 11pt)[$M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r$])
  #v(3mm)
  #grid(
    columns: (72mm, 77mm), gutter: 6mm, align: top,
    [
      #card(fill: soft)[$L_D$ — онтологический уровень][
        $G_D = chevron.l C, R, A chevron.r$; сущности, события, политики. \
        #ex[Клиент, покупка, политика начисления бонусов.]
      ]
      #relation[$Phi_D: L_P -> 2^C$]
      #card(fill: soft)[$L_P$ — процессы и задачи][
        $L_P = P ⊔ K$, $P inter K = emptyset$. \
        $P$ — сценарии; $K$ — навыки агентов с контрактами. \
        #ex[Сценарий начисления; навык регенерации.]
      ]
      #relation[$Phi_P: L_S -> 2^(L_P)$]
      #card(fill: soft)[$L_S$ — программные конструкции][
        Метамодель ПОЯ $chevron.l N, E, T chevron.r$. \
        #ex[Правило начисления: порог, ставка.]
      ]
      #relation[$Phi_S: italic("Art") -> L_S$]
      #card[Артефакты][Код, конфигурации, тексты, тесты.]
      #v(2mm)
      #text(size: 8pt, fill: muted)[Прямая и обратная трассировка используют сохранённые связи $Phi$; обратный генератор из них не следует.]
    ],
    [
      #card(stroke: accent)[$Psi$ — версии и происхождение][
        $Psi_("layer")(t)$ — состояние уровня; \
        $Psi_("trace")(e)$ — обратные ссылки элемента.
      ]
      #v(3mm)
      #card(stroke: accent)[Типизированное влияние изменения $eta$][
        $D_eta subset.eq D$ — ориентированный граф распространения для данного изменения. \
        $D_eta = D_(eta,p) union D_(eta,s)$; типы рёбер не пересекаются.

        $italic("Aff")_eta = italic("Reach")_(D_eta)(delta)$.

        *Семантическое влияние $S_eta$:* элементы, достижимые из $delta_s$ либо из $delta_p$ по пути с семантическим ребром; нужна валидация экспертом.

        *Параметрическое влияние* \
        $P_eta = italic("Aff")_eta without S_eta$: регенерация при выполнении локальных контрактов.

        #text(fill: accent)[При смешанных путях приоритет имеет $S_eta$.]
      ]
      #v(2mm)
      #text(size: 8pt, fill: muted)[$P$ обозначает сценарии, $P_eta$ — область параметрического влияния. Достижимость требует пересмотра, но не обязательной правки каждого элемента.]
    ],
  )
]

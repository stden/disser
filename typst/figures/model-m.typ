// Схема модели M = <L_D, L_P, L_S, Φ, Ψ> на сквозном примере программы лояльности (раздел 2.2).
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, soft, accent, bar-main

#show: fig-page

#let layer(title, body) = [#text(weight: "bold")[#title] \ #text(size: 9pt)[#body]]
#let ex(t) = text(size: 8.5pt, fill: muted, style: "italic")[#t]

#diagram(
  spacing: (8mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 62mm, fill: soft, name: <ld>,
    layer[$L_D$ — онтологический уровень][граф $G_D = chevron.l C, R, A chevron.r$; концепты: сущности, события, политики \ #ex[«клиент», «покупка», «политика начисления бонусов»]]),
  node((0, 1), width: 62mm, fill: soft, name: <lp>,
    layer[$L_P$ — уровень процессов][$L_P = P union K$, $P inter K = emptyset$ \ сценарии и контракты навыков агентов \ #ex[«начисление бонусов за покупку»]]),
  node((0, 2), width: 62mm, fill: soft, name: <ls>,
    layer[$L_S$ — уровень программных конструкций][метамодель ПОЯ $chevron.l N, E, T chevron.r$ \ #ex[конструкция «правило начисления»: порог, ставка]]),
  node((0, 3), width: 62mm, name: <art>,
    layer[Артефакты][код, конфигурации, тексты, тесты]),

  edge(<lp>, <ld>, "-|>", label: text(size: 9pt)[$Phi_D: L_P -> 2^C$], label-side: right),
  edge(<ls>, <lp>, "-|>", label: text(size: 9pt)[$Phi_P: L_S -> 2^(L_P)$], label-side: right),
  edge(<art>, <ls>, "-|>", label: text(size: 9pt)[$Phi_S: italic("Art") -> L_S$], label-side: right),

  // потоки: вниз — от знаний к коду, вверх — от изменений кода к требованиям
  edge((0.95, 0), (0.95, 3), "-|>", stroke: 1.4pt + bar-main),
  edge((1.12, 3), (1.12, 0), "-|>", stroke: 1.4pt + accent),
  node((1.03, 3.62), stroke: none, text(size: 8.5pt)[#text(fill: bar-main)[↓ знания → код] \ #text(fill: accent)[↑ изменения кода → требования]]),

  node((2.05, 1), width: 46mm, stroke: 0.7pt + accent, name: <psi>,
    text(size: 9pt)[$bold(Psi)$ — *синхронизация версий* \ $Psi_(italic("layer"))(t)$ — состояние слоя в момент $t$; \ $Psi_(italic("trace"))(e)$ — обратные ссылки элемента $e$]),
  node((2.05, 2.2), width: 46mm, stroke: 0.7pt + accent, name: <aff>,
    text(size: 9pt)[*анализ влияния:* изменение $delta$ затрагивает все элементы, достижимые по связям $Phi$ (утверждение 4)]),
  edge(<psi>, <aff>, "-|>", stroke: (paint: accent)),
)

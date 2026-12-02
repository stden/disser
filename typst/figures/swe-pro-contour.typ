// Схема: контур оценки кодового агента в SWE-Bench Pro и точки искажения результата.
// Компилируется в SVG скриптом scripts/build_figures.sh.
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, accent, soft

#show: fig-page


#diagram(
  spacing: (7mm, 9mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 34mm, [*Исходный материал* \ пара коммитов, \ описание дефекта], name: <src>),
  node((1, 0), width: 40mm, fill: soft, [*Задача* \ постановка проблемы \ + требования \ + интерфейс], name: <task>),
  node((2, 0), width: 36mm, [*Агент* \ модель + обвязка \ (Claude Code, Codex, \ mini-swe-agent)], name: <agent>),
  node((2, 1), width: 36mm, [*Патч* \ изменение кода], name: <patch>),
  node((1, 1), width: 40mm, fill: soft, [*Верификатор* \ fail-to-pass и \ pass-to-pass тесты; \ чистый образ среды], name: <ver>),
  node((0, 1), width: 34mm, [*Вердикт* \ «решено» / \ «не~решено»], name: <res>),

  edge(<src>, <task>, "-|>", label: text(size: 9pt)[эксперты], label-side: left),
  edge(<task>, <agent>, "-|>"),
  edge(<agent>, <patch>, "-|>"),
  edge(<patch>, <ver>, "-|>"),
  edge(<ver>, <res>, "-|>"),

  // Точки искажения
  node((1, -0.78), stroke: none, text(size: 9pt, fill: accent)[*①* дефект спецификации → ложный отказ]),
  node((2, -0.78), stroke: none, text(size: 9pt, fill: accent)[*③* утечка решения через сеть]),
  node((2, 1.72), stroke: none, text(size: 9pt, fill: accent)[*④* манипуляция средой проверки]),
  node((1, 1.72), stroke: none, text(size: 9pt, fill: accent)[*②* слабые тесты → ложный успех \ *⑤* код патча исполняется проверкой]),
)

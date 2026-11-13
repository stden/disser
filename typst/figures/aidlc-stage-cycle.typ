// Схема: цикл выполнения стадии AI-DLC Workflows 2.0 и петля обучения.
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "style.typ": fig-page, ink, muted, accent, soft

#show: fig-page

#let human = rgb("#fbeeee")

#diagram(
  spacing: (16mm, 13mm),
  node-stroke: 0.7pt + ink,
  node-corner-radius: 3pt,
  edge-stroke: 0.8pt + ink,
  node-inset: 6pt,

  node((0, 0), width: 36mm, fill: soft, [*Правила* \ организация → команда → \ проект → фаза], name: <rules>),
  node((1, 0), width: 36mm, [*Уточняющие вопросы* \ варианты A–E + «другое»; \ без допущений], name: <q>),
  node((2, 0), width: 34mm, fill: human, [*Ответы эксперта* \ и программиста], name: <ans>),
  node((2, 1), width: 34mm, [*Артефакт стадии* \ план, требования, \ проект, код], name: <art>),
  node((1, 1), width: 36mm, [*Проверка* \ сенсоры (вычислительные) \ рецензент (выводной)], name: <chk>),
  node((0, 1), width: 36mm, [*Ритуал обучения* \ кандидаты в правила \ из правок человека], name: <learn>),
  node((0, 2), width: 36mm, fill: human, [*Решение человека* \ принять / отклонить правило], name: <ldec>),
  node((1, 2), width: 36mm, fill: human, [*Ворота одобрения* \ «одобрить» / \ «потребовать изменений»], name: <gate>),
  node((2, 2), width: 34mm, [*Следующая стадия* \ журнал аудита, \ трассируемость], name: <next>),

  edge(<rules>, <q>, "-|>", label: text(size: 8.5pt)[контекст], label-side: left, label-pos: 0.5),
  edge(<q>, <ans>, "-|>"),
  edge(<ans>, <art>, "-|>"),
  edge(<art>, <chk>, "-|>"),
  edge(<chk>, <art>, "-|>", bend: 35deg, stroke: (paint: accent, dash: "dashed"),
    label: text(size: 8.5pt, fill: accent)[замечания], label-side: left),
  edge(<chk>, <learn>, "-|>"),
  edge(<learn>, <ldec>, "-|>"),
  edge(<ldec>, (-0.95, 2), (-0.95, 0), <rules>, "-|>", stroke: (dash: "dashed"),
    label: text(size: 8.5pt)[новое \ правило \ или \ сенсор], label-side: right, label-pos: 0.5),
  edge(<ldec>, <gate>, "-|>"),
  edge(<gate>, <next>, "-|>", label: text(size: 8.5pt)[одобрено], label-side: left),
  edge(<gate>, <art>, "-|>", stroke: (paint: accent, dash: "dashed"),
    label: text(size: 8.5pt, fill: accent)[изменения], label-side: right),
)
#v(1mm)
#align(center, text(size: 9pt, fill: muted)[розовым выделены точки, где решение принимает только человек])

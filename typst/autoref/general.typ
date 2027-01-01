// Автореферат: общая характеристика работы (ГОСТ Р 7.0.11-2011, п. 9.2).
// Элементы, совпадающие с введением диссертации, включаются из typst/parts/intro/ —
// единственного источника их формулировок; объём диссертации — из typst/stats.json
// (обновляется ./scripts/build_typst.sh).
= ОБЩАЯ ХАРАКТЕРИСТИКА РАБОТЫ

#include "../parts/intro/relevance.typ"

#include "../parts/intro/problem.typ"

#include "../parts/intro/development.typ"

#include "../parts/intro/goal-tasks.typ"

#include "../parts/intro/object-subject.typ"

#include "../parts/intro/novelty.typ"

#include "../parts/intro/significance.typ"

#include "../parts/intro/methods.typ"

#include "../parts/intro/positions.typ"

#include "../parts/intro/reliability.typ"

#include "../parts/intro/approbation.typ"

#include "../parts/intro/contribution.typ"

#let stats = json("../stats.json")

// Согласование существительного с числом: plural(n, [рисунок], [рисунка], [рисунков]).
#let plural(n, one, few, many) = {
  let units = calc.rem(n, 10)
  let tens = calc.rem(n, 100)
  if units == 1 and tens != 11 { one } else if units >= 2 and units <= 4 and (tens < 12 or tens > 14) { few } else { many }
}

*Структура и объём диссертации.* Диссертация состоит из введения, четырёх глав с выводами, заключения, списка сокращений, списка литературы из #stats.sources~#plural(stats.sources, [наименования], [наименований], [наименований]) и приложения. Объём диссертации — #stats.pages~#plural(stats.pages, [страница], [страницы], [страниц]), включая #stats.figures~#plural(stats.figures, [рисунок], [рисунка], [рисунков]) и #stats.tables~#plural(stats.tables, [таблицу], [таблицы], [таблиц]).

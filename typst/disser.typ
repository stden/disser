// Диссертация — главный файл Typst-версии.
// Сборка: typst compile typst/disser.typ build/disser.pdf
#import "template.typ": gost

#show: gost

#include "titlepage.typ"

#heading(level: 1, numbering: none, outlined: false)[Оглавление]
#outline(title: none, depth: 2)

#include "parts/introduction.typ"
#include "parts/section1.typ"
#include "parts/section2.typ"
#include "parts/section3.typ"
#include "parts/section4.typ"
#include "parts/conclusion.typ"
#include "parts/abbreviations.typ"
#include "parts/bibliography.typ"
#include "parts/appendix-a.typ"

// Сводные числа для автореферата: tools/export_stats.py читает их через typst query
// и записывает в typst/stats.json (число источников добавляется по списку литературы).
#context [#metadata((
  pages: counter(page).final().first(),
  figures: query(figure.where(kind: image)).len(),
  tables: query(figure.where(kind: table)).len(),
)) <disser-stats>]

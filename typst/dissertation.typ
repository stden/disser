// Диссертация — главный файл (аналог dissertation.tex).
// Сборка: typst compile typst/dissertation.typ build/dissertation-typst.pdf
#import "template.typ": gost

#show: gost

#include "titlepage.typ"

#heading(level: 1, numbering: none, outlined: false)[Оглавление]
#outline(title: none, depth: 2)

#include "parts/abbreviations.typ"
#include "parts/introduction.typ"
#include "parts/section1.typ"
#include "parts/section2.typ"
#include "parts/section3.typ"
#include "parts/section4.typ"
#include "parts/conclusion.typ"
#include "parts/bibliography.typ"

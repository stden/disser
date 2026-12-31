// Автореферат диссертации — главный файл.
// Сборка: ./scripts/autoref.sh (typst compile typst/autoref.typ build/autoref.pdf).
// Общая характеристика работы собирается из тех же файлов typst/parts/intro/*.typ, что и
// введение диссертации, поэтому формулировки цели, задач, новизны и положений совпадают по построению.
#import "template.typ": gost-autoref
#import "metadata.typ": meta

#set document(title: "Автореферат диссертации «" + meta.title + "»", author: meta.author)

#show: gost-autoref

#include "autoref/cover.typ"
#include "autoref/general.typ"
#include "autoref/content.typ"
#include "autoref/conclusion.typ"
#include "autoref/publications.typ"

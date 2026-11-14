#!/bin/sh
# Сборка DOCX диссертации и автореферата: pandoc читает Typst-разметку частей
# (без template.typ, титульного листа и обложки — их context-конструкции старому парсеру
# pandoc не по зубам). Препроцессор заменяет конструкции, неизвестные pandoc 3.1.x (chevron.*).
set -e
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

cp -r typst/parts typst/autoref typst/figures typst/stats.json "$TMP/"
python3 tools/pandoc_preprocess.py "$TMP/parts"
python3 tools/pandoc_preprocess.py "$TMP/autoref"

TITLE=$(python3 -c "
import re
text = open('typst/metadata.typ', encoding='utf-8').read()
print(re.search(r'title: \"([^\"]+)\"', text).group(1))
")

cat > "$TMP/disser.typ" << EOF2
= $TITLE

#include "parts/introduction.typ"
#include "parts/section1.typ"
#include "parts/section2.typ"
#include "parts/section3.typ"
#include "parts/section4.typ"
#include "parts/conclusion.typ"
#include "parts/abbreviations.typ"
#include "parts/bibliography.typ"
#include "parts/appendix-a.typ"
EOF2

cat > "$TMP/autoref.typ" << EOF2
= $TITLE

Автореферат диссертации на соискание учёной степени кандидата технических наук

#include "autoref/general.typ"
#include "autoref/content.typ"
#include "autoref/conclusion.typ"
#include "autoref/publications.typ"
EOF2

mkdir -p build
python3 tools/pandoc_preprocess.py --docx "$TMP/disser.typ" build/disser.docx "$TMP/figures"
echo "OK: build/disser.docx"
python3 tools/pandoc_preprocess.py --docx "$TMP/autoref.typ" build/autoref.docx "$TMP/figures"
echo "OK: build/autoref.docx"

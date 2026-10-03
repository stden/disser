#!/bin/sh
# Сборка DOCX-версии диссертации: pandoc читает Typst-разметку частей
# (без template.typ — его context-конструкции старому парсеру pandoc не по зубам).
# Препроцессор заменяет конструкции, неизвестные pandoc 3.1.x (chevron.*).
set -e
cd "$(dirname "$0")/.."
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

cp -r typst/parts "$TMP/parts"
cp -r typst/figures "$TMP/figures"
python3 tools/pandoc_preprocess.py "$TMP/parts"

TITLE=$(python3 -c "
import re
text = open('typst/metadata.typ', encoding='utf-8').read()
print(re.search(r'title: \"([^\"]+)\"', text).group(1))
")

cat > "$TMP/entry.typ" << EOF
= $TITLE

#include "parts/abbreviations.typ"
#include "parts/introduction.typ"
#include "parts/section1.typ"
#include "parts/section2.typ"
#include "parts/section3.typ"
#include "parts/section4.typ"
#include "parts/conclusion.typ"
#include "parts/bibliography.typ"
EOF

mkdir -p build
python3 tools/pandoc_preprocess.py --docx "$TMP/entry.typ" build/disser.docx "$TMP/figures"
echo "OK: build/disser.docx"

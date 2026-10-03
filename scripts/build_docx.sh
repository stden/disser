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

python3 tools/pandoc_preprocess.py --flatten "$TMP/entry.typ" "$TMP/flat.typ"

mkdir -p build
# Схемы: в DOCX — растровые копии (Word ненадёжно отображает SVG)
sed -i "s|\.\./\.\./figures/\([a-z0-9-]*\)\.svg|$TMP/figures/\1.png|g" "$TMP/flat.typ"
pandoc -f typst "$TMP/flat.typ" -o build/dissertation-typst.docx
echo "OK: build/dissertation-typst.docx"

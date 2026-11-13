#!/bin/sh
# Сборка схем диссертации: typst/figures/*.typ → *.svg (для PDF) и *.png (для DOCX)
# (style.typ — общий модуль оформления, отдельно не компилируется).
cd "$(dirname "$0")/.." || exit 1
for src in typst/figures/*.typ; do
  [ "$(basename "$src")" = "style.typ" ] && continue
  typst compile --root typst "$src" "${src%.typ}.svg" || exit 1
  typst compile --root typst --ppi 200 "$src" "${src%.typ}.png" || exit 1
done

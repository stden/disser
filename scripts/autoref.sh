#!/bin/sh
# Сборка автореферата (Typst) в build/autoref.pdf.
# Схемы и typst/stats.json (объём диссертации) обновляет ./scripts/build_typst.sh.
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
typst compile --root . typst/autoref.typ build/autoref.pdf "$@"

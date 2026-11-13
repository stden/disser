#!/bin/sh
# Сборка Typst-версии диссертации в build/disser.pdf и обновление typst/stats.json
# (страницы, рисунки, таблицы, источники — для автореферата).
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
./scripts/build_figures.sh || exit 1
typst compile typst/disser.typ build/disser.pdf "$@" || exit 1
python3 tools/export_stats.py

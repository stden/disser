#!/bin/sh
# Сборка Typst-версии диссертации в build/disser.pdf и обновление typst/stats.json
# (страницы, рисунки, таблицы, источники — для автореферата).
cd "$(dirname "$0")/.." || exit 1
python3 -m tools.thesis_dsl.build "$@"

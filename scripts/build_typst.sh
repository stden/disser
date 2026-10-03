#!/bin/sh
# Сборка Typst-версии диссертации в build/dissertation-typst.pdf
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
./scripts/build_figures.sh || exit 1
typst compile typst/dissertation.typ build/dissertation-typst.pdf "$@"

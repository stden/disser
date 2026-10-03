#!/bin/sh
# Сборка Typst-версии диссертации в build/disser.pdf
cd "$(dirname "$0")/.." || exit 1
mkdir -p build
./scripts/build_figures.sh || exit 1
typst compile typst/disser.typ build/disser.pdf "$@"

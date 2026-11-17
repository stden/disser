#!/bin/sh
# DOCX сохраняет прежнюю Pandoc-разметку частей; DSL раскрывается в копии дерева.
set -eu
cd "$(dirname "$0")/.."
python3 -m tools.thesis_dsl.docx --root "$PWD" --output-dir build
echo "OK: build/disser.docx"
echo "OK: build/autoref.docx"

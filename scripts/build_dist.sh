#!/bin/sh
# Полная сборка артефактов: PDF и DOCX диссертации и автореферата (Typst).
#   PDF: typst compile; DOCX: pandoc через препроцессор tools/pandoc_preprocess.py.
set -e
cd "$(dirname "$0")/.."
mkdir -p build

./scripts/build_typst.sh
./scripts/autoref.sh
./scripts/build_docx.sh

# Готовые PDF — в корень репозитория
cp build/disser.pdf disser.pdf
cp build/autoref.pdf autoref.pdf

echo "Артефакты:"
ls -la disser.pdf autoref.pdf build/disser.pdf build/disser.docx \
       build/autoref.pdf build/autoref.docx

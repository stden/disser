#!/bin/sh
# Полная сборка артефактов: PDF и DOCX диссертации (Typst) и автореферата (LaTeX).
#   диссертация: typst compile + pandoc (через препроцессор tools/pandoc_preprocess.py)
#   автореферат: pdflatex ×2 + pandoc
set -e
cd "$(dirname "$0")/.."
mkdir -p build

./scripts/build_typst.sh
./scripts/build_docx.sh

pdflatex -interaction=nonstopmode -output-directory=build autoref.tex >/dev/null
pdflatex -interaction=nonstopmode -output-directory=build autoref.tex >/dev/null
pandoc -f latex autoref.tex -o build/autoref.docx

# Готовые PDF — в корень репозитория
cp build/disser.pdf disser.pdf
cp build/autoref.pdf autoref.pdf

echo "Артефакты:"
ls -la disser.pdf autoref.pdf build/disser.pdf build/disser.docx \
       build/autoref.pdf build/autoref.docx

#!/bin/sh
# Генерация полного комплекта бумаг для аспирантуры и защиты диссертации
# (Markdown-проекции в defense_materials/generated/ + PDF и DOCX в build/dossier/).
set -eu
cd "$(dirname "$0")/.."
python3 -m tools.thesis_dsl.dossier --root "$PWD" "$@"

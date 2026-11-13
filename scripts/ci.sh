#!/bin/sh
# Проверка и сборка в CI: тесты и линтер согласованности, затем диссертация и автореферат в build/.
set -e
cd "$(dirname "$0")/.."
python3 tools/test_check_typst.py
python3 tools/check_typst.py
./scripts/build_typst.sh
./scripts/autoref.sh

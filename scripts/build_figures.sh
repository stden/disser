#!/bin/sh
# Python-DSL → SVG/PNG двух профилей и общие данные рукописей.
cd "$(dirname "$0")/.." || exit 1
python3 -m tools.thesis_dsl.build --projections-only

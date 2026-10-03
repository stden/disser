#!/usr/bin/env bash
pdflatex block_diagram2.tex
# remove temporary generated files
rm *.aux
rm *.out
rm *.log
# open ready PDF
open block_diagram2.pdf
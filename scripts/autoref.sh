#!/usr/bin/env bash
pdflatex autoref.tex
# remove temporary generated files
rm *.aux
rm *.out
rm *.log
# open ready PDF
open autoref.pdf
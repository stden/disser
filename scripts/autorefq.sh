#!/usr/bin/env bash
pdflatex autorefq.tex
# remove temporary generated files
rm *.aux
rm *.out
rm *.log
# open ready PDF
open autorefq.pdf
#!/bin/bash

# Script to build all PDF files for the dissertation project
# This script compiles all LaTeX files and places the results in the build directory

# Create build directory if it doesn't exist
mkdir -p ../build

echo "Starting build process..."

# Build dissertation files
echo "Building dissertation.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../dissertation.tex

echo "Building dissertation_.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../dissertation_.tex

# Build autoref files
echo "Building autoref.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../autoref.tex

echo "Building autorefq.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../autorefq.tex

# Build diagrams
echo "Building block_diagram.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../block_diagram.tex

echo "Building block_diagram2.tex..."
pdflatex -interaction=nonstopmode -output-directory=../build ../block_diagram2.tex

echo "Build process completed. Check the build directory for PDF files."
echo "All PDF files are available in the 'build' directory."

# List all generated PDF files
echo "Generated PDF files:"
ls -l ../build/*.pdf
@echo off
REM Script to build all PDF files for the dissertation project
REM This script compiles all LaTeX files and places the results in the build directory

REM Create build directory if it doesn't exist
if not exist ..\build mkdir ..\build

echo Starting build process...

REM Build dissertation files
echo Building dissertation.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\dissertation.tex

echo Building dissertation_.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\dissertation_.tex

REM Build autoref files
echo Building autoref.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\autoref.tex

echo Building autorefq.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\autorefq.tex

REM Build diagrams
echo Building block_diagram.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\block_diagram.tex

echo Building block_diagram2.tex...
pdflatex -interaction=nonstopmode -output-directory=..\build ..\block_diagram2.tex

echo Build process completed. Check the build directory for PDF files.
echo All PDF files are available in the 'build' directory.

REM List all generated PDF files
echo Generated PDF files:
dir ..\build\*.pdf
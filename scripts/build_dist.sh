#!/bin/sh
# Полная сборка артефактов: PDF, DOCX, презентации (включая ПОЯ.ppt) и изображения.
set -e
cd "$(dirname "$0")/.."
if [ -d "$HOME/.cargo/bin" ]; then
    PATH="$HOME/.cargo/bin:$PATH"
    export PATH
fi
mkdir -p build

./scripts/build_typst.sh
./scripts/autoref.sh
./scripts/build_docx.sh

if command -v pdftoppm >/dev/null 2>&1 && command -v convert >/dev/null 2>&1 && command -v montage >/dev/null 2>&1; then
    python3 presentation/build.py
    cp presentation/disser-presentation.pdf build/disser-presentation.pdf
fi

if [ -f "presentation/poya/poya.typ" ] && command -v cargo >/dev/null 2>&1 && command -v libreoffice >/dev/null 2>&1 && command -v pdftoppm >/dev/null 2>&1; then
    ./scripts/build_ppt.sh
fi

if command -v pandoc >/dev/null 2>&1; then
    ./scripts/build_dossier.sh
else
    ./scripts/build_dossier.sh --markdown-only
fi

# Готовые PDF — в корень репозитория
cp build/disser.pdf disser.pdf
cp build/autoref.pdf autoref.pdf

echo "Артефакты:"
ls -la disser.pdf autoref.pdf build/disser.pdf build/disser.docx \
       build/autoref.pdf build/autoref.docx
if [ -f "build/ПОЯ.pdf" ]; then
    ls -la ПОЯ.ppt ПОЯ.pdf build/ПОЯ.pdf build/ppt_preview.png
fi
if [ -f "build/dossier/aspirantura-and-defense-pack.pdf" ]; then
    ls -la build/dossier/aspirantura-and-defense-pack.pdf \
           build/dossier/aspirantura-and-defense-pack.docx
fi

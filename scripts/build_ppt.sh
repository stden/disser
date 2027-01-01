#!/bin/sh
# Автоматическая сборка презентации ПОЯ.ppt из Typst-исходников (presentation/poya/poya.typ)
# с помощью Rust-компилятора tools/typst2ppt, а также генерация PDF, PNG-слайдов и превью.
set -eu
cd "$(dirname "$0")/.."

if [ -d "$HOME/.cargo/bin" ]; then
    PATH="$HOME/.cargo/bin:$PATH"
    export PATH
fi

if [ ! -f "presentation/poya/poya.typ" ]; then
    printf 'Не найден главный файл presentation/poya/poya.typ\n' >&2
    exit 1
fi

for tool in cargo typst libreoffice pdftoppm; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'Не найден обязательный инструмент: %s\n' "$tool" >&2
        exit 1
    fi
done

mkdir -p build build/ppt_slides
python3 -m presentation.poya.generate_figures

cargo build --release --manifest-path tools/typst2ppt/Cargo.toml
cargo run --release --quiet --manifest-path tools/typst2ppt/Cargo.toml -- \
    "presentation/poya/poya.typ" \
    -o "ПОЯ.ppt" \
    --root . \
    --pdf "build/ПОЯ.pdf" \
    --slides-dir "build/ppt_slides" \
    --ppi 120 \
    --image-format auto \
    --jpeg-quality 88 \
    --expected-slides 55 \
    --manifest "build/poya_ppt_manifest.json"

cp "build/ПОЯ.pdf" "ПОЯ.pdf"
rm -f build/ppt_preview.png

set -- build/ppt_slides/slide-*.png
if [ -e "$1" ]; then
    if command -v montage >/dev/null 2>&1; then
        montage "$@" -thumbnail 320x240 -bordercolor "#D4DEE3" -border 1 \
            -background "#E6ECEF" -tile 5x11 -geometry +8+8 -strip -colors 256 "PNG8:build/ppt_preview.png"
    fi
    printf 'Собрано из Typst (typst2ppt): ПОЯ.ppt, build/ПОЯ.pdf, ПОЯ.pdf, %d слайдов PNG в build/ppt_slides/\n' "$#"
else
    printf 'Предупреждение: typst2ppt не создал PNG-слайды в build/ppt_slides/\n' >&2
    exit 1
fi

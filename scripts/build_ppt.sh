#!/bin/sh
# Преобразование презентации ПОЯ.ppt в PDF и набор изображений слайдов (PNG).
set -eu
cd "$(dirname "$0")/.."

if [ ! -f "ПОЯ.ppt" ]; then
    printf 'Не найден файл ПОЯ.ppt\n' >&2
    exit 1
fi

mkdir -p build build/ppt_slides
profile_dir=$(mktemp -d "${TMPDIR:-/tmp}/lo-profile.XXXXXX")
trap 'rm -rf "$profile_dir"' EXIT HUP INT TERM

libreoffice --headless -env:UserInstallation="file://$profile_dir" \
    --convert-to pdf --outdir build "ПОЯ.ppt"

cp "build/ПОЯ.pdf" "ПОЯ.pdf"
rm -f build/ppt_slides/slide-*.png build/ppt_preview.png

pdftoppm -png -r 96 "build/ПОЯ.pdf" "build/ppt_slides/slide"

set -- build/ppt_slides/slide-*.png
if [ -e "$1" ]; then
    if command -v montage >/dev/null 2>&1; then
        montage "$@" -thumbnail 320x240 -bordercolor "#D4DEE3" -border 1 \
            -background "#E6ECEF" -tile 5x11 -geometry +8+8 -strip -colors 256 "PNG8:build/ppt_preview.png"
    fi
    printf 'Собрано из ПОЯ.ppt: build/ПОЯ.pdf, ПОЯ.pdf, %d слайдов PNG в build/ppt_slides/\n' "$#"
else
    printf 'Предупреждение: pdftoppm не создал PNG-слайды в build/ppt_slides/\n' >&2
    exit 1
fi

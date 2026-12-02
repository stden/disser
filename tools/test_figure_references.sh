#!/bin/sh
# Проверка номеров в PDF: ./tools/test_figure_references.sh
set -eu
cd "$(dirname "$0")/.."
test_dir=$(mktemp -d "${TMPDIR:-/tmp}/figure-references.XXXXXX")
trap 'rm -rf "$test_dir"' EXIT HUP INT TERM

typst compile --root . tools/fixtures/figure-references.typ "$test_dir/references.pdf"
pdftotext -layout "$test_dir/references.pdf" "$test_dir/references.txt"

while IFS= read -r expected; do
  if ! grep -F "$expected" "$test_dir/references.txt"; then
    printf 'Не найдена строка PDF: %s\n' "$expected" >&2
    exit 1
  fi
done <<'EXPECTED'
Из первой главы в приложение: таблица А.1; рисунок А.1.
Из первой главы во вторую: таблица 2.1; рисунок 2.1.
Из первой главы во введение: таблица В.1.
Из второй главы в первую: таблица 1.1; рисунок 1.1.
Из приложения в первую главу: таблица 1.1; рисунок 1.1.
Из приложения в заключение: таблица З.1.
Внутри приложения: таблица А.1; рисунок А.1.
Таблица 1.1. Таблица первой главы
Таблица 2.1. Таблица второй главы
Таблица А.1. Таблица приложения
Рис. 1.1. Рисунок первой главы
Рис. 2.1. Рисунок второй главы
Рис. А.1. Рисунок приложения
EXPECTED

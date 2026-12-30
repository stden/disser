#!/bin/sh
# Зависимости сборки на Ubuntu: шрифт Times New Roman (msttcorefonts), Python 3, Python-пакеты
# из experiment/requirements.txt и Typst 0.15.1 (нужна подкоманда `typst eval`).
# Общий шаг GitHub Actions, GitLab CI и Bitbucket Pipelines.
set -e
cd "$(dirname "$0")/.."
SUDO=$(command -v sudo || true)
export DEBIAN_FRONTEND=noninteractive
echo "ttf-mscorefonts-installer msttcorefonts/accepted-mscorefonts-eula select true" | $SUDO debconf-set-selections
$SUDO apt-get update
$SUDO apt-get install -y ttf-mscorefonts-installer python3 python3-pip curl xz-utils
curl -fsSL https://github.com/typst/typst/releases/download/v0.15.1/typst-x86_64-unknown-linux-musl.tar.xz | tar -xJ
$SUDO install typst-x86_64-unknown-linux-musl/typst /usr/local/bin/typst
python3 -m pip install --user --break-system-packages -r experiment/requirements.txt

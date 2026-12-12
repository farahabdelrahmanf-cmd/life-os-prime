#!/bin/bash
# Builds css/app.css with the pinned Tailwind v3.4.17 standalone CLI.
# Run after changing classes in index.html or js/*.js, then commit css/app.css.
set -euo pipefail
cd "$(dirname "$0")/.."
VER=v3.4.17
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)  BIN=tailwindcss-linux-x64 ;;
  Linux-aarch64) BIN=tailwindcss-linux-arm64 ;;
  Darwin-arm64)  BIN=tailwindcss-macos-arm64 ;;
  Darwin-x86_64) BIN=tailwindcss-macos-x64 ;;
  *) echo "Unsupported platform"; exit 1 ;;
esac
CACHE="${TMPDIR:-/tmp}/lifeos-tailwind-$VER"
mkdir -p "$CACHE"
if [ ! -x "$CACHE/$BIN" ]; then
  curl -sSL -o "$CACHE/$BIN" "https://github.com/tailwindlabs/tailwindcss/releases/download/$VER/$BIN"
  chmod +x "$CACHE/$BIN"
fi
"$CACHE/$BIN" -c tailwind.config.js -i css/input.css -o css/app.css --minify
echo "Built css/app.css"

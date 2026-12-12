#!/bin/bash
# Exporta os SVGs do elenco para PNG com fundo transparente (usa o Google Chrome).
# Uso: ./exportar_png.sh
set -e
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP="$(mktemp -d)"
mkdir -p png png/gilberto

exporta() { # svg  png  largura  altura
  { echo '<html><body style="margin:0;background:transparent">'; cat "$1"; echo '</body></html>'; } > "$TMP/p.html"
  "$CHROME" --headless --disable-gpu --hide-scrollbars --default-background-color=00000000 \
    --force-device-scale-factor=2 --window-size="$3,$4" --screenshot="$2" "file://$TMP/p.html" 2>/dev/null
}

for f in 0*.svg; do exporta "$f" "png/${f%.svg}.png" 400 960; done
for f in gilberto/*.svg; do n=$(basename "$f" .svg); exporta "$f" "png/gilberto/$n.png" 640 840; done
rm -rf "$TMP"
echo "PNGs exportados em png/"

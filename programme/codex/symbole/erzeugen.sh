#!/bin/bash
# Macht aus den SVG-Vorlagen die Symbole der beiden Plugins, hell und dunkel, mit der Farbe aus plugins.json.
# Aufruf: programme/codex/symbole/erzeugen.sh     danach: uv run bauen.py codex
set -euo pipefail
hier="$(cd "$(dirname "$0")" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "${tmp:?}"' EXIT
for nr in 0 1; do
    plugin="$(plutil -extract "plugins.$nr.name" raw -o - "$hier/../../../plugins.json")"
    farbe="$(plutil -extract "plugins.$nr.farbe" raw -o - "$hier/../../../plugins.json")"
    ziel="$hier/../$plugin/assets"
    mkdir -p "$ziel"
    sed -e "s/GRUND/$farbe/" -e "s/ZEICHEN/#FFFFFF/" "$hier/$plugin.svg" > "$tmp/logo.svg"
    # Dunkel: Flächen getauscht, damit sich das Symbol vom dunklen Hintergrund abhebt
    sed -e "s/GRUND/#FFFFFF/" -e "s/ZEICHEN/$farbe/" "$hier/$plugin.svg" > "$tmp/logo-dark.svg"
    for bild in logo logo-dark; do sips -s format png "$tmp/$bild.svg" --out "$ziel/$bild.png" > /dev/null; done
    echo "Fertig: $plugin"
done

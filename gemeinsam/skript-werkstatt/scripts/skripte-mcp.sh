#!/bin/bash
# Startet die Skript-Suche für Agenten (nur lesen). Findet das Programm auch, wenn der Agent ohne Terminal-Pfade läuft.
set -euo pipefail
for programm in \
    "$(command -v skripte || true)" \
    "$HOME/.local/bin/skripte" \
    "$HOME/Applications/Skript-Bibliothek.app/Contents/Resources/skripte" \
    "/Applications/Skript-Bibliothek.app/Contents/Resources/skripte" \
    "/Volumes/SKRIPTE/Skript-Bibliothek.app/Contents/Resources/skripte"; do
    if [ -n "$programm" ] && [ -x "$programm" ]; then exec "$programm" mcp; fi
done
echo "Die Skript-Bibliothek ist auf diesem Mac nicht eingerichtet. Stick einstecken oder die App installieren." >&2
exit 1

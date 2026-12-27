#!/bin/bash
# Entfernt die Activi-Plugins aus Claude Code, OpenCode, Hermes und Codex. Doppelklick genügt, vorher wird gefragt.
set -euo pipefail
read -r -p "Plugins activi-voice und skript-werkstatt überall entfernen? Dann „ja“ eingeben: " antwort
[ "$antwort" = ja ] || { echo "Nichts geändert."; exit 0; }
exec "$(cd "$(dirname "$0")" && pwd)/einrichten.command" --entfernen

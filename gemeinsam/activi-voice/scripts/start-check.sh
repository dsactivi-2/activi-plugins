#!/bin/bash
# Prüft, ob dieser Mac bereit ist, um Activi Agent Builder, Activi Voice V3 oder A.V.I. zu bauen. Ändert nichts, kostet nichts.
# Aufruf: start-check.sh     Fehlercode 1: etwas Nötiges fehlt. Fehlercode 3: in der Sandbox nicht prüfbar
set -uo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
hier="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=orte.sh
source "$hier/orte.sh"
nicht_abgeschottet
fehlt=0
gut() { printf '  ok     %s\n' "$1"; }
noetig() { printf '  FEHLT  %s\n         -> %s\n' "$1" "$2"; fehlt=$((fehlt + 1)); }
egal() { printf '  offen  %s\n         -> %s\n' "$1" "$2"; }
programm() { # Name, Zweck, Rat, noetig|egal
    if command -v "$1" > /dev/null; then gut "$1 ($2)"; else "$4" "$1 ($2)" "$3"; fi
}

echo "Mac"
if [ "$(uname -m)" = arm64 ]; then gut "Apple-Chip"; else noetig "Apple-Chip" "Die Apps laufen nur auf Macs mit Apple-Chip."; fi
if [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ]; then gut "macOS $(sw_vers -productVersion)"; else noetig "macOS 14" "macOS aktualisieren."; fi

echo "Programme"
programm uv "startet Python" "brew install uv" noetig
programm lk "LiveKit" "brew install livekit-cli" noetig
programm git "Versionen" "xcode-select --install" noetig
if xcrun --find swiftc > /dev/null 2>&1; then gut "swiftc (baut die Fenster)"; else noetig "swiftc (baut die Fenster)" "xcode-select --install"; fi
programm gh "GitHub" "brew install gh" egal
programm gitleaks "sucht Zugangsdaten vor dem Speichern" "brew install gitleaks" egal
programm docker "testet das Online-Paket" "nur vor dem Online-Stellen nötig" egal

echo "Anmeldungen"
anzahl="$(lk project list --json 2> /dev/null | /usr/bin/python3 -I -c '
import json, sys
text = sys.stdin.read()
print(len(json.loads(text[text.index("["):])))' 2> /dev/null || echo 0)"
if [ "$anzahl" -gt 0 ]; then gut "LiveKit ($anzahl Projekte)"; else noetig "LiveKit" "lk cloud auth"; fi
if gh auth status > /dev/null 2>&1; then gut "GitHub"; else egal "GitHub" "gh auth login (nur um Code zu holen oder zu sichern)"; fi
if security find-generic-password -a openai -s "Activi Voice V2 Demo" > /dev/null 2>&1; then
    gut "OpenAI-Key im Schlüsselbund (Gültigkeit nicht geprüft)"
else
    egal "OpenAI-Key" "Activi Voice V3 öffnen und eingeben. Der Agent Builder läuft auch ohne, über LiveKit"
fi
if [[ "$(security find-identity -v -p codesigning 2> /dev/null)" == *"Apple Development"* ]]; then
    gut "Apple-Zertifikat"
else
    egal "Apple-Zertifikat" "Geht auch ohne. macOS fragt dann nach jedem Neubau wieder nach dem Mikrofon"
fi

echo "Internet"
for adresse in https://docs.livekit.io/llms.txt https://api.openai.com; do
    if curl -s -o /dev/null --max-time 10 "$adresse"; then gut "$adresse"; else noetig "$adresse" "Internet prüfen."; fi
done

echo "Code"
"$hier/code-holen.sh" --nur-zeigen

echo
if [ "$fehlt" -eq 0 ]; then echo "Bereit."; else echo "Nicht bereit: $fehlt Punkt(e) fehlen."; exit 1; fi

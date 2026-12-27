#!/bin/bash
# Zeigt, wo der Code der drei Voice-Projekte liegt, und holt Fehlendes von GitHub oder vom Stick. Überschreibt nie etwas.
# Aufruf: code-holen.sh --nur-zeigen | builder | v3 | avi | alle
set -euo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
was="${1:-}"
stick="${STICK:-/Volumes/SKRIPTE}"
basis="$HOME/Activi"
[ -d /Users/Agents ] && [ -w /Users/Agents ] && basis=/Users/Agents

# Kennung | Ordner | Repo | Bündel auf dem Stick
liste="builder|$basis/Agent-Builder|dsactivi-2/activi-agent-builder|Agent-Builder.bundle
v3|$basis/Script Bibliothek|dsactivi-2/skript-bibliothek|Quelltext.bundle
avi|$HOME/Projects/Activi-Voice-Ing|dsactivi-2/Activi-Voice-Ing|"

case "$was" in --nur-zeigen | builder | v3 | avi | alle) ;; *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 2 ;; esac

while IFS='|' read -r kennung ordner repo bund; do
    if [ -d "$ordner/.git" ]; then
        offen="$(git -C "$ordner" status --porcelain | wc -l | tr -d ' ')"
        printf '  ok     %-8s %s (Zweig %s, %s ungespeicherte Änderungen)\n' "$kennung" "$ordner" "$(git -C "$ordner" branch --show-current)" "$offen"
        continue
    fi
    if [ -e "$ordner" ]; then
        printf '  offen  %-8s %s gibt es, ist aber kein Git-Ordner. Nichts geändert.\n' "$kennung" "$ordner"
        continue
    fi
    if [ "$was" != alle ] && [ "$was" != "$kennung" ]; then
        printf '  offen  %-8s noch nicht auf diesem Mac -> code-holen.sh %s\n' "$kennung" "$kennung"
        continue
    fi
    mkdir -p "$(dirname "$ordner")"
    if command -v gh > /dev/null && gh auth status > /dev/null 2>&1 && gh repo clone "$repo" "$ordner" -- --quiet; then
        printf '  geholt %-8s %s (von GitHub)\n' "$kennung" "$ordner"
    elif [ -n "$bund" ] && [ -f "$stick/Programm/$bund" ]; then
        git clone --quiet --branch main "$stick/Programm/$bund" "$ordner"
        git -C "$ordner" remote set-url origin "https://github.com/$repo.git"
        printf '  geholt %-8s %s (vom Stick, kann älter sein als GitHub)\n' "$kennung" "$ordner"
    else
        printf '  FEHLT  %-8s Weder GitHub noch Stick erreichbar. gh auth login oder Stick einstecken.\n' "$kennung"
        exit 1
    fi
done <<< "$liste"

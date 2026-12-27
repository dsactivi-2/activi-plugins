#!/bin/bash
# Kostenlose Prüfung vor „fertig“: Tests, Schreibweise, Zugangsdaten. Ruft kein Modell auf und berührt keine laufende App.
# Aufruf: pruefen.sh builder [--schnell] | v3 | avi     --schnell: ohne die drei Probe-Agenten
set -euo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
unset VIRTUAL_ENV
hier="$(cd "$(dirname "$0")" && pwd)"
basis="$HOME/Activi"
[ -d /Users/Agents/Agent-Builder ] || [ -d "/Users/Agents/Script Bibliothek" ] && basis=/Users/Agents
schritt() { printf '\n== %s\n' "$1"; }
gefunden() { echo "Fehler: Mögliche Zugangsdaten $1. Nicht hochladen." >&2; exit 1; }
zugangsdaten() {
    command -v gitleaks > /dev/null || { echo "NICHT GEPRÜFT: gitleaks fehlt (brew install gitleaks)"; return; }
    gitleaks git --no-banner --redact --log-level error "$1" || gefunden "im Git-Verlauf"
    git -C "$1" diff HEAD | gitleaks stdin --no-banner --redact --log-level error || gefunden "in offenen Änderungen"
    echo "Nichts gefunden (neue, noch nicht mit git add erfasste Dateien sind nicht dabei)"
}

case "${1:-}" in
    builder)
        ordner="${BUILDER_QUELLE:-$basis/Agent-Builder}"
        cd "$ordner"
        schritt "Schreibweise und Tests"
        uv run --quiet ruff format --check .
        uv run --quiet ruff check .
        uv run --quiet pytest -q
        if [ "${2:-}" != --schnell ]; then
            tmp="$(mktemp -d)"
            trap 'rm -rf "${tmp:?}"' EXIT
            export BUILDER_ZIEL="$tmp/agenten" BUILDER_ABLAGE="$tmp/ablage" BUILDER_PROTOKOLL="$tmp/log" PYTHONDONTWRITEBYTECODE=1
            for art in duplex realtime baukasten; do
                schritt "Probe-Agent: $art"
                uv run --quiet --no-project --python 3.13 python "$hier/probe-agent.py" "$ordner/programm" "$art" "$tmp/$art"
                (cd "$tmp/$art" && uv sync --locked --quiet && uv run --quiet pytest -q)
            done
        fi
        ;;
    v3)
        ordner="${V3_QUELLE:-$basis/Script Bibliothek}"
        cd "$ordner/skripte/Voice-Agenten/voice-demo"
        schritt "Tests"
        uv run --quiet pytest -q
        ;;
    avi)
        ordner="${AVI_QUELLE:-$HOME/Projects/Activi-Voice-Ing}"
        cd "$ordner"
        schritt "Tests"
        if [ -z "$(find tests -name 'test_*.py')" ]; then
            echo "Es gibt noch keinen Code und keine Tests. Damit ist nichts geprüft."
            exit 1
        fi
        uv run --quiet pytest -q
        ;;
    *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 2 ;;
esac
schritt "Zugangsdaten"
zugangsdaten "$ordner"
printf '\nKostenlose Prüfung bestanden. Ein echtes Gespräch ist damit noch nicht geprüft.\n'

#!/bin/bash
# Richtet die Activi-Plugins für Claude Code, OpenCode, Hermes und Codex ein oder erneuert sie. Doppelklick genügt.
# Vom Stick gestartet, legt es zuerst eine Kopie auf dem Mac an. Ersetzt nur, was von hier stammt.
set -euo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
hier="$(cd "$(dirname "$0")" && pwd)"
plugins="activi-voice skript-werkstatt"
markt="activi-plugins"

# --- Vom Stick: Die Plugins brauchen einen festen Platz auf dem Mac
if [ ! -d "$hier/.git" ]; then
    bund="$hier/Programm/Activi-Plugins.bundle"
    [ -f "$bund" ] || { echo "Fehler: $bund fehlt."; exit 1; }
    ziel="$HOME/Activi/Activi-Plugins"
    [ -d /Users/Agents ] && [ -w /Users/Agents ] && ziel=/Users/Agents/Activi-Plugins
    if [ -d "$ziel/.git" ]; then
        git -C "$ziel" pull --quiet --ff-only "$bund" main || echo "Hinweis: $ziel hat eigene Änderungen. Der Stand dort bleibt."
    else
        mkdir -p "$(dirname "$ziel")"
        git clone --quiet --branch main "$bund" "$ziel"
        git -C "$ziel" remote set-url origin https://github.com/dsactivi-2/activi-plugins.git
    fi
    exec "$ziel/einrichten.command"
fi

gut="" schlecht=""
melde() { if [ "$2" -eq 0 ]; then gut="$gut $1"; else schlecht="$schlecht $1"; fi; }

claude_plugins() {
    if claude plugin marketplace list 2> /dev/null | grep -w "$markt" > /dev/null; then
        claude plugin marketplace update "$markt" || return 1
    else
        claude plugin marketplace add "$hier" || return 1
    fi
    for p in $plugins; do
        claude plugin install "$p@$markt" && claude plugin update "$p@$markt" || return 1
    done
}
codex_plugins() {
    codex plugin marketplace list 2> /dev/null | grep -w "$markt" > /dev/null || codex plugin marketplace add "$hier" || return 1
    for p in $plugins; do codex plugin add "$p@$markt" || return 1; done
}
hermes_plugins() {
    for p in $plugins; do hermes plugins install "file://$hier#plugins/$p" --force --enable || return 1; done
}
opencode_plugins() {
    local ordner="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/plugins" p
    for p in $plugins; do
        if [ -e "$ordner/$p" ] && [ ! -e "$ordner/$p/.aus-activi-plugins" ]; then
            echo "Übersprungen, gibt es schon von woanders: $ordner/$p"
            return 1
        fi
        mkdir -p "$ordner" || return 1
        rm -rf "${ordner:?}/$p" || return 1
        ditto "$hier/plugins/$p" "$ordner/$p" && touch "$ordner/$p/.aus-activi-plugins" || return 1
    done
}

for programm in claude opencode hermes codex; do
    command -v "$programm" > /dev/null || continue
    echo "== $programm"
    if "${programm}_plugins" < /dev/null; then melde "$programm" 0; else melde "$programm" 1; fi
done

# Die Einzel-Skills der früheren Version würden die neuen verdecken. Sie kommen in den Papierkorb, wenn alles geklappt hat.
if [ -n "$gut" ] && [ -z "$schlecht" ]; then
    for ordner in "$HOME/.claude" "$HOME/.agents" "$HOME/.codex" "$HOME/.config/opencode" "$HOME/.hermes"; do
        for skill in skript-bibliothek voice-agent-bauen; do
            alt="$ordner/skills/$skill"
            [ -e "$alt/.aus-skript-bibliothek" ] || continue
            mv "$alt" "$HOME/.Trash/$skill-alt-$(date +%Y%m%d-%H%M%S)-$RANDOM"
            echo "Alte Version in den Papierkorb gelegt: $alt"
        done
    done
fi

echo
[ -z "$gut" ] || echo "Eingerichtet:$gut"
[ -z "$schlecht" ] || { echo "Nicht geklappt:$schlecht (siehe Meldungen oben)"; exit 1; }
[ -n "$gut" ] || { echo "Keines der Programme ist auf diesem Mac installiert."; exit 1; }
echo "Fertig. Laufende Programme bitte neu starten, dann sind die Plugins da."

#!/bin/bash
# Richtet die Activi-Plugins für Claude Code, OpenCode, Hermes und Codex ein oder erneuert sie. Doppelklick genügt.
# Zusatz: --pruefen (nur nachsehen), --entfernen, --nur claude (auch codex, hermes, opencode)
#
# Die Programme benutzen nie den Arbeitsordner, sondern eine feste Kopie des letzten gespeicherten Stands. Halbfertiges kommt so nicht an.
set -euo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
hier="$(cd "$(dirname "$0")" && pwd)"
ablage="$HOME/.local/share/activi-plugins"
stand="$ablage/stand"
github="https://github.com/dsactivi-2/activi-plugins.git"
was=installieren
programme="claude opencode hermes codex"
while [ $# -gt 0 ]; do
    case "$1" in
        --pruefen) was=pruefen ;;
        --entfernen) was=entfernen ;;
        --nur) programme="${2:?Welches Programm?}"; shift ;;
        *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 2 ;;
    esac
    shift
done
for programm in $programme; do
    case "$programm" in claude | opencode | hermes | codex) ;; *) echo "Unbekanntes Programm: $programm" >&2; exit 2 ;; esac
done

# Holt den letzten gespeicherten Stand in einen Nebenordner. Der eingerichtete Stand bleibt dabei unberührt.
stand_holen() {
    local quelle
    if [ -e "$hier/.git" ]; then
        quelle="$hier"
        [ -z "$(git -C "$hier" status --porcelain)" ] || echo "Hinweis: Hier gibt es ungespeicherte Änderungen. Es zählt der letzte gespeicherte Stand."
    else
        quelle="$hier/Programm/Activi-Plugins.bundle" # auf dem Stick
        [ -f "$quelle" ] || { echo "Fehler: $quelle fehlt."; return 1; }
    fi
    mkdir -p "$ablage" || return 1
    neu="$(mktemp -d "$ablage/stand.neu.XXXXXX")" || return 1
    git clone --quiet --no-hardlinks --branch main "$quelle" "$neu" && git -C "$neu" remote set-url origin "$github"
}

# Claude Code liest direkt aus dem Stand. Deshalb wird der neue geprüft, bevor er den alten ersetzt.
stand_erneuern() {
    local commit meldung ergebnis=0
    stand_holen || return 1
    if [ -d "$stand/.git" ]; then
        commit="$(git -C "$neu" rev-parse HEAD)" && git -C "$stand" fetch --quiet "$neu" main || return 1
        if ! git -C "$stand" merge-base --is-ancestor HEAD "$commit"; then
            echo "Hinweis: Auf diesem Mac ist schon ein neuerer oder anderer Stand eingerichtet. Er bleibt."
            return
        fi
    fi
    meldung="$(STAND="$neu" bash "$neu/programme/claude/einrichten.sh" vorpruefen 2>&1 < /dev/null)" || ergebnis=$?
    case "$ergebnis" in 0 | 2) ;; *) echo "$meldung"; echo "Der neue Stand ist beschädigt."; return 1 ;; esac
    if [ -d "$stand/.git" ]; then
        git -C "$stand" reset --quiet --hard "$commit" && git -C "$stand" clean -fdxq
    else
        mv "$neu" "$stand"
    fi
}

neu=""
trap '[ -z "$neu" ] || rm -rf "$neu"' EXIT
trap 'exit 1' INT TERM HUP
if [ "$was" = installieren ]; then stand_erneuern || { echo "Fehler: Der neue Stand ließ sich nicht übernehmen. Nichts geändert."; exit 1; }; fi
# Entfernen klappt auch, wenn nur die erste Version da ist. Sie hatte noch keinen festen Stand.
if [ "$was" = entfernen ] && [ ! -d "$stand/programme" ]; then stand_holen || exit 1; stand="$neu"; fi
[ -d "$stand/programme" ] || { echo "Auf diesem Mac ist noch nichts eingerichtet."; exit 1; }

# Jedes Programm hat einen eigenen Einrichter. Fehlercode 2 heißt: Das Programm gibt es hier nicht.
gut="" schlecht=""
for programm in $programme; do
    echo "== $programm"
    ergebnis=0
    STAND="$stand" bash "$stand/programme/$programm/einrichten.sh" "$was" < /dev/null || ergebnis=$?
    case "$ergebnis" in
        0) gut="$gut $programm" ;;
        2) echo "Nicht auf diesem Mac, ausgelassen." ;;
        *) schlecht="$schlecht $programm" ;;
    esac
done

# Die Einzel-Skills der ersten Version würden die neuen verdecken. Sie kommen in den Papierkorb, wenn alles geklappt hat.
if [ "$was" = installieren ] && [ -n "$gut" ] && [ -z "$schlecht" ]; then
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
[ -z "$schlecht" ] || { echo "Nicht geklappt:$schlecht (siehe Meldungen oben)"; [ -z "$gut" ] || echo "Geklappt:$gut"; exit 1; }
[ -n "$gut" ] || { echo "Keines der Programme ist auf diesem Mac installiert."; exit 1; }
case "$was" in
    installieren) echo "Eingerichtet:$gut"; echo "Fertig. Falls oben nichts anderes steht, laufende Programme bitte neu starten." ;;
    pruefen) echo "In Ordnung:$gut" ;;
    entfernen)
        if [ "$programme" = "claude opencode hermes codex" ] && [ "$stand" != "$neu" ]; then mv "$stand" "$HOME/.Trash/activi-plugins-stand-$(date +%Y%m%d-%H%M%S)"; fi
        echo "Entfernt:$gut. Deine Projekte, Skripte, Berichte und Erfahrungen bleiben."
        ;;
esac

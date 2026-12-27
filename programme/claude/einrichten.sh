#!/bin/bash
# Richtet die Plugins in Claude Code ein, prüft oder entfernt sie. Wird von einrichten.command gestartet.
# Aufruf: STAND=/pfad/zum/stand einrichten.sh vorpruefen | installieren | pruefen | entfernen
# Fehlercodes: 0 gut, 1 Fehler, 2 Claude Code ist nicht installiert
#
# Claude Code liest die Plugins direkt aus dem Ordner STAND. Eine lokale Git-Quelle (file://) nimmt es für Marktplätze nicht an (geprüft mit 2.1.358).
set -uo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
was="${1:-}"
: "${STAND:?STAND fehlt}"
markt=activi-plugins
plugins="activi-voice skript-werkstatt"

if ! command -v claude > /dev/null; then
    [ ! -d /Applications/Claude.app ] || echo "Die Claude-App ist da, aber der Befehl claude fehlt. Er gehört zu Claude Code und wird zum Einrichten gebraucht."
    exit 2
fi

# Startet „claude plugin …“ und zeigt die Ausgabe nur bei einem Fehler
leise() {
    local ausgabe
    ausgabe="$(claude plugin "$@" 2>&1 < /dev/null)" && return
    echo "Fehler bei: claude plugin $*"
    echo "$ausgabe"
    return 1
}
auswerten() { /usr/bin/python3 -I -c "import json, os, sys; liste = json.load(sys.stdin); markt, wert = sys.argv[1:]
$1" "$markt" "${2:-}"; }

# Woher der Marktplatz heute kommt: Ordner, Repo oder Adresse. Leer, wenn es ihn nicht gibt
quelle() {
    claude plugin marketplace list --json < /dev/null | auswerten '
for m in liste:
    if m["name"] == markt: print(m.get("path") or m.get("repo") or m.get("url") or "unbekannt")'
}
# Unsere Plugins, eine Zeile je Plugin: Name, Version, an oder aus, Fehler
liste() {
    claude plugin list --json < /dev/null | auswerten '
for p in liste:
    name, _, von = p["id"].partition("@")
    if von == markt and p.get("scope") == "user":
        print(name, p.get("folderVersion") or p["version"], "an" if p["enabled"] else "aus", " ".join(p.get("errors", [])).replace("\n", " "))'
}
gleicher_ordner() { [ -d "$1" ] && [ "$(cd "$1" && pwd -P)" = "$(cd "$STAND" && pwd -P)" ]; }
soll() { plutil -extract version raw -o - "$STAND/pakete/claude/$1/.claude-plugin/plugin.json"; }

# Trägt eine Quelle ein und holt die genannten Plugins von dort. Was der Nutzer ausgeschaltet hatte, bleibt aus
eintragen() { # Quelle, Plugins
    local p
    leise marketplace add "$1" || return 1
    for p in $2; do leise install "$p@$markt" || return 1; done
    ausschalten
}
ausschalten() {
    local p
    for p in $aus; do claude plugin disable "$p@$markt" > /dev/null 2>&1 < /dev/null; done
    return 0
}
zurueck() {
    local jetzt
    trap '' INT TERM HUP # ein zweites Strg+C soll das hier nicht unterbrechen
    echo "Der Wechsel hat nicht geklappt. Die bisherige Quelle wird wieder eingetragen."
    claude plugin marketplace remove "$markt" > /dev/null 2>&1 < /dev/null
    eintragen "$alt" "$vorher" || echo "Auch das hat nicht geklappt. Bitte einrichten.command noch einmal starten."
    # Im alten Ordner kann inzwischen eine andere Version liegen. Deshalb nennen, was wirklich da ist
    jetzt="$(quelle)"
    echo "Jetzt eingerichtet, Quelle ${jetzt:-keine}:"
    liste | awk '{ fehler = $0; sub(/^[^ ]+ [^ ]+ [^ ]+ ?/, "", fehler)
        print "  " $1 " " $2 ($3 == "aus" ? ", ausgeschaltet" : "") (fehler ? ", lädt nicht: " fehler : "") } END { if (!NR) print "  nichts" }'
}

# Ist der Stand in Ordnung? Der Katalog allein genügt nicht: Fehler in einem Skill zeigt erst die Prüfung des einzelnen Plugins
vorpruefen() {
    local p
    leise validate "$STAND" || return 1
    for p in $plugins; do leise validate "$STAND/pakete/claude/$p" || return 1; done
}

installieren() {
    local p
    vorpruefen || { echo "Der neue Stand ist beschädigt. Nichts geändert."; return 1; }
    if ! alt="$(quelle)" || ! bestand="$(liste)"; then echo "Fehler: Claude Code nennt seine Plugins nicht. Nichts geändert."; return 1; fi
    vorher="$(awk '{print $1}' <<< "$bestand")"
    aus="$(awk '$3 == "aus" {print $1}' <<< "$bestand")"

    if [ -z "$alt" ]; then
        eintragen "$STAND" "$plugins" || return 1
    elif gleicher_ordner "$alt"; then
        leise marketplace update "$markt" || return 1
        for p in $plugins; do leise install "$p@$markt" && leise update "$p@$markt" || return 1; done
        ausschalten
    else
        echo "Bisherige Quelle: $alt"
        trap 'zurueck; exit 1' INT TERM HUP
        leise marketplace remove "$markt" || { echo "Nichts geändert."; return 1; }
        if ! eintragen "$STAND" "$plugins" || ! pruefen; then zurueck; return 1; fi
        trap - INT TERM HUP
        return
    fi
    pruefen
}

pruefen() {
    local p jetzt bestand name version zustand fehler schlecht=0
    if ! jetzt="$(quelle)" || ! bestand="$(liste)"; then echo "Fehler: Claude Code nennt seine Plugins nicht."; return 1; fi
    [ -n "$jetzt" ] || { echo "In Claude Code ist noch nichts eingerichtet."; return 1; }
    gleicher_ordner "$jetzt" || { echo "Claude Code nutzt noch die alte Quelle: $jetzt"; schlecht=1; }
    for p in $plugins; do
        read -r name version zustand fehler <<< "$(awk -v p="$p" '$1 == p' <<< "$bestand")"
        if [ -z "$name" ]; then
            echo "$p fehlt."; schlecht=1
        elif [ -n "$fehler" ]; then
            echo "$p lädt nicht: $fehler"; schlecht=1
        elif [ "$version" != "$(soll "$p")" ]; then
            echo "$p hat Version $version statt $(soll "$p")."; schlecht=1
        elif [ "$zustand" = aus ]; then
            echo "$p $version ist da, aber von dir ausgeschaltet. Das bleibt so."
        else
            echo "$p $version ist da."
        fi
    done
    return "$schlecht"
}

entfernen() {
    local alt bestand p
    if ! alt="$(quelle)" || ! bestand="$(liste)"; then echo "Fehler: Claude Code nennt seine Plugins nicht. Nichts geändert."; return 1; fi
    if [ -z "$alt$bestand" ]; then echo "War nicht eingerichtet."; return 0; fi
    if [ -n "$alt" ]; then
        leise marketplace remove "$markt" || return 1
    else
        while read -r p _; do leise uninstall "$p@$markt" || return 1; done <<< "$bestand"
    fi
    if ! alt="$(quelle)" || ! bestand="$(liste)" || [ -n "$alt$bestand" ]; then echo "Fehler: Es ist noch etwas übrig."; return 1; fi
    echo "Plugins entfernt."
}

case "$was" in
    vorpruefen | installieren | pruefen | entfernen) "$was" ;;
    *) sed -n '2,4p' "$0" | sed 's/^# //'; exit 1 ;;
esac

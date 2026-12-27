#!/bin/bash
# Richtet die beiden Plugins für OpenCode ein: Ordnerkopie nach ~/.config/opencode/plugins.
# Aufruf: STAND=… bash einrichten.sh installieren|pruefen|entfernen     Fehlercodes: 0 gut, 1 Fehler, 2 OpenCode nicht installiert
#
# Ein laufendes OpenCode wird nur abgefragt, nie gestartet, beendet oder neu geladen. Es bemerkt den Austausch der Ordner von selbst.
set -euo pipefail
export PATH="$HOME/.local/bin:$HOME/.opencode/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
was="${1:-}"
hier="$(cd "$(dirname "$0")" && pwd)"
pakete="${STAND:?}/pakete/opencode"
konfig="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
ordner="$konfig/plugins"
anmeldung="${XDG_STATE_HOME:-$HOME/.local/state}/opencode/service.json"
marke=.aus-activi-plugins
plugins="activi-voice skript-werkstatt"
tmp="" getauscht="" fertig="" antwort=""

version() { sed -n 's/^  "version": "\(.*\)",*$/\1/p' "$1/package.json" 2> /dev/null || true; }
startbar() { (cd "$1" && find . -type f -perm -u+x -not -path '*/.ruff_cache/*' -not -path '*/__pycache__/*' | sort); }
gleich() {
    diff -rq -x "$marke" -x .DS_Store -x .ruff_cache -x __pycache__ "$pakete/$1" "$2" > /dev/null 2>&1 &&
        [ "$(startbar "$pakete/$1")" = "$(startbar "$2")" ]
}
fremd() { [ -e "$ordner/$1" ] || [ -L "$ordner/$1" ] || return 1; [ ! -e "$ordner/$1/$marke" ] || [ -L "$ordner/$1" ]; }

einstellungen() { cat "$konfig/opencode.json" "$konfig/opencode.jsonc" 2> /dev/null | grep -v '^[[:space:]]*//' || true; }
# „-name“ unter „plugins“ schaltet ein Plugin ab, ein späteres „name“ wieder an. Der letzte Eintrag gilt.
aus() { [[ "$(einstellungen | grep -oE "\"(-?$1|-\*)\"[[:space:]]*:?" | grep -v ':$' | tail -1)" == '"-'* ]]; }

# Räumt immer auf. Ist etwas schiefgegangen, kommt der alte Stand zurück.
aufraeumen() {
    local p
    [ -n "$tmp" ] || return 0
    if [ -z "$fertig" ]; then
        for p in $plugins; do
            if [ -d "$tmp/alt/$p" ]; then
                if rm -rf "${ordner:?}/$p" && mv "$tmp/alt/$p" "$ordner/$p"; then
                    echo "Der alte Stand von $p ist wieder da."
                else
                    echo "Fehler: Der alte Stand von $p liegt noch in $tmp/alt und muss von Hand zurück nach $ordner."
                    return 0
                fi
            elif [[ " $getauscht " == *" $p "* ]]; then
                rm -rf "${ordner:?}/$p"
            fi
        done
    fi
    rm -rf "${tmp:?}"
}
trap aufraeumen EXIT
trap 'exit 1' INT TERM HUP

frage() { # Pfad, Zieldatei, Arbeitsort. Das Passwort aus der Anmeldedatei des Dienstes geht über stdin, nie als Angabe.
    local url
    url="$(plutil -extract url raw -o - "$anmeldung" 2> /dev/null)" || return 1
    printf 'user = "opencode:%s"\n' "$(plutil -extract password raw -o - "$anmeldung" 2> /dev/null)" |
        curl --silent --fail --noproxy '*' --max-time 10 -K - -G "$url/api/$1" ${3:+--data-urlencode "location[directory]=$3"} -o "$2" 2> /dev/null
}

# Vergleicht den laufenden Dienst mit den genannten Plugins, Ausgabe siehe nachsehen.js. Fehlercode 1: nicht prüfbar.
dienst() {
    local ablage ort was p orte=() ergebnis=1
    [ -f "$anmeldung" ] || return 1
    ablage="$(mktemp -d)"
    for p in "$@"; do orte+=("$ordner/$p"); done
    # Nur ein Arbeitsort, der schon offen ist. Ein neuer würde die MCP-Server des Nutzers starten.
    if frage debug/location "$ablage/orte" && ort="$(plutil -extract 0.directory raw -o - "$ablage/orte" 2> /dev/null)"; then
        ergebnis=0
        # „plugin“ zuletzt: Manche Fehler bemerkt OpenCode erst, wenn Skills, Befehle und MCP abgefragt werden.
        for was in skill command mcp plugin; do frage "$was" "$ablage/$was" "$ort" || ergebnis=1; done
        [ "$ergebnis" = 1 ] || osascript -l JavaScript "$hier/nachsehen.js" "$ablage" "${orte[@]}" 2> /dev/null || ergebnis=1
    fi
    rm -rf "${ablage:?}"
    return "$ergebnis"
}

# Der Dienst braucht nach dem Austausch einige Sekunden. Ein Fehler zählt erst, wenn er viermal nacheinander gemeldet wird.
nachpruefen() {
    local versuch p an=() fehler=0
    for p in $plugins; do
        if aus "$p"; then echo "$p ist da, aber von dir ausgeschaltet. Das bleibt so."; else an+=("$p"); fi
    done
    [ "${#an[@]}" -gt 0 ] || return 0
    for versuch in 1 2 3 4 5 6 7 8 9 10; do
        if ! antwort="$(dienst "${an[@]}")"; then
            echo "Die Dateien sind vollständig. Ob OpenCode sie lädt, ist noch nicht geprüft: Es läuft nicht, antwortet nicht oder hat kein Projekt offen."
            return 0
        fi
        grep -qE '^(wartet|fehler) ' <<< "$antwort" || break
        if grep -q '^fehler ' <<< "$antwort"; then fehler=$((fehler + 1)); else fehler=0; fi
        [ "$fehler" -lt 4 ] || break
        [ "$versuch" = 10 ] || sleep 2
    done
    if grep '^fehler ' <<< "$antwort"; then
        echo "Fehler: OpenCode meldet, dass es das Plugin nicht laden kann."
        return 1
    elif grep -q '^wartet ' <<< "$antwort"; then
        echo "Die Dateien sind vollständig, aber das laufende OpenCode benutzt sie noch nicht. Bitte OpenCode neu starten."
    else
        echo "Das laufende OpenCode benutzt diese Version: ${an[*]}"
    fi
    ! grep -q '^suche-aus' <<< "$antwort" || echo "Hinweis: Die Skript-Suche läuft nicht. Ist die App „Skript-Bibliothek“ eingerichtet?"
}

# Gleichnamiges an anderen Orten gewinnt in OpenCode gegen ein Plugin. Es gehört nicht uns, also nur melden.
melde_doppelte() {
    local p pfad name ort namen=""
    for pfad in "$pakete"/*/skills/*/; do namen="$namen|$(basename "$pfad")"; done
    {
        sed -n 's/^verdeckt //p' <<< "$antwort"
        for ort in "$HOME/.claude/skills" "$HOME/.agents/skills" "$konfig/skill" "$konfig/skills"; do
            find -L "$ort" -maxdepth 5 -name '*.md' 2> /dev/null | grep -E "/(${namen#|})/SKILL\.md$|/skills?/(${namen#|})\.md$" || true
        done
    } | sort -u | while read -r pfad; do
        # Skills mit dieser Marke räumt einrichten.command danach selbst weg.
        [ -e "$(dirname "$pfad")/.aus-skript-bibliothek" ] || echo "Hinweis: $pfad heißt genauso und wird von OpenCode statt unserem Skill benutzt."
    done
    for p in $plugins; do
        while read -r name; do
            for ort in "$konfig/command" "$konfig/commands"; do
                [ ! -e "$ort/$name.md" ] || echo "Hinweis: $ort/$name.md heißt genauso und wird von OpenCode statt unserem Befehl benutzt."
            done
            if einstellungen | grep -E "\"$name\"[[:space:]]*:" > /dev/null; then
                echo "Hinweis: In deinen OpenCode-Einstellungen steht schon „$name“. OpenCode benutzt deinen Eintrag statt unserem."
            fi
        done < <(sed -nE '/^  "(befehle|mcp)"/,/^  ]/s/^      "name": "(.*)",$/\1/p' "$pakete/$p/inhalt.json")
    done
}

installieren() {
    local p offen=""
    for p in $plugins; do
        [ -f "$pakete/$p/inhalt.json" ] || { echo "Fehler: Das Paket $p fehlt im Stand. Nichts geändert."; return 1; }
        if fremd "$p"; then echo "Fehler: $ordner/$p stammt nicht von hier und bleibt. Nichts geändert."; return 1; fi
        gleich "$p" "$ordner/$p" || offen="$offen $p"
    done
    if [ -n "$offen" ]; then
        # Neben „plugins“, nicht darin: So sieht OpenCode nie einen halben Ordner, und mv bleibt auf demselben Laufwerk.
        if ! mkdir -p "$ordner" 2> /dev/null || [ ! -w "$ordner" ] || ! tmp="$(mktemp -d "$konfig/.activi-neu.XXXXXX" 2> /dev/null)"; then
            echo "Fehler: Im Ordner $konfig fehlt das Schreibrecht. Nichts geändert."
            return 1
        fi
        mkdir "$tmp/neu" "$tmp/alt"
        for p in $offen; do
            if ! ditto "$pakete/$p" "$tmp/neu/$p" || ! gleich "$p" "$tmp/neu/$p"; then
                echo "Fehler: $p ließ sich nicht vollständig kopieren. Ist der Speicher voll?"
                return 1
            fi
            touch "$tmp/neu/$p/$marke"
        done
        for p in $offen; do
            if [ -e "$ordner/$p" ] && ! mv "$ordner/$p" "$tmp/alt/$p" 2> /dev/null; then
                echo "Fehler: $ordner/$p lässt sich nicht ersetzen. Vielleicht fehlt das Schreibrecht."
                return 1
            fi
            getauscht="$getauscht $p"
            mv "$tmp/neu/$p" "$ordner/$p" 2> /dev/null || { echo "Fehler: $p ließ sich nicht nach $ordner legen."; return 1; }
        done
    fi
    nachpruefen || return 1
    fertig=ja
    rm -rf "${konfig:?}"/.activi-neu.* # auch Reste eines hart abgebrochenen Laufs
    for p in $plugins; do echo "$p: Version $(version "$ordner/$p")"; done
    melde_doppelte
}

pruefen() {
    local p ergebnis=0
    for p in $plugins; do
        if [ ! -e "$ordner/$p" ]; then
            echo "Fehlt: $p"
        elif fremd "$p"; then
            echo "Fehler: $ordner/$p stammt nicht von hier."
        elif ! gleich "$p" "$ordner/$p"; then
            echo "Veraltet oder verändert: $p (da ist $(version "$ordner/$p"), erwartet $(version "$pakete/$p"))"
        else
            echo "$p: Version $(version "$ordner/$p"), alle Dateien vollständig"
            continue
        fi
        ergebnis=1
    done
    [ "$ergebnis" = 0 ] || return 1
    nachpruefen || return 1
    melde_doppelte
}

entfernen() {
    local p ergebnis=0
    for p in $plugins; do
        [ -e "$ordner/$p" ] || [ -L "$ordner/$p" ] || continue
        if fremd "$p"; then echo "Bleibt, stammt nicht von hier: $ordner/$p"; continue; fi
        mkdir -p "$HOME/.Trash"
        if mv "$ordner/$p" "$HOME/.Trash/$p-opencode-$(date +%Y%m%d-%H%M%S)-$RANDOM" 2> /dev/null && [ ! -e "$ordner/$p" ]; then
            echo "In den Papierkorb gelegt: $p"
        else
            echo "Fehler: $ordner/$p ließ sich nicht entfernen. Vielleicht fehlt das Schreibrecht."
            ergebnis=1
        fi
    done
    return "$ergebnis"
}

da=""
for p in $plugins; do [ ! -e "$ordner/$p" ] || da=ja; done
if ! command -v opencode > /dev/null && [ ! -d /Applications/OpenCode.app ] && [ ! -d "$HOME/Applications/OpenCode.app" ]; then
    # Ist OpenCode schon gelöscht, sollen unsere Reste trotzdem weg können.
    [ "$was" = entfernen ] && [ -n "$da" ] || exit 2
fi
case "$was" in
    installieren | pruefen | entfernen) "$was" ;;
    *) sed -n '3p' "$0" | sed 's/^# //'; exit 1 ;;
esac

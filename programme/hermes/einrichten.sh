#!/bin/bash
# Richtet die Activi-Plugins in Hermes ein, prüft oder entfernt sie. Wird von einrichten.command mit STAND gestartet.
# Aufruf: einrichten.sh installieren|pruefen|entfernen     Fehlercodes: 0 gut, 1 Fehler, 2 Hermes fehlt
set -uo pipefail
command -v hermes > /dev/null || exit 2
: "${STAND:?STAND fehlt. Bitte einrichten.command starten.}"
# Immer das Standardprofil, auch wenn gerade ein anderes gewählt ist
export HERMES_HOME="$HOME/.hermes"
orte="$HERMES_HOME/plugins"
plugins="activi-voice skript-werkstatt"

h() { hermes -p default "$@" < /dev/null 2>&1; }
paket() { echo "$STAND/pakete/hermes/$1"; }
soll() { echo "file://$STAND#pakete/hermes/$1"; }
quelle() { plutil -extract "$1.source" raw -o - "$orte/.install-metadata.json" 2> /dev/null; }
version() { plutil -extract version raw -o - "$1/plugin.json" 2> /dev/null; }
gleich() { diff -rq -x .DS_Store -x __pycache__ "$(paket "$1")" "$orte/$1" > /dev/null 2>&1; }
an() { h plugins list --enabled --user --plain | awk -v p="$1" '$1 == "enabled" && $NF == p { ja = 1 } END { exit !ja }'; }
# Von hier stammen die heutigen Pakete und die der Version 1.0.1 (…/Activi-Plugins#plugins/NAME)
von_uns() { case "$(quelle "$1")" in file://*"#pakete/hermes/$1" | file://*/Activi-Plugins"#plugins/$1") ;; *) return 1 ;; esac }
# Der Scan muss „safe“ sein, und kein Skill darf wegen eines Fehlers übergangen werden (steht unter warnings)
sauber() {
    local bericht
    bericht="$(hermes -p default plugins validate "$(paket "$1")" --json < /dev/null 2> /dev/null)" || return 1
    [ "$(plutil -extract ok raw -o - - <<< "$bericht")" = true ] && [ "$(plutil -extract warnings raw -o - - <<< "$bericht")" = 0 ] &&
        grep -q '"detail": "safe"' <<< "$bericht"
}

installiere() {
    local p="$1" ausgabe=""
    if gleich "$p" && [ "$(quelle "$p")" = "$(soll "$p")" ] && an "$p"; then echo "  $p: schon aktuell"; return; fi
    if [ -e "$orte/$p" ] && ! von_uns "$p"; then
        echo "  $p: Es gibt schon ein anderes Plugin mit diesem Namen. Es bleibt unverändert."
        return 1
    fi
    if ! sauber "$p"; then echo "  $p: Die Sicherheitsprüfung von Hermes ist nicht bestanden. Nichts geändert."; return 1; fi
    if [ ! -e "$orte/$p" ]; then
        ausgabe="$(h plugins install "$(soll "$p")" --enable)"
    elif [ "$(quelle "$p")" = "$(soll "$p")" ]; then
        gleich "$p" || ausgabe="$(h plugins update "$p")"
    else
        # Hermes wechselt die Quelle eines vorhandenen Plugins nur mit --force. Der Scan oben war „safe“.
        ausgabe="$(h plugins install "$(soll "$p")" --force)"
    fi
    an "$p" || ausgabe="$ausgabe $(h plugins enable "$p")"
    if nachsehen "$p"; then return; fi
    echo "  Meldung von Hermes:"
    printf '%s\n' "$ausgabe" | tail -15 | sed 's/^/    /'
    return 1
}

nachsehen() {
    local p="$1"
    if [ ! -e "$orte/$p" ]; then echo "  $p: nicht eingerichtet"; return 1; fi
    if ! gleich "$p"; then echo "  $p: Version $(version "$orte/$p") ist nicht auf dem Stand von $(version "$(paket "$p")")"; return 1; fi
    if ! an "$p"; then echo "  $p: vorhanden, aber ausgeschaltet"; return 1; fi
    echo "  $p: Version $(version "$orte/$p") ist da und eingeschaltet"
}

entferne() {
    local p="$1"
    if [ ! -e "$orte/$p" ]; then echo "  $p: war nicht da"; return; fi
    if ! von_uns "$p"; then echo "  $p: stammt nicht von hier und bleibt"; return; fi
    h plugins remove "$p" > /dev/null
    if [ -e "$orte/$p" ]; then echo "  $p: ließ sich nicht entfernen"; return 1; fi
    # Datenordner, den Hermes für das Plugin angelegt hat. Nur wenn er leer ist
    rmdir "$HERMES_HOME/plugin-data/agent-plugin-$p"-* 2> /dev/null
    echo "  $p: entfernt"
}

ergebnis=0
for plugin in $plugins; do
    case "${1:-}" in
        installieren) installiere "$plugin" || ergebnis=1 ;;
        pruefen) nachsehen "$plugin" || ergebnis=1 ;;
        entfernen) entferne "$plugin" || ergebnis=1 ;;
        *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 1 ;;
    esac
done
if [ "$1" != entfernen ] && h config get mcp_servers.skripte.command > /dev/null; then
    echo "  Hinweis: Die Skript-Suche „skripte“ steht zusätzlich in den Einstellungen von Hermes. Das stört nicht, Hermes nimmt dann diesen Eintrag."
fi
exit "$ergebnis"

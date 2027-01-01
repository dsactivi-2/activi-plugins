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

# Breite Ausgabe, sonst bricht Hermes seine Meldungen mitten im Satz um
h() { COLUMNS=500 hermes -p default "$@" < /dev/null 2>&1; }
letzte_zeile() { grep '[[:alpha:]]' <<< "$1" | tail -1; }
paket() { echo "$STAND/pakete/hermes/$1"; }
soll() { echo "file://$STAND#pakete/hermes/$1"; }
merkmal() { plutil -extract "$1.$2" raw -o - "$orte/.install-metadata.json" 2> /dev/null; }
version() { plutil -extract version raw -o - "$1/plugin.json" 2> /dev/null; }
# Jede Datei des Pakets ist unverändert da. Zusätzliche stören nicht: Hermes behält manche beim Update
gleich() {
    local datei hier dort
    while IFS= read -r datei; do
        hier="$(paket "$1")/$datei" dort="$orte/$1/$datei"
        cmp -s "$hier" "$dort" && { [ ! -x "$hier" ] || [ -x "$dort" ]; } || return 1
    done < <(cd "$(paket "$1")" && find . -type f ! -name .DS_Store)
}
# an, aus (vom Nutzer ausgeschaltet), neu (noch nie eingeschaltet) oder fehlt. Fehlercode 1: Hermes antwortet nicht
zustand() {
    local liste
    liste="$(h plugins list --user --plain)" || return 1
    awk -v p="$1" '$NF == p { z = $1 == "enabled" ? "an" : $1 == "disabled" ? "aus" : "neu" } END { print z ? z : "fehlt" }' <<< "$liste"
}
# Von hier stammen die heutigen Pakete und die der Version 1.0.1 (…/Activi-Plugins#plugins/NAME)
von_uns() { case "$(merkmal "$1" source)" in file://*"#pakete/hermes/$1" | file://*/Activi-Plugins"#plugins/$1") ;; *) return 1 ;; esac }
# Der Scan muss „safe“ sein, und kein Skill darf wegen eines Fehlers übergangen werden (steht unter warnings). 2: keine Antwort
sauber() {
    local bericht
    bericht="$(hermes -p default plugins validate "$(paket "$1")" --json < /dev/null 2> /dev/null)"
    case "$(plutil -extract ok raw -o - - <<< "$bericht" 2> /dev/null)" in true) ;; false) return 1 ;; *) return 2 ;; esac
    [ "$(plutil -extract warnings raw -o - - <<< "$bericht")" = 0 ] && grep -q '"detail": "safe"' <<< "$bericht"
}
# Hermes wirft beim Erneuern eigene und geänderte Dateien weg. Was nicht dem damals eingerichteten Stand entspricht, wird vorher kopiert
sichern() {
    local p="$1" quelle vorlage datei ziel gesichert=""
    ziel="$HOME/.local/share/activi-plugins/gesichert/hermes-$p-$(date +%Y%m%d-%H%M%S)"
    quelle="$(merkmal "$p" source)"
    vorlage="$(mktemp -d)" || return 1
    # Ist der damalige Stand nicht mehr zu finden, bleibt die Vorlage leer und alles wird kopiert
    git -C "$STAND" archive "$(merkmal "$p" revision)" "${quelle#*#}" 2> /dev/null | tar -x -C "$vorlage" 2> /dev/null
    while IFS= read -r datei; do
        cmp -s "$vorlage/${quelle#*#}/$datei" "$orte/$p/$datei" && continue
        if ! mkdir -p "$ziel/$(dirname "$datei")" || ! cp -pP "$orte/$p/$datei" "$ziel/$datei"; then rm -rf "$vorlage"; return 1; fi
        gesichert=ja
    done < <(cd "$orte/$p" && find . ! -type d ! -name .DS_Store ! -path '*/__pycache__/*')
    rm -rf "$vorlage"
    [ -z "$gesichert" ] || echo "  $p: Eigene oder geänderte Dateien liegen als Kopie in $ziel"
}

installiere() {
    local p="$1" vorher ausgabe="" ergebnis=0
    vorher="$(zustand "$p")" || { echo "  $p: Hermes antwortet nicht. Nichts geändert."; return 1; }
    if [ -e "$orte/$p" ] && ! von_uns "$p"; then
        echo "  $p: Es gibt schon ein anderes Plugin mit diesem Namen. Es bleibt unverändert."
        return 1
    fi
    if ! gleich "$p" || [ "$(merkmal "$p" source)" != "$(soll "$p")" ]; then
        sauber "$p" || ergebnis=$?
        case "$ergebnis" in
            0) ;;
            1) echo "  $p: Die Sicherheitsprüfung von Hermes ist nicht bestanden. Nichts geändert."; return 1 ;;
            *) echo "  $p: Hermes antwortet nicht. Nichts geändert."; return 1 ;;
        esac
        if [ -e "$orte/$p" ] && ! sichern "$p"; then echo "  $p: Eigene Dateien ließen sich nicht sichern. Nichts geändert."; return 1; fi
        if [ ! -e "$orte/$p" ]; then
            ausgabe="$(h plugins install "$(soll "$p")")"
        elif [ "$(merkmal "$p" source)" = "$(soll "$p")" ]; then
            ausgabe="$(h plugins update "$p")"
        elif [ "$vorher" = an ]; then
            # Hermes wechselt die Quelle nur mit --force. Der Scan oben war „safe“. Erst mit --enable erfährt ein laufendes Gateway davon
            ausgabe="$(h plugins install "$(soll "$p")" --force --enable)"
        else
            ausgabe="$(h plugins install "$(soll "$p")" --force)"
        fi
    fi
    # Nur was noch nie an war, wird eingeschaltet
    [ "$(zustand "$p")" != neu ] || ausgabe="$ausgabe"$'\n'"$(h plugins enable "$p")"
    if nachsehen "$p"; then
        case "$ausgabe" in *"hermes gateway restart"*) [ "$vorher" = aus ] || neustart=ja ;; esac
        return
    fi
    [ -z "$ausgabe" ] || echo "  $p: Das hat nicht geklappt. Hermes meldet: $(letzte_zeile "$ausgabe")"
    return 1
}

nachsehen() {
    local p="$1" jetzt da
    if [ ! -e "$orte/$p" ]; then echo "  $p: nicht eingerichtet"; return 1; fi
    if ! gleich "$p"; then echo "  $p: Version $(version "$orte/$p") ist nicht auf dem Stand von $(version "$(paket "$p")")"; return 1; fi
    jetzt="$(zustand "$p")" || { echo "  $p: Hermes antwortet nicht. Ob das Plugin läuft, ist unklar."; return 1; }
    da="  $p: Version $(version "$orte/$p") ist da"
    case "$jetzt" in
        an) echo "$da und eingeschaltet" ;;
        aus) echo "$da, aber von dir ausgeschaltet. Das bleibt so." ;;
        *) echo "$da, aber noch nicht eingeschaltet"; return 1 ;;
    esac
}

entferne() {
    local p="$1" ausgabe
    if [ ! -e "$orte/$p" ]; then echo "  $p: war nicht da"; return; fi
    if ! von_uns "$p"; then echo "  $p: stammt nicht von hier und bleibt"; return; fi
    if ! sichern "$p"; then echo "  $p: Eigene Dateien ließen sich nicht sichern. Nichts geändert."; return 1; fi
    ausgabe="$(h plugins remove "$p")"
    if [ -e "$orte/$p" ]; then echo "  $p: ließ sich nicht entfernen. Hermes meldet: $(letzte_zeile "$ausgabe")"; return 1; fi
    case "$ausgabe" in *"hermes gateway restart"*) neustart=ja ;; esac
    # Datenordner, den Hermes für das Plugin angelegt hat. Nur wenn er leer ist
    rmdir "$HERMES_HOME/plugin-data/agent-plugin-$p"-* 2> /dev/null
    echo "  $p: entfernt"
}

if [ "${1:-}" != pruefen ]; then
    for ordner in "$HERMES_HOME" "$orte"; do
        if [ -e "$ordner" ] && [ ! -w "$ordner" ]; then echo "  In den Ordner $ordner darf ich nicht schreiben. Nichts geändert."; exit 1; fi
    done
fi
ergebnis=0 neustart=""
for plugin in $plugins; do
    case "${1:-}" in
        installieren) installiere "$plugin" || ergebnis=1 ;;
        pruefen) nachsehen "$plugin" || ergebnis=1 ;;
        entfernen) entferne "$plugin" || ergebnis=1 ;;
        *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 1 ;;
    esac
done
if [ "$1" != entfernen ] && h config get mcp_servers.skripte.command > /dev/null; then
    echo '  Hinweis: Die Skript-Suche „skripte“ steht zusätzlich in den Einstellungen von Hermes. Das stört nicht, Hermes nimmt dann diesen Eintrag.'
fi
if [ -n "$neustart" ]; then
    echo "  Hermes läuft im Hintergrund noch mit dem alten Stand. Laufende Aufgaben fertig werden lassen, dann in Hermes auf"
    echo '  Einstellungen, System, „Gateway neu starten“ klicken. Oder den Mac neu starten.'
fi
exit "$ergebnis"

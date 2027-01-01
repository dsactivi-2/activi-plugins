#!/bin/bash
# Richtet Activi Voice und Skript-Werkstatt in Codex ein. Gilt für das Terminal und die ChatGPT-App, beide lesen denselben Ordner ~/.codex.
# Aufruf durch einrichten.command: STAND=ORDNER einrichten.sh installieren|pruefen|entfernen
set -euo pipefail
was="${1:-}"
case "$was" in installieren | pruefen | entfernen) ;; *) sed -n '2,3p' "$0" | sed 's/^# //'; exit 2 ;; esac
stand="$(cd "${STAND:?STAND fehlt}" && pwd -P)"
markt=activi-plugins
plugins="activi-voice skript-werkstatt"
app=Contents/Resources/codex-cli/bin/codex
heim="${CODEX_HOME:-$HOME/.codex}"

# Nur Programme nehmen, die Plugins kennen. Eine alte Version im Terminal soll die ChatGPT-App nicht verdecken.
codex="" ungeeignet=""
for kandidat in "$(command -v codex || true)" "/Applications/ChatGPT.app/$app" "$HOME/Applications/ChatGPT.app/$app"; do
    if [ -z "$kandidat" ] || [ ! -x "$kandidat" ]; then continue; fi
    if "$kandidat" plugin list --help 2> /dev/null | grep -- --json > /dev/null; then codex="$kandidat"; break; fi
    ungeeignet=ja
done
if [ -z "$codex" ]; then
    [ -n "$ungeeignet" ] || exit 2
    echo "Fehler: Codex startet nicht oder ist zu alt für Plugins. Bitte Codex oder die ChatGPT-App aktualisieren." >&2
    exit 1
fi

leise() { # zeigt Meldungen von Codex nur, wenn etwas schiefgeht
    local meldung
    meldung="$("$codex" "$@" 2>&1)" && return
    printf '%s\n' "$meldung" | sed 's/^/  Codex: /' >&2
    return 1
}

# Eine Zeile je Plugin: Name|Version|an oder aus|installiert oder nicht|Quelle des Katalogs
lage() {
    "$codex" plugin list --marketplace "$markt" --available --json 2> /dev/null | /usr/bin/python3 -I -c '
import json, sys
daten = json.load(sys.stdin)
for p in daten["installed"] + daten["available"]:
    da, an = p.get("installed"), p.get("enabled")
    print(p["name"], p.get("version") or "", "an" if an else "aus", "da" if da else "fehlt", (p.get("marketplaceSource") or {}).get("source", ""), sep="|")'
}
feld() { printf '%s\n' "$1" | awk -F'|' -v name="$2" -v nr="$3" '$1 == name { print $nr; exit }'; }
soll() { plutil -extract version raw -o - "$stand/pakete/codex/$1/plugin.json" 2> /dev/null; }

pruefe() { # vergleicht, was Codex wirklich geladen hat, mit dem Paket
    local jetzt plugin version quelle fehler=0
    jetzt="$(lage)" || { echo "  Codex kann die Plugins nicht auflisten."; return 1; }
    for plugin in $plugins; do
        version="$(soll "$plugin")" || { echo "  Das Paket $plugin ist unvollständig."; return 1; }
        quelle="$(feld "$jetzt" "$plugin" 5)"
        if [ "$(feld "$jetzt" "$plugin" 4)" != da ]; then
            echo "  $plugin fehlt."; fehler=1
        elif [ "$(feld "$jetzt" "$plugin" 2)" != "$version" ]; then
            echo "  $plugin hat Version $(feld "$jetzt" "$plugin" 2), erwartet ist $version."; fehler=1
        elif [ ! -d "$quelle" ] || [ "$(cd "$quelle" && pwd -P)" != "$stand" ]; then
            echo "  $plugin kommt noch aus einem anderen Ordner: $quelle"; fehler=1
        elif ! diff -rq "$stand/pakete/codex/$plugin" "$heim/plugins/cache/$markt/$plugin/$version" > /dev/null 2>&1; then
            echo "  $plugin ist beschädigt oder verändert."; fehler=1
        elif [ "$(feld "$jetzt" "$plugin" 3)" != an ]; then
            echo "  $plugin $version ist da, aber von dir ausgeschaltet. Das bleibt so."
        else
            echo "  $plugin $version ist eingerichtet."
        fi
    done
    return "$fehler"
}

hole_plugins() {
    local plugin
    for plugin in $plugins; do leise plugin add "$plugin@$markt" || return 1; done
}

# Codex nimmt auch ein kaputtes Paket an und ersetzt damit das alte. Deshalb erst in einem leeren Wegwerf-Ordner installieren.
# shellcheck disable=SC2030,SC2031  # heim soll nur hier drin auf den Wegwerf-Ordner zeigen
probe() (
    wegwerf="$(mktemp -d)" || exit 1
    trap 'rm -rf "${wegwerf:?}"' EXIT
    heim="$wegwerf"
    export CODEX_HOME="$wegwerf"
    leise plugin marketplace add "$stand" && hole_plugins || exit 1
    ergebnis="$(pruefe)" && exit 0
    printf '%s\n' "$ergebnis" >&2
    exit 1
)

# „plugin add“ schaltet immer ein. Zum Ausschalten gibt es keinen Befehl, nur config/value/write im app-server.
schalte_aus() {
    /usr/bin/python3 -I - "$codex" "$@" << 'PY' > /dev/null 2>&1
import json, os, signal, subprocess, sys

codex, *namen = sys.argv[1:]
signal.signal(signal.SIGALRM, signal.default_int_handler)
signal.alarm(20)
# Eigene Gruppe: Manche Codex-Versionen starten über node und haben einen Unterprozess
server = subprocess.Popen([codex, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, start_new_session=True)


def frage(nummer, methode, angaben):
    server.stdin.write(json.dumps({"id": nummer, "method": methode, "params": angaben}).encode() + b"\n")
    server.stdin.flush()
    for zeile in server.stdout:
        antwort = json.loads(zeile)
        if antwort.get("id") == nummer and "method" not in antwort:
            return antwort["result"]
    raise SystemExit(1)


try:
    frage(0, "initialize", {"clientInfo": {"name": "activi-plugins", "version": "1"}})
    server.stdin.write(b'{"method": "initialized"}\n')
    for nummer, name in enumerate(namen, 1):
        frage(nummer, "config/value/write", {"keyPath": f'plugins."{name}".enabled', "value": False, "mergeStrategy": "replace"})
finally:
    signal.alarm(0)
    try:
        os.killpg(server.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    server.wait()
PY
}

nenne_lage() { # was nach einem Fehler wirklich da ist
    local jetzt plugin
    jetzt="$(lage)" || { echo "Codex kann seine Plugins gerade nicht auflisten." >&2; return; }
    echo "Jetzt in Codex:" >&2
    for plugin in $plugins; do
        case "$(feld "$jetzt" "$plugin" 4)$(feld "$jetzt" "$plugin" 3)" in
            daan) echo "  $plugin $(feld "$jetzt" "$plugin" 2)" ;;
            daaus) echo "  $plugin $(feld "$jetzt" "$plugin" 2), ausgeschaltet" ;;
            *) echo "  $plugin fehlt" ;;
        esac >&2
    done
}

installiere() {
    local alt quelle plugin ort aus="" namen="" fehler=0
    probe || { echo "Fehler: Der neue Stand lässt sich in Codex nicht einrichten. Nichts geändert." >&2; return 1; }
    for ort in "$heim" "$heim/config.toml" "$heim/plugins" "$heim/plugins/cache" "$heim/plugins/cache/$markt" \
        "$heim/plugins/cache/$markt/activi-voice" "$heim/plugins/cache/$markt/skript-werkstatt"; do
        if [ -e "$ort" ] && [ ! -w "$ort" ]; then echo "Fehler: Kein Schreibrecht für $ort. Nichts geändert." >&2; return 1; fi
    done

    trap '' INT TERM HUP # die folgenden Schritte gehören zusammen und dauern nur Sekunden
    alt="$(lage || true)"
    quelle="$(printf '%s\n' "$alt" | awk -F'|' '$5 != "" { print $5; exit }')"
    # Derselbe Name mit anderer Quelle geht in Codex nur über Entfernen. Installierte Plugins und ihre Einstellungen bleiben dabei stehen.
    if [ "$quelle" != "$stand" ]; then "$codex" plugin marketplace remove "$markt" > /dev/null 2>&1 || true; fi
    if ! leise plugin marketplace add "$stand"; then
        [ -z "$quelle" ] || "$codex" plugin marketplace add "$quelle" > /dev/null 2>&1 || true
        return 1
    fi
    # Erst jetzt nachsehen, was aus ist: Mit einem verschwundenen alten Ordner kann Codex vorher nichts auflisten.
    alt="$(lage)" || return 1
    for plugin in $plugins; do
        if [ "$(feld "$alt" "$plugin" 4)$(feld "$alt" "$plugin" 3)" = daaus ]; then aus="$aus $plugin" namen="$namen $plugin@$markt"; fi
    done
    hole_plugins || fehler=1
    if [ -n "$aus" ]; then
        # shellcheck disable=SC2086  # mehrere Namen
        schalte_aus $namen || true
        alt="$(lage || true)"
        for plugin in $aus; do
            [ "$(feld "$alt" "$plugin" 3)" != aus ] || continue
            echo "Fehler: $plugin war ausgeschaltet und ist jetzt an. Bitte in Codex unter Plugins wieder ausschalten." >&2
            fehler=1
        done
    fi
    [ "$fehler" = 0 ] && pruefe
}

case "$was" in
    pruefen)
        pruefe || { echo "Bitte einrichten.command noch einmal starten."; exit 1; }
        ;;
    installieren)
        [ -f "$stand/.agents/plugins/marketplace.json" ] || { echo "Fehler: Der Katalog für Codex fehlt. Nichts geändert." >&2; exit 1; }
        installiere || { echo "Fehler: Das Einrichten in Codex hat nicht ganz geklappt." >&2; nenne_lage; exit 1; }
        ;;
    entfernen)
        for plugin in $plugins; do leise plugin remove "$plugin@$markt" || exit 1; done
        "$codex" plugin marketplace remove "$markt" > /dev/null 2>&1 || true
        rest="$(lage)" || { echo "Fehler: Codex kann die Plugins nicht auflisten." >&2; exit 1; }
        [ -z "$rest" ] || { echo "Fehler: In Codex ist noch etwas übrig." >&2; exit 1; }
        # shellcheck disable=SC2031
        rmdir "$heim/plugins/cache/$markt" 2> /dev/null || true
        echo "  Aus Codex entfernt."
        ;;
esac

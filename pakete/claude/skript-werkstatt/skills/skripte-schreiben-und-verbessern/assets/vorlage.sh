#!/bin/bash
# Verschiebt PDF-Dateien aus einem Ordner in Unterordner nach Monat.   <- hier in ein bis zwei Sätzen: Was tut es?
# Aufruf: vorlage.sh ORDNER [--wirklich]     ohne --wirklich: nur Vorschau
set -euo pipefail

fehler() { echo "Fehler: $1" >&2; exit 1; }
hilfe() { sed -n '2,3p' "$0" | sed 's/^# //'; }

ordner="" wirklich=nein
for angabe in "$@"; do
    case "$angabe" in
        --wirklich) wirklich=ja ;;
        -h | --help) hilfe; exit 0 ;;
        -*) fehler "Unbekannte Angabe: $angabe" ;;
        *) ordner="$angabe" ;;
    esac
done

# Erst prüfen, ob alles da ist, dann anfangen
for programm in stat mv; do
    command -v "$programm" > /dev/null || fehler "Das Programm „${programm}“ fehlt."
done
[ -n "$ordner" ] || { hilfe; exit 2; }
[ -d "$ordner" ] || fehler "Den Ordner „${ordner}“ gibt es nicht."

anzahl=0 uebersprungen=0
for datei in "$ordner"/*.pdf; do
    [ -f "$datei" ] || continue
    ziel="$ordner/$(stat -f %Sm -t %Y-%m "$datei")/$(basename "$datei")"
    if [ -e "$ziel" ]; then
        echo "Übersprungen, gibt es schon: $ziel"
        uebersprungen=$((uebersprungen + 1))
        continue
    fi
    echo "$(basename "$datei") -> $ziel"
    if [ "$wirklich" = ja ]; then
        mkdir -p "$(dirname "$ziel")"
        mv -n "$datei" "$ziel"
    fi
    anzahl=$((anzahl + 1))
done

if [ "$wirklich" = ja ]; then
    echo "Fertig: $anzahl verschoben, $uebersprungen übersprungen."
else
    echo "Vorschau: $anzahl würden verschoben, $uebersprungen übersprungen. Zum Ausführen --wirklich anhängen."
fi

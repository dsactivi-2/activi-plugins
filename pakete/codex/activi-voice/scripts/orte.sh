# shellcheck shell=bash
# Gemeinsames für die Voice-Skripte, wird mit „source“ geladen: Wo liegen die Projekte, und läuft das hier abgeschottet?
basis="${ACTIVI_BASIS:-}"
if [ -z "$basis" ]; then
    basis="$HOME/Activi"
    # Nur nachsehen, ob es den Ordner gibt. In einer Sandbox fehlt oft das Schreibrecht, der Code ist trotzdem dort.
    if [ -d /Users/Agents ]; then basis=/Users/Agents; fi
fi
builder_ort="${BUILDER_QUELLE:-$basis/Agent-Builder}"
v3_ort="${V3_QUELLE:-$basis/Script Bibliothek}"
avi_ort="${AVI_QUELLE:-$HOME/Projects/Activi-Voice-Ing}"
export builder_ort v3_ort avi_ort

# In der Sandbox sind Internet, Schlüsselbund und Zwischenspeicher gesperrt. Dann sähe alles „fehlend“ aus, obwohl es da ist.
# CODEX_SANDBOX_NETWORK_DISABLED zählt nicht: Codex setzt es auch bei Befehlen, die mit Freigabe außerhalb der Sandbox laufen.
nicht_abgeschottet() {
    if [ -n "${CODEX_SANDBOX:-}${SANDBOX_RUNTIME:-}" ]; then
        echo "NICHT PRÜFBAR: Dieses Skript läuft gerade in einer Sandbox, ohne Internet und Anmeldungen. Das heißt nicht, dass etwas fehlt." >&2
        echo "Bitte mit Freigabe außerhalb der Sandbox starten." >&2
        exit 3
    fi
}

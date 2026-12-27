# Activi Voice V3 bauen und ändern

`ORT` ist der Ordner, den der Start-Check bei `v3` nennt. V3 liegt darin unter `skripte/Voice-Agenten/voice-demo`, die Regeln stehen
in `AGENTS.md` ganz oben in `ORT`.

## Aufbau

| Datei | Aufgabe |
|---|---|
| `src/web.py` | Seite und Formular, schreibt den Prompt, startet das Gespräch, Grenzen und Zugangscodes |
| `src/seite/` | Oberfläche; `direkt.js` spricht per WebRTC mit GPT Live |
| `src/agent.py` | Agent für den Weg über LiveKit |
| `app/main.swift`, `app/Anruf.swift` | Fenster und natives WebRTC gegen Echo |
| `app/demo.sh` | Startskript: Zugang wählen, Pakete laden, Server starten |
| `app/bauen.sh` | baut die App, lädt WebRTC mit Prüfsumme |
| `../voice-agent-bauen/` | Baukasten für den Prompt. V3 braucht ihn daneben |

| Weg | Modell | Bezahlt über |
|---|---|---|
| API-Key (empfohlen) | `gpt-live-1.2`, direkt zu OpenAI | OpenAI-Konto |
| LiveKit | `openai/gpt-live-1.1` | LiveKit-Projekt. Kopfhörer nötig |

## Befehle

```bash
cd "ORT/skripte/Voice-Agenten/voice-demo"
uv run pytest          # kostenlos
app/bauen.sh           # App nach app/dist/
```

**Testen neben der laufenden App.** Immer eigene Werte, sonst greift der Test in die Daten des Nutzers:

```bash
T="$(mktemp -d)"
open -n -g --env DEMO_PORT=8795 --env DEMO_ORT="$T/ort" --env DEMO_PROTOKOLL="$T/log" "app/dist/Activi Voice V3.app"
```

**Installieren** nur mit Erlaubnis und wenn die App geschlossen ist (`pgrep -fl MacOS/ActiviVoice`): alte Version in den Papierkorb, dann
`ditto` nach `~/Applications`.

## Protokolle

`~/Library/Logs/Activi Voice V3/`: `ablauf.log` (alles), `fehler.log` (nur Auffälliges), `technik.log` (Hintergrund).
Zuerst `fehler.log` lesen. Gesprächstexte und Schlüssel stehen nicht darin, und das soll so bleiben.

## Bekannte Schwächen, in dieser Reihenfolge angehen

1. **Weg über LiveKit hat Echo**, weil er in der Web-Ansicht läuft. Lösung: auch dort natives WebRTC (LiveKit Swift SDK).
2. **Zeitgrenze nur in der Seite** beim Weg mit API-Key. Vor einem Einsatz im Internet muss der Server das Gespräch beenden.
3. **Absturz des Fensters:** `demo.sh` achtet auf `DEMO_APP_PID` und endet dann. Mit einem harten Abbruch noch nicht nachgestellt.

## Auf einem neuen Mac von null

`start-check.sh`, `code-holen.sh v3`, Tests, `app/bauen.sh`. Beim ersten Start fragt die App nach OpenAI-Key oder LiveKit-Projekt.
Fehlt auch das Repo, in dieser Reihenfolge bauen: Prompt aus Formular, Gespräch im Browser, Protokoll, dann das Fenster mit nativem WebRTC.

# Entscheidungen: Activi Voice V3

Gilt, bis der Nutzer etwas anderes sagt. Widerspricht ihm eine Aufgabe, vorher fragen.

| Datum | Entschieden | Warum | Quelle |
|---|---|---|---|
| 27.12.2026 | Kennung `ai.activi.voice.v2demo`, Schlüsselbund-Dienst und Datenordner `Activi Voice V2 Demo` nie umbenennen | Sonst gehen Mikrofon-Erlaubnis, Key und Daten verloren | Bau von V3 |
| 27.12.2026 | Mit API-Key natives WebRTC statt Web-Ansicht | In der Web-Ansicht hörte sich der Agent selbst (−22 dB, nativ −84 dB) | Messung beim Bau |
| 27.12.2026 | Nichts aufzeichnen, Eingaben nicht speichern, keine echten Bestellungen oder Termine | Es ist eine Vorführung für Kunden | Bau von V3 |
| 27.12.2026 | Grenzen: 3 Minuten je Gespräch, 50 am Tag. Änderbar über `DEMO_SEKUNDEN`, `DEMO_AM_TAG`, `DEMO_GLEICHZEITIG` | nicht festgehalten | Bau von V3 |

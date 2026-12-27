# Agent für eine Firma bauen

## Angaben

`angaben-beispiel.json` kopieren und füllen:

| Pflicht | Werte |
|---|---|
| `firma`, `agent_name`, `angebot`, `ziel` | Text |
| `rolle` | `verkauf`, `termin`, `support`, `empfang`, `recruiting`, `umfrage`, `frei` |
| `richtung` | `inbound` (Kunden rufen an), `outbound` (Agent ruft an) |
| `sprache` | `de`, `en`, `bs`, `hr`, `sr`, `tr`, `pl`, `ru`, `uk`, `ro`, `ar`, `fr`, `es`, `it`, `pt`, `nl` |
| `anrede` | `sie`, `du` |
| `art` | `duplex` (GPT Live), `realtime` (GPT Realtime, Gemini), `baukasten` (Hören, Denken, Sprechen getrennt) |
| `modell` | bei `duplex` und `realtime`. Bei `baukasten` stattdessen `stt`, `llm`, `tts` |

Freiwillig: `stimme`, `zielgruppe`, `kontakt`, `begruessung`, `fakten`, `fragen`, `tabus`, `werkzeuge`.
Gültige Modelle und Stimmen stehen in `programm/katalog.json`, Vorschläge in `VORSCHLAG` in `programm/bauen.py`.

## Bauen

`ORT` ist der Ordner, den der Start-Check bei `builder` nennt. Fehlt er, mit `code-holen.sh builder` holen.

```bash
cd ORT/programm
uv run --no-project --python 3.13 python bauen.py /pfad/angaben.json
cd ~/Voice-Agenten/NAME && uv sync --locked && uv run pytest
```

Überschrieben wird nie etwas, ein gleicher Name bekommt eine Nummer. Danach in der App unter „Meine Agenten“: LiveKit-Projekt wählen
(prüft auch das Guthaben), dann „Sprechen“.

## Regeln

- Preise, Zeiten und Zusagen nie erfinden. Fehlen sie, sagt der Agent ehrlich, dass er es nicht weiß.
- Ohne Webhook speichert der Agent nichts. Das sagen, bevor der Nutzer Bestellungen oder Termine erwartet.
- Webhook, eigener OpenAI-Key und SIP-Zugang werden in der App eingegeben, nie in der JSON-Datei.
- Nur mit ausdrücklichem Ja: online stellen, Nummern kaufen, anrufen. Gespräche kosten Guthaben, vorher das Projekt nennen.
- Bei `outbound` darauf hinweisen: Werbeanrufe an Privatpersonen brauchen in Deutschland eine vorherige Einwilligung.
- Reicht der Builder nicht (Kalender, Kundendatenbank, mehrere Gesprächsphasen), das sagen und den Ausbau-Plan nehmen.

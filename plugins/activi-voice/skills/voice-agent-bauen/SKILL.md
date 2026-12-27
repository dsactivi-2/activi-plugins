---
name: voice-agent-bauen
description: Baut für eine Firma einen fertigen LiveKit-Voice-Agenten ohne eigenen Code – fragt Firma, Aufgabe, Richtung, Sprache, Angebot und Stimme ab und nutzt den Activi Agent Builder. Verwenden bei „bau mir einen Voice-Agenten“, „neuer Telefon-Agent für Firma X“ oder „Agent, der Äpfel verkauft“. Nicht für Arbeiten am Builder selbst (agent-builder).
---

# Voice-Agent bauen

Der Nutzer ist kein Entwickler. Du fragst, das Programm baut. Keinen eigenen Agenten-Code schreiben, solange der Builder reicht.

## Zwei Wege

1. **Der Nutzer will selbst klicken:** App „Activi Agent Builder“ auf dem Desktop. Du hilfst bei den Texten.
2. **Du baust:** Angaben als JSON, dann der Befehl unten. Der Agent erscheint danach in der App unter „Meine Agenten“.

Nur etwas vorführen? Dann reicht die App „Activi Voice V3“, ohne neues Projekt.

## Ablauf für Weg 2

1. Aus der Nachricht übernehmen, was schon dasteht. Nur Fehlendes fragen, wenige Fragen auf einmal.
2. `assets/angaben-beispiel.json` kopieren und füllen:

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
3. Dem Nutzer kurz zusammenfassen: wer, was, Ziel, was fehlt. Nach seinem Ja bauen:

   ```bash
   cd /Users/Agents/Agent-Builder/programm
   uv run --no-project --python 3.13 python bauen.py /pfad/angaben.json
   cd ~/Voice-Agenten/NAME && uv sync --locked && uv run pytest
   ```

   Überschrieben wird nie etwas, ein gleicher Name bekommt eine Nummer.
4. Weiter in der App, unter „Meine Agenten“: LiveKit-Projekt wählen (prüft auch das Guthaben), dann „Sprechen“.

Fehlt der Ordner, mit `code-holen.sh builder` aus dem Skill `activi-voice` holen.

## Regeln

- Preise, Zeiten und Zusagen nie erfinden. Fehlen sie, sagt der Agent ehrlich, dass er es nicht weiß.
- Ohne Webhook speichert der Agent nichts. Das sagen, bevor der Nutzer Bestellungen oder Termine erwartet.
- Webhook, eigener OpenAI-Key und SIP-Zugang werden in der App eingegeben, nie in der JSON-Datei.
- Nur mit ausdrücklichem Ja: online stellen, Nummern kaufen, anrufen. Gespräche kosten Guthaben, vorher das Projekt nennen.
- Bei `outbound` darauf hinweisen: Werbeanrufe an Privatpersonen brauchen in Deutschland eine vorherige Einwilligung.
- Reicht der Builder nicht (Kalender, Kundendatenbank, mehrere Gesprächsphasen), das sagen und `voice-ausbau` nehmen.

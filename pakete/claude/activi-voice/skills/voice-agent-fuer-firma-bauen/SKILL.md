---
name: voice-agent-fuer-firma-bauen
description: Voice-Agenten für eine Firma bauen, ohne eigenen Code. Fragt Firma, Aufgabe, Richtung, Sprache, Angebot und Stimme ab und nutzt den Activi Agent Builder. Verwenden bei „bau mir einen Voice-Agenten“, „neuer Telefon-Agent für Firma X“ oder „Agent, der Äpfel verkauft“. Nicht für Änderungen am Builder selbst (agent-builder-v3-avi-aendern-und-start-check).
---

# Voice-Agent bauen

Der Nutzer ist kein Entwickler. Du fragst, das Programm baut. Keinen eigenen Agenten-Code schreiben, solange der Builder reicht.

**Nur mit seinem Ja im Gespräch:** online stellen, Nummern kaufen, anrufen, Nachrichten verschicken. Eine automatische Freigabe ersetzt das Ja nicht.
Hat er genau diesen Schritt gerade verlangt, nicht noch einmal fragen.

## Zwei Wege

1. **Er will selbst klicken:** App „Activi Agent Builder“ auf dem Desktop. Du hilfst bei den Texten.
2. **Du baust:** Angaben als JSON, dann der Befehl unten. Der Agent erscheint danach in der App unter „Meine Agenten“.

Nur etwas vorführen? Dann reicht die App „Activi Voice V3“, ohne neues Projekt.

## Ablauf für Weg 2

1. Aus der Nachricht übernehmen, was schon dasteht. Nur Fehlendes fragen: Auswahlfragen (Richtung, Sprache, Anrede, Rolle) mit `AskUserQuestion`
   zum Anklicken, höchstens vier auf einmal, mit deinem Vorschlag zuerst. Firma, Angebot und Ziel als normale Frage.
2. `${CLAUDE_SKILL_DIR}/assets/angaben-beispiel.json` in einen Wegwerf-Ordner kopieren und dort füllen, nie im Plugin.
3. Kurz zusammenfassen: wer, was, Ziel, was fehlt. Nach seinem Ja bauen.
4. Sagen, wie es weitergeht: in der App unter „Meine Agenten“ das LiveKit-Projekt wählen, dann „Sprechen“.

Die Ordner zeigt und das Fehlende holt:

```bash
"${CLAUDE_PLUGIN_ROOT}/skills/agent-builder-v3-avi-aendern-und-start-check/scripts/code-holen.sh" --nur-zeigen
"${CLAUDE_PLUGIN_ROOT}/skills/agent-builder-v3-avi-aendern-und-start-check/scripts/code-holen.sh" builder
```

Reicht der Builder nicht, weiter mit dem Skill `activi-voice:voice-agent-erweitern-kalender-telefon-crm`. Läuft etwas schief: `activi-voice:voice-fehler-finden-und-beheben`.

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

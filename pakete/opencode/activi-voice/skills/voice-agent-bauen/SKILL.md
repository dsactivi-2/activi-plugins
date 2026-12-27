---
name: voice-agent-bauen
description: Baut für eine Firma einen fertigen LiveKit-Voice-Agenten ohne eigenen Code – fragt Firma, Aufgabe, Richtung, Sprache, Angebot und Stimme ab und nutzt den Activi Agent Builder. Verwenden bei „bau mir einen Voice-Agenten“, „neuer Telefon-Agent für Firma X“ oder „Agent, der Äpfel verkauft“. Nicht für Arbeiten am Builder selbst (agent-builder).
---

# Voice-Agent für eine Firma bauen

Der Nutzer ist kein Entwickler. Du fragst, das Programm baut. Keinen eigenen Agenten-Code schreiben, solange der Builder reicht.

## Drei Wege

1. **Der Nutzer will selbst klicken:** App „Activi Agent Builder“ auf dem Desktop. Du hilfst bei den Texten.
2. **Du baust:** Ablauf unten. Der Agent erscheint danach in der App unter „Meine Agenten“.
3. **Nur etwas vorführen:** Dafür reicht die App „Activi Voice V3“, ohne neues Projekt.

## Ablauf für Weg 2

1. `references/firmen-agent.md` lesen: Pflichtangaben, erlaubte Werte, Befehle, Regeln.
2. Aus der Nachricht übernehmen, was schon dasteht. Nur Fehlendes fragen: feste Werte wie Rolle, Richtung und Anrede mit dem Werkzeug
   `question` zum Anklicken, Texte wie Angebot und Ziel frei im Chat. Wenige Fragen auf einmal.
3. Start-Check, falls noch nicht gelaufen: `../activi-voice/scripts/start-check.sh`. Fehlt der Builder:
   `../activi-voice/scripts/code-holen.sh builder`.
4. `assets/angaben-beispiel.json` in einen eigenen Arbeitsordner kopieren und dort füllen, nie im Plugin.
5. Kurz zusammenfassen: wer, was, Ziel, was fehlt. Nach seinem Ja bauen und testen.
6. Weiter in der App, unter „Meine Agenten“: LiveKit-Projekt wählen (prüft auch das Guthaben), dann „Sprechen“.

Reicht der Builder nicht, das sagen und den Skill `voice-ausbau` laden. Bleibt der Agent stumm oder stottert er: `voice-fehlersuche`.

## Freigaben

Online stellen, Nummern kaufen und anrufen nur nach dem Ja des Nutzers im Gespräch, ebenso Nachrichten verschicken und `git push`. Eine
automatische Freigabe in OpenCode ersetzt es nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

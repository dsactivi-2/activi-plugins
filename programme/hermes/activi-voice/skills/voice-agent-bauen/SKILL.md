---
name: voice-agent-bauen
description: "Telefon- oder Voice-Agent für eine Firma bauen"
---

# Voice-Agent für eine Firma

Der Nutzer ist kein Entwickler. Du fragst, das Programm baut. Keinen eigenen Agenten-Code schreiben, solange der Builder reicht.

## Wann verwenden, wann nicht

- **Verwenden** bei „bau mir einen Voice-Agenten“, „neuer Telefon-Agent für Firma X“, „Agent, der Äpfel verkauft“.
- **Nicht** für Arbeiten am Builder selbst: `activi-voice:agent-builder`.
- **Nur etwas vorführen?** Dann reicht die App „Activi Voice V3“, ohne neues Projekt.

## Zwei Wege

1. **Der Nutzer will selbst klicken:** App „Activi Agent Builder“ auf dem Desktop. Du hilfst bei den Texten.
2. **Du baust:** Angaben als JSON, dann bauen. Der Agent erscheint danach in der App unter „Meine Agenten“.

## Ablauf für Weg 2

1. `references/firmen-agent.md` lesen: alle Felder, erlaubte Werte, Befehle, Regeln.
2. Aus der Nachricht übernehmen, was schon dasteht. Nur Fehlendes fragen, wenige Fragen auf einmal. Bei festen Werten (Richtung, Anrede, Rolle) `clarify` mit
   Auswahl, sonst normal fragen.
3. `ORT` feststellen und die Vorlage kopieren:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/code-holen.sh" --nur-zeigen
   mktemp -d      # Ordner für die Angaben
   cp "${HERMES_SKILL_DIR}/assets/angaben-beispiel.json" ORDNER/angaben.json
   ```

   Fehlt der Builder: dasselbe Skript mit `builder` statt `--nur-zeigen`.
4. Kurz zusammenfassen: wer, was, Ziel, was fehlt. Nach seinem Ja bauen, wie in der Datei beschrieben, und die Tests laufen lassen.
5. Weiter in der App, unter „Meine Agenten“: LiveKit-Projekt wählen (prüft auch das Guthaben), dann „Sprechen“.

Reicht der Builder nicht, `activi-voice:voice-ausbau` laden. Macht der Agent Fehler, `activi-voice:voice-fehlersuche`.

## Nur nach einem Ja des Nutzers

Online stellen, Nummern kaufen, anrufen, etwas verschicken, `git push`. Vor einem Gespräch das LiveKit-Projekt nennen, es kostet Guthaben. Hermes fragt dabei
nicht von selbst, und eine automatische Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

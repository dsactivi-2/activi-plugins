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

[[einfuegen:wissen/voice/alle/firmen-agent.md]]

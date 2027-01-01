---
name: voice-agent-fuer-firma-bauen
description: Für eine Firma einen fertigen Voice-Agenten bauen, ohne eigenen Code, mit dem Activi Agent Builder. Verwenden bei „bau mir einen Voice-Agenten“, „Telefon-Agent für Firma X“ oder „Agent, der Äpfel verkauft“.
---

# Voice-Agent für eine Firma bauen

Du fragst, das Programm baut. Keinen eigenen Agenten-Code schreiben, solange der Agent Builder reicht.

## Welcher Weg?

- **Der Nutzer will selbst klicken:** App „Activi Agent Builder“ auf dem Desktop. Du hilfst bei den Texten.
- **Nur etwas vorführen:** App „Activi Voice V3“, ohne neues Projekt.
- **Du baust:** Ablauf unten. Der Agent erscheint danach in der App unter „Meine Agenten“.

## Ablauf

1. `../../shared/grundlagen.md` und `references/firmen-agent.md` lesen (Angaben, erlaubte Werte, Befehle, Regeln).
2. Aus der Nachricht übernehmen, was schon dasteht. Nur Fehlendes fragen, wenige Fragen auf einmal.
3. `../../scripts/angaben-beispiel.json` in den Arbeitsordner oder nach `$TMPDIR` kopieren und füllen. Zugänge gehören nicht hinein.
4. Kurz zusammenfassen: wer, was, Ziel, was fehlt. Nach dem Ja des Nutzers mit Freigabe bauen und testen, wie in der Nachschlagedatei beschrieben.
   Fehlt der Builder: `bash ../../scripts/code-holen.sh builder` mit Freigabe.
5. Übergeben: Name und Ort, was getestet ist, was nicht, und die nächsten Klicks in der App.

Reicht der Builder nicht: `$activi-voice:voice-agent-erweitern-kalender-telefon-crm`. Soll der Builder selbst etwas Neues können:
`$activi-voice:activi-agent-builder-aendern`.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

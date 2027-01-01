---
name: agent-builder
description: Wie der Activi Agent Builder gebaut ist und wie man ihn ändert, erweitert, prüft und als Mac-App neu baut, mit allen Shell-Befehlen. Verwenden bei Arbeiten am Agent Builder selbst, zum Beispiel neue Funktion, neue Version oder Neubau auf einem anderen Mac. Tut er nicht, was er soll, zuerst voice-fehlersuche. Um nur einen Agenten für eine Firma zu bauen, voice-agent-bauen nehmen.
---

# Activi Agent Builder

Der Nutzer ist kein Entwickler. Deutsch, kurz, einfache Worte.

## Ablauf

1. Ist der Skill `activi-voice` noch nicht geladen, zuerst laden: Regeln, Start-Check, Prüfliste. Seine Skripte liegen neben diesem Skill
   unter `../activi-voice/scripts/`.
2. `references/agent-builder.md` lesen: Aufbau, Befehle, wo man was ändert, feste Entscheidungen, Neubau von null.
3. Wunsch in einem Satz bestätigen. Kleinste Änderung, dazu ein Test.
4. Oberfläche mit eigenen Ordnern und eigenem Port ansehen, wie dort beschrieben. Die laufende App des Nutzers bleibt unberührt.
5. `../activi-voice/scripts/pruefen.sh builder` im Hintergrund laufen lassen, dann die Prüfliste.

Kalender, Telefon oder CRM als neue Funktion: zusätzlich den Skill `voice-ausbau` laden.

## Freigaben

Die neue App-Version erst installieren, wenn der Nutzer zugestimmt hat und die App geschlossen ist. Online stellen, Nummern kaufen, anrufen,
Nachrichten verschicken und `git push` nur nach seinem Ja im Gespräch. Eine automatische Freigabe in OpenCode ersetzt es nicht. Hat er den
Schritt gerade selbst verlangt, nicht noch einmal fragen.

---
name: voice-v3
description: Wie Activi Voice V3 gebaut ist, die Mac-App zum Vorführen von Voice-Agenten mit GPT Live, und wie man sie startet, prüft, ändert und neu baut, mit allen Shell-Befehlen. Verwenden, wenn Activi Voice V3 beziehungsweise die Voice-Demo geändert, erweitert oder neu gebaut werden soll. Tut sie nicht, was sie soll, zuerst voice-fehlersuche.
---

# Activi Voice V3

Der Nutzer ist kein Entwickler. Deutsch, kurz, einfache Worte.

## Ablauf

1. Ist der Skill `activi-voice` noch nicht geladen, zuerst laden: Regeln, Start-Check, Prüfliste. Seine Skripte liegen neben diesem Skill
   unter `../activi-voice/scripts/`.
2. `references/voice-v3.md` lesen: Aufbau, Befehle, Protokolle, feste Entscheidungen, bekannte Schwächen, Neubau von null.
3. Bei einem Fehler zuerst `fehler.log` lesen, wie dort beschrieben. Bei Echo, Stottern oder Auflegen auch
   `../activi-voice/references/erfahrungen.md`.
4. Kleinste Änderung, dazu ein Test. Neben der laufenden App nur mit eigenem Port und eigenen Ordnern testen.
5. `../activi-voice/scripts/pruefen.sh v3`, dann die Prüfliste.

## Freigaben

Installieren nur mit Erlaubnis und bei geschlossener App. Testgespräche kosten Geld: vorher sagen, worüber sie laufen. Online stellen,
anrufen, Nachrichten verschicken und `git push` nur nach dem Ja des Nutzers im Gespräch. Eine automatische Freigabe in OpenCode ersetzt es
nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

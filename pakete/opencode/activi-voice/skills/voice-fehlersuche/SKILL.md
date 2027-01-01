---
name: voice-fehlersuche
description: Findet Fehler bei Voice-Agenten und in Activi Agent Builder und Activi Voice V3 – stumm, stottert, hört sich selbst, legt zu früh auf, Guthaben leer, Key abgelehnt, App startet nicht, Agent online antwortet nicht. Verwenden, wenn ein Agent oder eine dieser Apps nicht tut, was sie soll.
---

# Fehlersuche

Erst nachsehen, dann vermuten. Eine Ursache gilt erst als gefunden, wenn du sie nachgestellt oder im Protokoll gesehen hast.
Der Nutzer ist kein Entwickler: Deutsch, kurz, einfache Worte.

## Ablauf

1. `references/fehlerbilder.md` lesen: Protokolle, Tabelle mit Anzeichen und Ursachen, Nachstellen, Beheben.
2. Protokolle mit den Befehlen dort lesen. Laufende Apps nur ansehen, nie beenden.
3. Anzeichen zuordnen. Bei Echo, Auflegen, Guthaben oder Zugängen dazu `../activi-voice/references/erfahrungen.md`.
4. Fehlt etwas auf dem Mac, den Start-Check nehmen: `../activi-voice/scripts/start-check.sh`.
5. Kostenlos nachstellen, wie in der Datei beschrieben. Kostet ein Schritt Guthaben oder nimmt er ein Gespräch auf, vorher fragen.
6. Beheben: erst der Test, dann die kleinste Änderung. Für Änderungen am Programm den Skill `agent-builder` oder `voice-v3` laden.
7. Prüfen mit `../activi-voice/scripts/pruefen.sh builder` (oder `v3`, `avi`) und der Prüfliste in `../activi-voice/references/regeln.md`.

Weiß der Nutzer nicht, welches Programm betroffen ist, mit dem Werkzeug `question` fragen: Agent Builder, Voice V3 oder ein Agent, der
online ist.

## Freigaben

Neu online stellen, anrufen, Nachrichten verschicken und `git push` nur nach dem Ja des Nutzers im Gespräch, auch wenn es den Fehler beheben
würde. Eine automatische Freigabe in OpenCode ersetzt es nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

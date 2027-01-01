---
name: avi
description: Bauanleitung für A.V.I. (Activi Voice Ing), den geplanten Voice-Agent-Builder mit Web-Dashboard, der bisher nur aus Plänen besteht – Reihenfolge, Befehle, Korrekturen am Plan und Prüfungen. Verwenden, wenn an A.V.I., Activi Voice Ing oder dessen Dashboard gebaut oder geplant wird.
---

# A.V.I. (Activi Voice Ing)

Der Nutzer ist kein Entwickler. Deutsch, kurz, einfache Worte. A.V.I. bleibt vom Agent Builder getrennt, das hat er entschieden.

## Ablauf

1. Ist der Skill `activi-voice` noch nicht geladen, zuerst laden: Regeln, Start-Check, Prüfliste.
2. `references/avi.md` lesen: Stand, Korrekturen am Plan, Stufen, Fallen. Den Stand mit den Befehlen dort neu prüfen.
3. `../activi-voice/references/erfahrungen.md` lesen, damit A.V.I. dieselben Fehler nicht wiederholt.
4. Offene Entscheidungen (eigener Ordner für Agenten, nur für ihn oder für Kunden) mit dem Werkzeug `question` klären, aber erst, wenn die
   Stufe davon abhängt.
5. Eine Stufe bauen, mit Tests. Dann `../activi-voice/scripts/pruefen.sh avi` und die Prüfliste, erst danach die nächste Stufe.

## Freigaben

Online stellen, Nummern kaufen, anrufen, Nachrichten verschicken und `git push` nur nach dem Ja des Nutzers im Gespräch. Eine automatische
Freigabe in OpenCode ersetzt es nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

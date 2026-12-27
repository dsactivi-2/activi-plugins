---
name: voice-ausbau
description: Ausbau-Plan für LiveKit-Voice-Agenten – Google Kalender, Telefonnummer und SIP, Weiterleitung an Menschen, Anrufbeantworter, CRM, E-Mail, MCP, Wissen aus Dateien, Aufnahmen, Testanrufer, Kosten – mit Reihenfolge, Doku-Links und Fallen. Verwenden bei „was können wir noch einbauen“, „Agent soll Termine buchen“, „Agent soll telefonieren“ oder beim Bau der nächsten Stufe.
---

# Voice-Agenten ausbauen

Der Nutzer ist kein Entwickler. Deutsch, kurz, einfache Worte.

## Ablauf

1. `references/ausbau.md` lesen: Reihenfolge, Nutzen, Aufwand, Kosten, CRM und MCP, Qualität, Schritte beim Bauen.
2. Je nach Wunsch dazu: `references/kalender.md` für Termine, `references/telefon.md` für Nummern, SIP, Weiterleiten und Anrufe.
3. Will der Nutzer nur wissen, was möglich ist: die nächsten zwei oder drei Stufen in einer kleinen Tabelle nennen, mit Kosten und
   dem, was er selbst einrichten muss. Einen Vorschlag machen.
4. Vor dem Bauen den Skill des Projekts laden (`agent-builder`, `voice-v3` oder `avi`) und davor, falls noch nicht geschehen, `activi-voice`.
5. Die genannte LiveKit-Seite wirklich lesen: MCP-Server `livekit-docs` über das Werkzeug `execute`, sonst `webfetch`.
6. Eine Stufe bauen und prüfen, dann die nächste.

## Freigaben

Nummern kaufen, SIP bei einem Anbieter einrichten, anrufen, online stellen, Nachrichten oder Einladungen verschicken und `git push` nur nach
dem Ja des Nutzers im Gespräch. Eine automatische Freigabe in OpenCode ersetzt es nicht. Hat er den Schritt gerade selbst verlangt, nicht
noch einmal fragen. Kosten vorher nennen.

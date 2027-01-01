---
name: voice-agent-erweitern-kalender-telefon-crm
description: Einen vorhandenen LiveKit-Voice-Agenten erweitern – Google Kalender, Telefonnummer und SIP, Weiterleitung, Anrufbeantworter, CRM, E-Mail, MCP, Aufnahmen, Testanrufer. Verwenden bei „was können wir noch einbauen“, „Agent soll Termine buchen“ oder „Agent soll telefonieren“.
---

# Voice-Agenten erweitern

1. `../../shared/grundlagen.md` lesen, dann `references/ausbau.md` (Reihenfolge, Kosten, Bauen, CRM und Qualität).
2. Nur bei Bedarf: Termine und Kalender in `references/kalender.md`, Nummern, Anrufe und Weiterleiten in `references/telefon.md`.
3. Fragt der Nutzer nur, was möglich ist: höchstens drei Vorschläge mit Nutzen, Aufwand und laufenden Kosten, dazu deine Empfehlung.
4. Vor dem Bauen die genannte Seite der LiveKit-Doku lesen. Ist der MCP-Server `livekit-docs` eingerichtet, den nehmen, sonst die Seite mit `.md` laden.
5. Einen Ausbau fertig machen und prüfen, dann erst den nächsten. Wo der Code liegt, sagt `bash ../../scripts/start-check.sh`.

Vorher `../../shared/erfahrungen.md` lesen, wenn Stimme, Werkzeuge oder Auflegen betroffen sind. Änderungen am Builder selbst laufen nach
`$activi-voice:activi-agent-builder-aendern`.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

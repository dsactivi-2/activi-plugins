---
name: voice-ausbau
description: "Voice-Agent erweitern: Kalender, Telefon, CRM, Wissen"
---

# Voice-Agenten ausbauen

## Wann verwenden, wann nicht

- **Verwenden** bei „was können wir noch einbauen“, „der Agent soll Termine buchen“, „der Agent soll telefonieren“: Google Kalender, Telefonnummer und SIP,
  Weiterleiten an Menschen, Anrufbeantworter, CRM, E-Mail, n8n, MCP, Wissen aus Dateien, Aufnahmen, Testanrufer.
- **Nicht**, um einen neuen Agenten anzulegen: `activi-voice:voice-agent-bauen`. **Nicht** bei Störungen: `activi-voice:voice-fehlersuche`.

## Ablauf

1. `activi-voice:activi-voice` mit `skill_view` laden, falls noch nicht geschehen (Regeln, Prüfliste).
2. `references/ausbau.md` lesen: Reihenfolge, Aufwand, Kosten, Doku-Seiten, was sich selten lohnt.
3. Dazu nur, was gebraucht wird: `references/kalender.md` für Termine, `references/telefon.md` für Nummern, Anrufe und Weiterleiten.
4. Die genannte Doku-Seite jetzt lesen, nicht aus dem Gedächtnis arbeiten: MCP-Server `livekit-docs`, falls in diesem Profil vorhanden, sonst `web_extract` mit
   `https://docs.livekit.io/SEITE.md`.
5. Eine Stufe bauen und prüfen, dann erst die nächste. Wird dafür der Builder geändert, `activi-voice:agent-builder` dazunehmen.
6. Prüfliste aus `activi-voice:activi-voice` abarbeiten.

Was der Nutzer selbst einrichten muss (Google-Konto, Telefonanbieter), Schritt für Schritt mit der Maus erklären.

## Nur nach einem Ja des Nutzers

Nummern kaufen, SIP-Verbindungen anlegen, anrufen, online stellen, etwas verschicken, `git push`. Vorher sagen, was es kostet. Hermes fragt dabei nicht von
selbst, und eine automatische Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.
Werbeanrufe an Privatpersonen brauchen in Deutschland eine vorherige Einwilligung.

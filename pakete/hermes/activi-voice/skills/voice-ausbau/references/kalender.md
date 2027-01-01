# Google Kalender

**Entschieden am 27.12.2026: Google.** Zwei Wege:

- **Sofort, ohne Code:** im Agent Builder unter „Werkzeuge“ eine n8n-Adresse eintragen, n8n spricht mit Google. Zwei Werkzeuge anlegen:
  „Freie Termine“ (Feld: Zeitraum) und „Termin buchen“ (Felder: Datum, Uhrzeit, Name, Telefon).
- **Eingebaut (Stufe 2 im Builder):** Der Agent spricht selbst mit Google.

Für den eingebauten Weg:

1. In der Google Cloud die Calendar API einschalten und ein Dienstkonto anlegen. Den Kalender für dessen Adresse mit „Änderungen an Terminen
   vornehmen“ freigeben. Das macht der Nutzer, du führst ihn Schritt für Schritt. Erlaubt seine Organisation keine Dienstkonto-Schlüssel, OAuth nehmen.
2. Freie Zeiten: `freebusy.query`. Buchen: `events.insert`.
   Doku: `https://developers.google.com/workspace/calendar/api/v3/reference`
3. Kleinste passende Rechte nehmen: `calendar.freebusy` zum Nachsehen, `calendar.events` zum Buchen.
4. Werkzeuge im Agenten: `freie_termine(von, bis)`, `termin_buchen(beginn, name, telefon, anliegen)`, später `verschieben` und `absagen`.

Fallen:

- Zeitzone immer mitgeben (`Europe/Berlin`), das heutige Datum in den Prompt schreiben. Sonst bucht er „nächsten Dienstag“ falsch.
  Im Agent Builder fehlt das Datum noch (Stand 0.1.1). V3 hat dafür die Funktion `heute` in `src/web.py`. Das Datum bei jedem Gespräch neu
  bestimmen, nicht beim Bauen.
- Der Ablauf der Rolle „Terminvereinbarung“ in `bauen.py` sagt „Du siehst keinen Kalender“. Mit Kalender-Werkzeug muss der Satz weg.
- Direkt vor dem Buchen noch einmal auf frei prüfen. Zwei Anrufer können denselben Platz wollen.
- Eigene Termin-Kennung mitgeben, damit ein wiederholter Aufruf nicht doppelt bucht.
- Höchstens drei Vorschläge vorlesen. Datum und Uhrzeit wiederholen und bestätigen lassen, dann erst buchen.
- Einladungen per E-Mail an Kunden kann ein Dienstkonto nur mit zusätzlicher Freigabe der ganzen Google-Domain verschicken.
- Schlüssel des Dienstkontos nur in `.env.agent` oder als LiveKit-Secret.
- Testen mit einem eigenen Test-Kalender, nie im echten.

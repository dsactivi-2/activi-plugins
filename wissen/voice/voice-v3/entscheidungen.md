# Entscheidungen: Activi Voice V3

Gilt, bis der Nutzer etwas anderes sagt. Widerspricht ihm eine Aufgabe, vorher fragen.

| Datum | Entschieden | Warum | Quelle |
|---|---|---|---|
| 27.12.2026 | Kennung `ai.activi.voice.v2demo`, Schlüsselbund-Dienst und Datenordner `Activi Voice V2 Demo` nie umbenennen | Sonst gehen Mikrofon-Erlaubnis, Key und Daten verloren | Bau von V3 |
| 27.12.2026 | Mit API-Key natives WebRTC statt Web-Ansicht | In der Web-Ansicht hörte sich der Agent selbst (−22 dB, nativ −84 dB) | Messung beim Bau |
| 27.12.2026 | Nichts aufzeichnen, Eingaben nicht speichern, keine echten Bestellungen oder Termine | Es ist eine Vorführung für Kunden | Bau von V3 |
| 27.12.2026 | Grenzen: 3 Minuten je Gespräch, 50 am Tag. Änderbar über `DEMO_SEKUNDEN`, `DEMO_AM_TAG`, `DEMO_GLEICHZEITIG` | nicht festgehalten | Bau von V3 |

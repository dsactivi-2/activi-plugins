---
name: activi-voice-v3-aendern
description: Activi Voice V3 (Voice-Demo), die Mac-App zum Vorführen von Voice-Agenten mit GPT Live, starten, prüfen, ändern und neu bauen. Verwenden bei neuer Funktion, Fehler oder Neubau dieser App.
---

# Activi Voice V3 ändern

1. `../../shared/grundlagen.md` lesen (Regeln, Freigaben, Prüfliste), dann `references/voice-v3.md` (Aufbau, Befehle, Schwächen, feste Entscheidungen).
2. `bash ../../scripts/start-check.sh` mit Freigabe. Er nennt den Ordner `ORT`. Fehlt der Code: `bash ../../scripts/code-holen.sh v3`.
3. In `ORT` die Regeln lesen, `git fetch`, Stand vergleichen. Fremde offene Änderungen nicht anfassen.
4. Kleinste passende Änderung, dazu ein Test. Kennung, Schlüsselbund-Dienst und Datenordner nie umbenennen.
5. `bash ../../scripts/pruefen.sh v3` mit Freigabe.
6. App bauen und neben der laufenden App mit eigenen Werten testen, wie in der Nachschlagedatei beschrieben. Oberfläche wirklich ansehen. Geht das
   hier nicht, gilt sie als ungeprüft.
7. Installieren erst, wenn der Nutzer zugestimmt hat und seine App geschlossen ist. Sie nie selbst beenden.

Arbeiten an Echo, Stimme, Auflegen oder Fenster: zuerst `../../shared/erfahrungen.md`.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

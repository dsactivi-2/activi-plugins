---
name: activi-agent-builder-aendern
description: Den Activi Agent Builder selbst ändern, erweitern, prüfen und als Mac-App neu bauen. Verwenden bei neuer Funktion, Fehler, neuer Version oder Neubau des Builders. Nicht, um nur einen Agenten für eine Firma zu bauen.
---

# Activi Agent Builder ändern

1. `../../shared/grundlagen.md` lesen (Regeln, Freigaben, Prüfliste), dann `references/agent-builder.md` (Aufbau, Befehle, feste Entscheidungen).
2. `bash ../../scripts/start-check.sh` mit Freigabe. Er nennt den Ordner `ORT`. Fehlt der Code: `bash ../../scripts/code-holen.sh builder`.
3. In `ORT` die Regeln lesen, `git fetch`, Stand vergleichen. Fremde offene Änderungen nicht anfassen.
4. Kleinste passende Änderung, dazu ein Test.
5. `bash ../../scripts/pruefen.sh builder` mit Freigabe. `--schnell` lässt die drei Probe-Agenten weg und reicht nur zwischendurch.
6. Oberfläche mit eigenen Ordnern und eigenem Port starten, wie in der Nachschlagedatei beschrieben, und wirklich ansehen. Geht das hier nicht,
   gilt sie als ungeprüft.
7. App bauen (`app/bauen.sh`). Installieren erst, wenn der Nutzer zugestimmt hat und seine App geschlossen ist. Sie nie selbst beenden.

Arbeiten an Stimme, Auflegen, Guthaben oder Fenster: zuerst `../../shared/erfahrungen.md`. Kalender und Telefon einbauen:
`$activi-voice:voice-agent-erweitern-kalender-telefon-crm`.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

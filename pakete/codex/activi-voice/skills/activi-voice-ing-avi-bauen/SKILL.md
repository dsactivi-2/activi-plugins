---
name: activi-voice-ing-avi-bauen
description: A.V.I. (Activi Voice Ing) planen und bauen, den eigenen Voice-Agent-Builder mit Web-Dashboard. Verwenden bei Fragen und Arbeiten zu A.V.I., AVI oder dessen Dashboard. Bleibt getrennt vom Agent Builder.
---

# A.V.I. bauen

1. `../../shared/grundlagen.md` lesen (Regeln, Freigaben, Prüfliste), dann `references/avi.md` (Stand, Korrekturen am Plan, Stufen, Fallen).
2. `bash ../../scripts/start-check.sh` mit Freigabe. Er nennt den Ordner `ORT`. Fehlt der Code: `bash ../../scripts/code-holen.sh avi`.
3. Stand neu prüfen, bevor du etwas über A.V.I. sagst: Die Nachschlagedatei hat ein Datum, und andere Agenten arbeiten auch daran.
4. Die offenen Fragen aus der Nachschlagedatei stellen, sobald die Stufe davon abhängt.
5. Genau eine Stufe bauen, mit Tests. Dann `bash ../../scripts/pruefen.sh avi` mit Freigabe und berichten.

`../../shared/erfahrungen.md` vor der ersten Zeile Code lesen. Im Agent Builder und in V3 nur lesen, dort nichts ändern.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

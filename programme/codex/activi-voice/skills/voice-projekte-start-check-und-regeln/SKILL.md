---
name: voice-projekte-start-check-und-regeln
description: Einstieg in Activi Agent Builder, Activi Voice V3 und A.V.I. – Start-Check, Code holen, Regeln, Prüfliste vor „fertig“. Zuerst verwenden, wenn unklar ist, welches Voice-Projekt gemeint ist, oder wenn geprüft werden soll, ob der Mac bereit ist.
---

# Activi Voice: Einstieg

Lies `../../shared/grundlagen.md`: welches Projekt wofür da ist, Regeln, Freigaben, Prüfliste.

## Start-Check

Pfade gelten ab dem Ordner dieser Datei. Beide Skripte mit Freigabe außerhalb der Sandbox starten:

```bash
bash ../../scripts/start-check.sh            # fehlt etwas auf diesem Mac? Ändert nichts, kostet nichts
bash ../../scripts/code-holen.sh alle        # nur wenn Code fehlt und gebraucht wird. Überschreibt nichts
```

Statt `alle` geht `builder`, `v3` oder `avi`. Dem Nutzer danach in drei Sätzen sagen: was bereit ist, was fehlt, was er selbst anklicken oder
eingeben muss. „offen“ ist kein Hindernis. Nichts nachinstallieren, ohne es ihm zu sagen.

## Wie es weitergeht

| Wunsch | Skill |
|---|---|
| einen Agenten für eine Firma bauen | `$activi-voice:voice-agent-fuer-firma-bauen` |
| den Agent Builder selbst ändern oder neu bauen | `$activi-voice:activi-agent-builder-aendern` |
| Activi Voice V3 (Vorführ-App) ändern oder neu bauen | `$activi-voice:activi-voice-v3-aendern` |
| A.V.I. planen oder bauen | `$activi-voice:activi-voice-ing-avi-bauen` |
| etwas ist stumm, stottert, startet nicht | `$activi-voice:voice-fehler-finden-und-beheben` |
| Kalender, Telefon, Weiterleitung, CRM, Aufnahmen | `$activi-voice:voice-agent-erweitern-kalender-telefon-crm` |

Vor Arbeiten an Stimme, Echo, Auflegen, Guthaben oder den Mac-Fenstern `../../shared/erfahrungen.md` lesen.

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, verschicken, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe
zählt nicht als Ja. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

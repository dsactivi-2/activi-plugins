---
name: skripte-schreiben-und-verbessern
description: Kleine Skripte schreiben und verbessern, nach festen Regeln – Vorlagen für Shell und Python, Vorschau vor dem Löschen, verständliche Meldungen, Zugangsdaten im Schlüsselbund, Tests, Ablage in der Skript-Bibliothek. Verwenden bei „schreib mir ein Skript, das …“, „mach das Skript besser“ oder wenn viele kleine Skripte ordentlich werden sollen.
---

# Skripte bauen

Der Nutzer startet Skripte per Doppelklick oder mit einem kopierten Befehl. Er liest keinen Code. Deshalb muss ein Skript selbst
sagen, was es tut, was fehlt und ob es geklappt hat.

## Zuerst

1. Gibt es das schon? Mit dem Skill `skript-werkstatt:skripte-suchen-und-bibliothek-erklaeren` suchen. Vorhandenes verbessern ist besser als ein zweites.
2. Reicht ein Programm, das schon da ist (Finder, Kurzbefehle, `rsync`)? Dann kein Skript.
3. Ein Skript, eine Aufgabe. Zwei Aufgaben sind zwei Skripte.

## Ablauf

1. In einem Satz bestätigen, was das Skript tun soll, was es verändert und was hineingeht. Nur Fehlendes fragen.
2. Vorlage kopieren und füllen: `${CLAUDE_SKILL_DIR}/assets/vorlage.sh` oder `${CLAUDE_SKILL_DIR}/assets/vorlage.py`. Für Bibliotheken und
   Schnittstellen die aktuelle Doku lesen.
3. In einem Wegwerf-Ordner testen: normal, zweiter Start, leere Eingabe, Name mit Leerzeichen und Umlaut, ohne `--wirklich`.
4. Mit `skript-werkstatt:skripte-pruefen-audit-kit-check` prüfen, bis nichts mehr rot ist.
5. Ablegen, `chmod 755`, nichts überschreiben. Danach dem Nutzer sagen: in der Skript-Bibliothek auf **Neu einlesen** klicken.
6. Übergeben: Startbefehl oder Doppelklick, was passiert, was nicht passiert, was getestet wurde.

Das selbst gebaute Skript darfst du zum Testen starten, aber nur an Beispieldaten. An echten Daten startet es der Nutzer. Verschicken, online stellen,
bezahlen und `git push` nur nach seinem Ja im Gespräch, eine automatische Freigabe ersetzt es nicht.

[[einfuegen:wissen/skripte/alle/skript-regeln.md]]

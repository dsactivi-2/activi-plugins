---
name: skripte-schreiben-und-verbessern
description: Kleine Skripte für den Mac nach festen Regeln schreiben oder verbessern, mit Vorlagen, Vorschau vor dem Löschen und Tests. Verwenden bei „schreib mir ein Skript, das …“, „mach das Skript besser“ oder wenn viele kleine Skripte ordentlich werden sollen.
---

# Skripte schreiben und verbessern

Der Nutzer startet Skripte per Doppelklick oder mit einem kopierten Befehl. Deshalb muss ein Skript selbst sagen, was es tut, was fehlt und ob es
geklappt hat.

## Zuerst

1. Gibt es das schon? Mit dem MCP-Server `skripte` suchen (`suche_skripte`). Vorhandenes verbessern ist besser als ein zweites.
2. Reicht ein Programm, das schon da ist (Finder, Kurzbefehle, `rsync`)? Dann kein Skript.
3. Ein Skript, eine Aufgabe. Zwei Aufgaben sind zwei Skripte.

## Ablauf

1. `references/skript-regeln.md` lesen: Sprache wählen, zehn Regeln, Ablageort. Umgang mit Codex: `../../shared/in-codex.md`.
2. In einem Satz bestätigen, was das Skript tut, was es verändert und was hineingeht. Nur Fehlendes fragen.
3. `assets/vorlage.sh` oder `assets/vorlage.py` kopieren und füllen. Für Bibliotheken und Schnittstellen die aktuelle Doku lesen.
4. In einem Wegwerf-Ordner testen: normal, zweiter Start, leere Eingabe, Name mit Leerzeichen und Umlaut, ohne `--wirklich`.
5. Mit `$skript-werkstatt:skripte-pruefen-audit-kit-check` prüfen, bis nichts mehr rot ist.
6. Ablegen, `chmod 755`, nichts überschreiben. Der Ablageort liegt meist außerhalb des Arbeitsordners und braucht eine Freigabe. Danach dem Nutzer
   sagen: in der Skript-Bibliothek auf **Neu einlesen** klicken.
7. Übergeben: Startbefehl, was passiert, was nicht passiert, was getestet wurde.

Das selbst geschriebene Skript darfst du zum Testen starten, aber nur an Beispieldaten. An echten Daten startet es der Nutzer.

**Vorgabe des Nutzers:** Verschicken, veröffentlichen, `git push` nur nach seinem Ja hier im Chat. Eine automatische Freigabe zählt nicht als Ja. Hat er
den Schritt gerade selbst verlangt, nicht noch einmal fragen.

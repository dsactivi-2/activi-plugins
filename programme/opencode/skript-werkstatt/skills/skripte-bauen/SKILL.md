---
name: skripte-bauen
description: Baut und verbessert kleine Skripte nach festen Regeln – Vorlagen für Shell und Python, Vorschau vor dem Löschen, verständliche Meldungen, Zugangsdaten im Schlüsselbund, Tests, Ablage in der Skript-Bibliothek. Verwenden bei „schreib mir ein Skript, das …“, „mach das Skript besser“ oder wenn viele kleine Skripte ordentlich werden sollen.
---

# Skripte bauen

Der Nutzer startet Skripte per Doppelklick oder mit einem kopierten Befehl. Er liest keinen Code. Deshalb muss ein Skript selbst
sagen, was es tut, was fehlt und ob es geklappt hat.

## Zuerst

1. Gibt es das schon? Mit dem Skill `skript-bibliothek` suchen. Vorhandenes verbessern ist besser als ein zweites.
2. Reicht ein Programm, das schon da ist (Finder, Kurzbefehle, `rsync`)? Dann kein Skript.
3. Ein Skript, eine Aufgabe. Zwei Aufgaben sind zwei Skripte.

## Ablauf

1. In einem Satz bestätigen, was das Skript tun soll, was es verändert und was hineingeht. Nur Fehlendes fragen.
2. `references/skript-regeln.md` lesen: welche Sprache, die zehn Regeln, Ordnung und Ablageort.
3. `assets/vorlage.sh` oder `assets/vorlage.py` in einen Wegwerf-Ordner kopieren und dort füllen, nie im Plugin. Für Bibliotheken und
   Schnittstellen die aktuelle Doku lesen.
4. Dort testen: normal, zweiter Start, leere Eingabe, Name mit Leerzeichen und Umlaut, ohne `--wirklich`.
5. Mit dem Skill `audit-kit-check` prüfen, bis nichts mehr rot ist.
6. Ablegen, `chmod 755`, nichts überschreiben. Danach dem Nutzer sagen: in der Skript-Bibliothek auf **Neu einlesen** klicken.
7. Übergeben: Startbefehl, was passiert, was nicht passiert, was getestet wurde.

Das selbst gebaute Skript darfst du zum Testen starten, aber nur an Beispieldaten. An echten Daten startet es der Nutzer.

Nachrichten verschicken, etwas online stellen und `git push` nur nach dem Ja des Nutzers im Gespräch. Eine automatische Freigabe in OpenCode
ersetzt es nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

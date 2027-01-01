---
name: skripte-bauen
description: "Kleines Skript schreiben oder verbessern, mit Vorlagen"
---

# Skripte bauen

Der Nutzer startet Skripte per Doppelklick oder mit einem kopierten Befehl. Er liest keinen Code. Deshalb muss ein Skript selbst
sagen, was es tut, was fehlt und ob es geklappt hat.

## Wann verwenden, wann nicht

- **Verwenden** bei „schreib mir ein Skript, das …“, „mach das Skript besser“ oder wenn viele kleine Skripte ordentlich werden sollen.
- **Nicht**, um nur zu prüfen: `skript-werkstatt:audit-kit-check`. Ist noch offen, welches Skript sich lohnt: `skript-werkstatt:audit-kit-architekt`.

## Zuerst

1. Gibt es das schon? Mit `skript-werkstatt:skript-bibliothek` suchen. Vorhandenes verbessern ist besser als ein zweites.
2. Reicht ein Programm, das schon da ist (Finder, Kurzbefehle, `rsync`)? Dann kein Skript.
3. Ein Skript, eine Aufgabe. Zwei Aufgaben sind zwei Skripte.

## Ablauf

1. In einem Satz bestätigen, was das Skript tun soll, was es verändert und was hineingeht. Nur Fehlendes fragen.
2. `references/skript-regeln.md` lesen: welche Sprache, die zehn Regeln, Ablage.
3. Vorlage kopieren und füllen. Für Bibliotheken und Schnittstellen die aktuelle Doku lesen.

   ```bash
   cp "${HERMES_SKILL_DIR}/assets/vorlage.sh" ZIEL.sh      # oder .command für Doppelklick
   cp "${HERMES_SKILL_DIR}/assets/vorlage.py" ZIEL.py
   ```

4. In einem Wegwerf-Ordner testen: normal, zweiter Start, leere Eingabe, Name mit Leerzeichen und Umlaut, ohne `--wirklich`.
5. Mit `skript-werkstatt:audit-kit-check` prüfen, bis nichts mehr rot ist.
6. Ablegen, `chmod 755`, nichts überschreiben. Danach dem Nutzer sagen: in der Skript-Bibliothek auf **Neu einlesen** klicken.
7. Übergeben: Startbefehl, was passiert, was nicht passiert, was getestet wurde.

Das selbst gebaute Skript darfst du zum Testen starten, aber nur an Beispieldaten. An echten Daten startet es der Nutzer.

Was verschickt, bezahlt, veröffentlicht oder mit `git push` hochlädt, nur nach einem Ja des Nutzers. Hermes fragt dabei nicht von selbst, und eine automatische
Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

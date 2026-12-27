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

## Welche Sprache?

| Aufgabe | Nimm | Vorlage |
|---|---|---|
| Programme nacheinander starten, Dateien kopieren, unter etwa 80 Zeilen | Shell (`bash`) | `assets/vorlage.sh` |
| Listen, JSON, Rechnen, Internet-Schnittstellen, alles Größere | Python über `uv` | `assets/vorlage.py` |
| Doppelklick im Finder | Shell mit der Endung `.command` | `assets/vorlage.sh` |

macOS bringt nur bash 3.2 mit. Ohne neuere bash keine assoziativen Arrays, kein `mapfile`, kein `${name,,}`.

## Die zehn Regeln

1. **Oben steht, was es tut**, in ein bis zwei Sätzen, dazu der Aufruf. Danach findet es auch die Skript-Bibliothek.
2. **Stoppt bei Fehlern:** `set -euo pipefail`, in Python Fehler nicht verschlucken.
3. **Vorschau zuerst:** Löschen, Überschreiben, Verschicken, Bezahlen nur mit `--wirklich`. Ohne Zusatz zeigt es, was passieren würde.
4. **Zweimal starten schadet nicht.** Vorhandenes wird erkannt und nicht doppelt angelegt.
5. **Prüft vorher**, ob Programme, Ordner und Anmeldungen da sind, und sagt sonst, was zu tun ist.
6. **Keine Zugangsdaten im Skript.** Schlüsselbund (`security find-generic-password -s DIENST -w`) oder eine `.env`, die nicht in Git ist.
   Nie als Angabe hinter dem Befehl, dort sind sie für andere Programme sichtbar.
7. **Keine festen Ordner einer Person.** `$HOME` oder eine Angabe nehmen. Alles in Anführungszeichen: `"$datei"`.
8. **Löschen nur mit Netz:** Papierkorb (`/usr/bin/trash`, ab macOS 15) oder vorher sichern. Nie `rm -rf "$x"` ohne `${x:?}`.
9. **Internet nur mit Zeitgrenze:** `curl --fail --max-time 30`. Nie `curl … | bash`.
10. **Am Ende ein klarer Satz:** was erledigt ist, wie viele, wo das Ergebnis liegt. Fehler gehen nach stderr, mit Fehlercode.

## Viele kleine Skripte in Ordnung halten

- **Name sagt die Aufgabe:** `rechnungen-sortieren`, nicht `script2_neu`. Kleinbuchstaben, Bindestriche.
- **Ein Ort:** `/Users/Agents/Script Bibliothek/skripte/<Thema>/`. Auf anderen Macs steht der Ort unter `ablage` in
  `~/.local/share/skript-bibliothek/einstellungen.json`.
- **Gleiches nicht kopieren.** Brauchen drei Skripte dasselbe, wird daraus ein eigenes Skript, das die anderen aufrufen.
- **Versionen macht Git.** Keine Dateien mit `_v2` oder `_final`.
- **Einmal im Vierteljahr** `audit-kit-check` über den Ordner laufen lassen. Was niemand mehr braucht, in den Papierkorb legen lassen.

## Ablauf

1. In einem Satz bestätigen, was das Skript tun soll, was es verändert und was hineingeht. Nur Fehlendes fragen.
2. Vorlage kopieren und füllen. Für Bibliotheken und Schnittstellen die aktuelle Doku lesen.
3. In einem Wegwerf-Ordner testen: normal, zweiter Start, leere Eingabe, Name mit Leerzeichen und Umlaut, ohne `--wirklich`.
4. `audit-kit-check` laufen lassen, bis nichts mehr rot ist.
5. Ablegen, `chmod 755`, nichts überschreiben. Danach dem Nutzer sagen: in der Skript-Bibliothek auf **Neu einlesen** klicken.
6. Übergeben: Startbefehl, was passiert, was nicht passiert, was getestet wurde.

Das selbst gebaute Skript darfst du zum Testen starten, aber nur an Beispieldaten. An echten Daten startet es der Nutzer.

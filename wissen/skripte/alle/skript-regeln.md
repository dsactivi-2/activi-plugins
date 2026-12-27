# Gute Skripte

## Welche Sprache?

| Aufgabe | Nimm | Vorlage |
|---|---|---|
| Programme nacheinander starten, Dateien kopieren, unter etwa 80 Zeilen | Shell (`bash`) | `vorlage.sh` |
| Listen, JSON, Rechnen, Internet-Schnittstellen, alles Größere | Python über `uv` | `vorlage.py` |
| Doppelklick im Finder | Shell mit der Endung `.command` | `vorlage.sh` |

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
9. **Internet nur mit Zeitgrenze:** `curl --fail --max-time 30`. Geladenen Code nie direkt starten, erst speichern und ansehen.
10. **Am Ende ein klarer Satz:** was erledigt ist, wie viele, wo das Ergebnis liegt. Fehler gehen nach stderr, mit Fehlercode.

## Viele kleine Skripte in Ordnung halten

- **Name sagt die Aufgabe:** `rechnungen-sortieren`, nicht `script2_neu`. Kleinbuchstaben, Bindestriche.
- **Ein Ort:** `/Users/Agents/Script Bibliothek/skripte/<Thema>/`. Auf anderen Macs steht der Ort unter `ablage` in
  `~/.local/share/skript-bibliothek/einstellungen.json`.
- **Gleiches nicht kopieren.** Brauchen drei Skripte dasselbe, wird daraus ein eigenes Skript, das die anderen aufrufen.
- **Versionen macht Git.** Keine Dateien mit `_v2` oder `_final`.
- **Einmal im Vierteljahr** den Ordner mit dem Audit-Kit Check prüfen. Was niemand mehr braucht, in den Papierkorb legen lassen.

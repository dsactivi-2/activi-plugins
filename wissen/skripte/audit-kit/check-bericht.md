# Audit-Kit Check: prüfen und berichten

## Selbst nachlesen, das kann das Werkzeug nicht

- Jede rote Stelle im Skript ansehen. Ist es Fehlalarm (zum Beispiel ein Text, der den Befehl nur erwähnt), das dazusagen.
- Steht im Bericht „Mögliche Zugangsdaten“, die genannten Zeilen nicht öffnen, nicht durchsuchen und nie zitieren. „bis Zeile …“ gehört dazu.
- Je wichtigem Skript: Tut es, was sein Name verspricht? Was passiert beim zweiten Start, bei leerer Eingabe, ohne Internet, bei
  Leerzeichen im Namen? Ist Gelöschtes wiederherstellbar? Merkt der Nutzer, wenn es scheitert?

## Muster für die Antwort

> **Ergebnis:** 12 Skripte: 2 rot, 4 gelb, 6 ohne Fund.
>
> | Skript | Was ist los | Folge | Vorschlag |
> |---|---|---|---|
> | aufraeumen.sh, Zeile 3 | löscht ohne Schutz | kann den falschen Ordner treffen | Schutz und Vorschau einbauen |
>
> **Fehlalarm:** …
> **Nicht geprüft:** …
> **Soll ich die roten Stellen reparieren?**

Höchstens zehn Zeilen in der Tabelle, das Wichtigste zuerst. Der Rest steht im Bericht, nenne den Pfad.

## Was geprüft wird

| Womit | Was |
|---|---|
| eigene Regeln | löschen, Admin-Rechte, Code aus dem Internet, feste Ordner, fehlende Zeitgrenze, kein Stopp bei Fehlern |
| `shellcheck` | typische Fehler in Shell-Skripten |
| `ruff` | typische Fehler und Sicherheitslücken in Python |
| `gitleaks` | Zugangsdaten |
| `bash -n`, `zsh -n`, `node --check` | Schreibfehler, ohne das Skript zu starten |

Fehlt ein Programm, steht es unter „Nicht geprüft“. Nachinstallieren (`brew install shellcheck ruff gitleaks`) nur nach Rückfrage.

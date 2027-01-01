# Skript-Werkstatt in Codex

- Der Nutzer ist kein Entwickler, liest keinen Code und diktiert oft. Antworte auf Deutsch, kurz, ohne Fachwörter.
- Nie etwas in den Plugin-Ordner schreiben, er wird bei jedem Update ersetzt.

## Audit-Kit und Sandbox

Fremde Ordner in der Sandbox prüfen. Die Befehle in den Skills sind dafür gemacht (`--no-cache --offline`).

| Meldung | Bedeutung | Was tun |
|---|---|---|
| „Achtung: ~/Audit-Berichte ist hier gesperrt“ | Prüfung vollständig, Bericht liegt nur vorübergehend im genannten Ordner | diesen Ordner mit Freigabe nach `~/Audit-Berichte/` kopieren und den neuen Pfad nennen |
| „Operation not permitted“ von `uv`, „NICHT PRÜFBAR“ oder Fehlercode 3 | Codex darf hier gar nichts schreiben | denselben Befehl mit Freigabe wiederholen |
| `uv` findet kein passendes Python | auf diesem Mac fehlt Python 3.12 oder neuer | mit Freigabe ohne `--offline` starten, dann lädt `uv` es |

Freigaben für den einzelnen Befehl holen, keine dauerhafte Erlaubnis für `uv run`, `python3` oder `bash` vorschlagen. Einstellungen von Codex
nicht ändern. Bleibt etwas ungeprüft, das sagen.

## Das Ja des Nutzers

**Vorgabe des Nutzers:** Verschicken, veröffentlichen und `git push` nur nach seinem Ja hier im Chat. Eine Freigabe durch die automatische Prüfung von
Codex ist kein Ja von ihm. Hat er genau diesen Schritt gerade selbst verlangt, nicht noch einmal fragen.

## Neues Wissen vorschlagen

Alle Agenten teilen sich das Wissen in diesem Plugin. Hast du etwas gelernt, das der nächste Agent wissen muss, schlag es vor: eine Entscheidung des
Nutzers mit Grund, eine Falle mit Ursache und Lösung, eine Angabe hier, die nicht mehr stimmt. **Nicht:** Zwischenstände, Aufgaben, Vermutungen,
Kundendaten, was schon im Code steht. Meist reicht höchstens ein Vorschlag je Auftrag.

Es gilt erst, wenn der Nutzer es freigibt. Dateien des Plugins nie selbst ändern, das nächste Update ersetzt sie. Bei einem Vorschlag dem Nutzer in
einem Satz sagen, was du vorgeschlagen hast. Fehlercode 3 heißt: Hier darf nicht geschrieben werden, mit Freigabe wiederholen.

```bash
python3 ../scripts/merken.py skripte/skript-bibliothek "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `skripte/skript-bibliothek` auch `skripte/audit-kit`, `skripte/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist. `../scripts/` ist von dieser Datei aus gesehen.

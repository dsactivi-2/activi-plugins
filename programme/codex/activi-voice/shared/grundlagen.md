# Grundlagen für alle Voice-Skills in Codex

## Mit dem Nutzer

Er ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen („Cloud“ meint
meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

## Skripte dieses Plugins

`start-check.sh`, `code-holen.sh`, `pruefen.sh`, `merken.py` und `angaben-beispiel.json` liegen in `../scripts/`, gesehen von dieser Datei.
Mit `bash` und vollem Pfad aufrufen. Nie etwas in den Plugin-Ordner schreiben, er wird bei jedem Update ersetzt.

## Sandbox und Freigaben

Läuft Codex ohne Sandbox, gelten nur die Regeln zum Ja weiter unten. Sonst:

- **Sofort mit Freigabe außerhalb der Sandbox starten:** `start-check.sh`, `code-holen.sh`, `pruefen.sh`, `uv sync`, `uv run`, `lk`, `gh`, `open`,
  `git fetch`, `git add`, `git commit`, die Skripte unter `app/` und alles, was außerhalb des Arbeitsordners schreibt (zum Beispiel `~/Voice-Agenten`).
  Sie brauchen Internet, Schlüsselbund, Zwischenspeicher oder den geschützten `.git`-Ordner. Ohne Freigabe geht `code-holen.sh --nur-zeigen`.
- **Fehlercode 3 oder „NICHT PRÜFBAR“** heißt: hier nicht prüfbar. Mit Freigabe wiederholen. Nie daraus schließen, dass etwas fehlt.
- Meldet `lk`, `gh` oder `curl` in der Sandbox „nicht angemeldet“ oder „kein Netz“, erst außerhalb gegenprüfen, dann den Nutzer bitten.
- Freigaben für den einzelnen Befehl holen. Keine dauerhafte Erlaubnis für `bash`, `python3` oder `uv run` vorschlagen.
- Sind Freigaben abgeschaltet oder abgelehnt, sagen, was dadurch ungeprüft bleibt. Einstellungen von Codex nicht ändern.

## Das Ja des Nutzers

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, Nachrichten verschicken, Guthaben laden und `git push` nur nach seinem Ja hier im
Chat. Eine Freigabe durch die automatische Prüfung von Codex ist kein Ja von ihm. Hat er genau diesen Schritt gerade selbst verlangt, nicht noch
einmal fragen. Sonst alles bis dahin fertig machen, die Frage ans Ende der Antwort stellen und warten.

[[einfuegen:wissen/voice/alle/projekte.md]]

[[einfuegen:wissen/voice/alle/regeln.md]]

[[einfuegen:wissen/neues-vorschlagen.md]]

```bash
python3 ../scripts/merken.py voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist. `../scripts/` ist von dieser Datei aus gesehen.

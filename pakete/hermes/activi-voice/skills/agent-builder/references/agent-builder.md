# Activi Agent Builder bauen und ändern

`ORT` ist der Ordner, den der Start-Check bei `builder` nennt.

## Aufbau

| Datei | Aufgabe |
|---|---|
| `programm/katalog.py`, `katalog.json` | Modelle und Stimmen aus der Live-Doku; die JSON-Datei gilt ohne Internet |
| `programm/bauen.py` | prüft Angaben, schreibt Prompt und Einstellungen, legt den Agenten an. Überschreibt nie |
| `programm/server.py` | lokale Oberfläche auf `127.0.0.1`, startet `uv` und `lk`, schwärzt Protokolle |
| `programm/seite/` | Formular (HTML, CSS, JavaScript ohne Rahmenwerk) |
| `programm/vorlage/` | der Agent selbst: `src/agent.py`, `src/prompt.md`, `src/zugang.py`, Tests, Dockerfile |
| `app/` | Swift-Fenster, Startskript, Symbol, `bauen.sh` |
| `PLAN.md` | sechs Stufen und feste Entscheidungen |

Weg der Daten: Formular → `server.py` → `bauen.pruefe` → `bauen.baue` → `~/Voice-Agenten/<name>` → Tests → `zugang.py` → Gespräch.

## Befehle

```bash
cd ORT
uv run ruff format && uv run ruff check && uv run pytest     # kostenlos
python3 programm/katalog.py                                  # Modelle und Stimmen neu laden
app/bauen.sh                                                 # App nach app/dist/
```

**Oberfläche testen, ohne den Nutzer zu stören.** Eigene Ordner, eigener Port, dann die ausgegebene Adresse öffnen:

```bash
T="$(mktemp -d)"
BUILDER_ZIEL="$T/agenten" BUILDER_ABLAGE="$T/ablage" BUILDER_PROTOKOLL="$T/log" BUILDER_PORT=8791 app/start.sh
```

**App testen** mit denselben Werten: `open -n -g --env BUILDER_ZIEL=… --env BUILDER_ABLAGE=… --env BUILDER_PROTOKOLL=… "app/dist/Activi Agent Builder.app"`

**Neue Version installieren**, nur wenn der Nutzer zugestimmt hat und die App geschlossen ist:

```bash
pgrep -fl "MacOS/AgentBuilder" && echo "Läuft noch. Nicht ersetzen."
trash "$HOME/Applications/Activi Agent Builder.app"
ditto "app/dist/Activi Agent Builder.app" "$HOME/Applications/Activi Agent Builder.app"
```

Die Version steht in `pyproject.toml`.

## Etwas ändern

| Wunsch | Wo |
|---|---|
| neue Rolle, Sprache, Vorschlag für ein Modell | Tabellen oben in `bauen.py` (`ROLLEN`, `SPRACHEN`, `VORSCHLAG`) |
| neues Feld im Formular | `seite/` → `bauen.TEXTE` oder `LISTEN` → Platzhalter in `vorlage/src/prompt.md` → Test |
| neues eingebautes Werkzeug | Funktion in `vorlage/src/agent.py`, Zugang über `pruefe_geheim` nach `.env.agent`, Zeile in `tool_lines()`, Test |
| neuer Zugang | nur `.env.agent` oder Schlüsselbund, nie `angaben.json` |
| neues Paket im Agenten | `vorlage/pyproject.toml`, danach dort `uv lock` |

Nach Änderungen an `vorlage/` immer `pruefen.sh builder` laufen lassen: Es baut je Bauart einen Probe-Agenten.
Bestehende Agenten ändern sich dadurch nicht. Sie bekommen Neues erst mit „Als Vorlage laden“ und „Bauen“.

## Verbesserungen, die sich lohnen

1. Gespräch aufnehmen (`lk agent console --record`) und danach auswerten, mit Zustimmung im Formular.
2. Stimmen vorher anhören.
3. Guthaben aller LiveKit-Projekte auf einen Blick.
4. Fertigen Agenten aktualisieren, ohne ihn neu auszufüllen.
5. Testgespräche mit simulierten Anrufern vor dem Online-Stellen (`lk agent simulate`, kostet Guthaben).

## Auf einem neuen Mac von null

`start-check.sh`, `code-holen.sh builder`, Tests, `app/bauen.sh`, App nach `~/Applications`. Dann der Nutzer: `lk cloud auth`.
Fehlt auch das Repo, ist dieser Aufbau die Bauanleitung: zuerst `vorlage/` (ein Agent, der von Hand läuft), dann `bauen.py`, dann
`server.py` mit `seite/`, zuletzt das Fenster. Jede Schicht erst testen, dann die nächste.

# Entscheidungen: Activi Agent Builder

Gilt, bis der Nutzer etwas anderes sagt. Widerspricht ihm eine Aufgabe, vorher fragen.

| Datum | Entschieden | Warum | Quelle |
|---|---|---|---|
| 27.12.2026 | Bleibt getrennt von A.V.I., kein gemeinsamer Code | nicht festgehalten | Nutzer, `PLAN.md` |
| 27.12.2026 | Kalender ist Google | nicht festgehalten | Nutzer, `PLAN.md` |
| 27.12.2026 | Eine Stufe nach der anderen, als Nächstes der Kalender | Jede Stufe ist für sich benutzbar und wird erst getestet | `PLAN.md` |
| 27.12.2026 | Nur Standardbibliothek von Python, kein npm, kein React | Startet auch auf einem neuen Mac sofort | Bau von Stufe 1 |
| 27.12.2026 | LiveKit Inference als Standard, eigener OpenAI-Key auf Wunsch | Es sind keine Konten bei einzelnen Anbietern nötig | `PLAN.md` |
| 27.12.2026 | Modelle und Stimmen kommen bei jedem Start aus der LiveKit-Doku, ohne Internet aus `katalog.json` | Sie ändern sich oft | `PLAN.md` |
| 27.12.2026 | Online stellen nur nach Rückfrage und bestandenen Prüfungen | Wirkt nach außen und kostet Geld | `PLAN.md` |

---
name: agent-builder
description: Wie der Activi Agent Builder gebaut ist und wie man ihn ändert, erweitert, prüft und als Mac-App neu baut, mit allen Shell-Befehlen. Verwenden bei Arbeiten am Agent Builder selbst, zum Beispiel neue Funktion, Fehler, neue Version oder Neubau auf einem anderen Mac. Um nur einen Agenten für eine Firma zu bauen, voice-agent-bauen nehmen.
---

# Activi Agent Builder bauen und ändern

Zuerst den Skill `activi-voice` lesen (Regeln, Start-Check). Projekt: `/Users/Agents/Agent-Builder`.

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
cd /Users/Agents/Agent-Builder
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

Nach Änderungen an `vorlage/` immer `pruefen.sh builder` aus dem Skill `activi-voice`: Es baut je Bauart einen Probe-Agenten.
Bestehende Agenten ändern sich dadurch nicht. Sie bekommen Neues erst mit „Als Vorlage laden“ und „Bauen“.

## Feste Entscheidungen

- Im Builder nur die Standardbibliothek von Python, kein npm, kein React.
- LiveKit Inference als Standard, eigener OpenAI-Key auf Wunsch.
- Online gestellt wird nur nach Rückfrage und bestandenen Prüfungen.
- Eine Stufe nach der anderen. Nächste ist der **Google Kalender**, siehe `voice-ausbau`.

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

# Activi-Plugins

Sprache mit dem Nutzer: Deutsch, einfach, kurz. Er ist kein Entwickler und bedient alles per Maus. Repo privat halten.

## Aufbau

| Ort | Inhalt | Von Hand ändern? |
|---|---|---|
| `plugins.json` | Version, Namen, Beschreibungen, Startsätze | ja |
| `wissen/<bereich>/<projekt>/` | gemeinsames Wissen aller Agenten, nach Projekt getrennt: Aufbau, Entscheidungen, Fallen. Regeln: `wissen/README.md` | nur mit dem Ja des Nutzers, siehe `wissen/PFLEGE.md` |
| `gemeinsam/<plugin>/scripts/`, `assets/` | Prüfskripte und Vorlagen für alle | ja |
| `programme/<programm>/` | was nur dieses Programm betrifft: Skills, Befehle, Manifeste (`paket.py`), Auswahl (`kopien.json`), `einrichten.sh`, Tests | ja |
| `pakete/<programm>/<plugin>/` | fertige Plugins | **nie**, `bauen.py` erzeugt sie |
| `.claude-plugin/`, `.agents/` | Kataloge für Claude Code und Codex | **nie**, ebenso |

Programme: `claude`, `codex`, `hermes`, `opencode`. Das Format von `programme/` beschreibt der Kopf von `bauen.py`.

## Regeln

- **Fakten einmal, Bedienung je Programm.** Ein Fakt steht nur in `wissen/`, an genau einer Stelle. Werkzeugnamen, Pfadvariablen, Freigaben und Verweise auf
  andere Skills stehen nur in `programme/`.
- In Fakten steht nur, was geprüft ist, bei Modellen und Preisen mit Datum.
- Shell läuft mit bash 3.2, Python-Skripte nur mit Standardbibliothek. Skripte laufen aus jedem Ordner und schreiben nie ins Plugin.
- **Fehlercode 3** heißt „hier nicht prüfbar“ (Sandbox), nicht „fehlt“.
- Das Audit-Kit liest nur: nichts aus dem geprüften Ordner starten, keine Einstellungen von dort übernehmen, keine Zugangsdaten in Berichte.
- Der MCP-Server `skripte` bleibt nur lesend.
- Agent Builder und A.V.I. bleiben getrennte Projekte. Kalender ist Google. Beides hat der Nutzer entschieden.
- Online stellen, anrufen, Nummern kaufen, `git push`: nur mit seinem Ja. Das steht in jedem Skill, der dorthin führt.

Sagt der Nutzer „pfleg das gemeinsame Wissen“, nach `wissen/PFLEGE.md` vorgehen.

## Einrichter je Programm

`einrichten.command` holt den letzten gespeicherten Stand nach `~/.local/share/activi-plugins/stand` und ruft von dort je Programm
`programme/<programm>/einrichten.sh installieren|pruefen|entfernen` auf, mit `STAND` in der Umgebung.
Fehlercodes: 0 gut, 1 Fehler, 2 Programm nicht installiert. Der Einrichter ersetzt und löscht nur, was von hier stammt, prüft am Ende
nach, ob beide Plugins in der richtigen Version da sind, und startet oder beendet keine Programme. Was der Nutzer ausgeschaltet hat, bleibt aus.
Claude Code liest direkt aus `stand`. Deshalb wird ein neuer Stand zuerst nebenan geholt und mit `programme/claude/einrichten.sh vorpruefen` geprüft.

## Ändern und veröffentlichen

1. In einem eigenen Zweig arbeiten. Version in `plugins.json` erhöhen, sonst holen sich die Programme den neuen Stand nicht.
2. Bauen und prüfen:

   ```bash
   uv run bauen.py
   uv run pytest && uv run ruff check && uv run ruff format --check
   gitleaks git --staged --redact
   ```

   Der Typcheck für OpenCode läuft nur, wenn `OPENCODE_TYPEN` auf einen Ordner mit `typescript` und `@opencode/plugin` zeigt, sonst wird er
   übersprungen (siehe `programme/opencode/test_opencode.py`).

3. Commit, `./einrichten.command`, Programme neu starten. Den Stick frischt `app/stick.sh` in der Skript-Bibliothek auf.

Neues Wissen schlagen Agenten mit `merken.py` vor. Es wartet in `~/.local/share/activi-plugins/eingang/`, bis der Nutzer es nach `wissen/PFLEGE.md` freigibt.

Vor Änderungen am Code zeigt der MCP-Server `graphify` (`dsactivi-2/activi-plugins`), was daran hängt. Er kennt nur den Stand auf GitHub (`commitSha`).

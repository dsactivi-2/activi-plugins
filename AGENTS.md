# Activi-Plugins

Sprache mit dem Nutzer: Deutsch, einfach, kurz. Er ist kein Entwickler. Repo privat halten.

- **Eine Quelle:** Name, Version und Beschreibung stehen in `plugins.json`, der OpenCode-Teil in `opencode-vorlage.js`. `python3 manifest.py`
  schreibt daraus die Dateien für Claude, Codex, Hermes und OpenCode. Diese nie von Hand ändern.
- Inhalt: `plugins/<plugin>/skills/<skill>/SKILL.md`. `name` ist gleich dem Ordnernamen, `description` steht in einer Zeile, höchstens 1024 Zeichen.
- Skripte liegen im Skill, der sie braucht, und funktionieren aus jedem Ordner. Shell läuft mit bash 3.2, Python nur mit Standardbibliothek.
- Das Audit-Kit liest nur: nichts aus dem geprüften Ordner starten, keine Einstellungen von dort übernehmen, keine Zugangsdaten in Berichte.
- In Skills steht nur, was geprüft ist, bei Modellen und Preisen mit Datum. Der MCP-Server `skripte` bleibt nur lesend.
- Agent Builder und A.V.I. bleiben getrennte Projekte. Kalender ist Google. Beides hat der Nutzer entschieden.

Nach jeder Änderung Version in `plugins.json` erhöhen, sonst holen sich die Programme den neuen Stand nicht. Dann:

```bash
python3 manifest.py
uv run pytest && uv run ruff check && uv run ruff format --check
claude plugin validate . && hermes plugins validate plugins/activi-voice && hermes plugins validate plugins/skript-werkstatt
gitleaks git --staged --redact
```

Nach dem Commit `./einrichten.command`: Hermes installiert den letzten Commit, nicht die offenen Änderungen. Den Stick frischt
`app/stick.sh` in der Skript-Bibliothek auf.

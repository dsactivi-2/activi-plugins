---
name: activi-voice
description: "Start für Agent Builder, Voice V3, A.V.I.: Check, Regeln"
---

# Activi Voice: Einstieg

Der Nutzer ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen
(„Cloud“ meint meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

## Wann verwenden, wann nicht

- **Verwenden**, wenn an einem der drei Projekte gebaut, repariert oder erklärt wird, wenn unklar ist, welches gemeint ist, und für den
  Start-Check. Die anderen Voice-Skills bauen auf den Regeln hier auf.
- **Direkt weiter**, wenn der Wunsch klar ist, mit `skill_view` und dem vollen Namen:

| Wunsch | Skill |
|---|---|
| einen Agenten für eine Firma bauen | `activi-voice:voice-agent-bauen` |
| den Agent Builder selbst ändern | `activi-voice:agent-builder` |
| die Vorführ-App Voice V3 ändern | `activi-voice:voice-v3` |
| A.V.I. planen oder bauen | `activi-voice:avi` |
| etwas ist stumm, stottert, startet nicht | `activi-voice:voice-fehlersuche` |
| Kalender, Telefon, CRM, Aufnahmen | `activi-voice:voice-ausbau` |

## So fängst du an

Mit `terminal`, die Pfade sind schon vollständig:

```bash
"${HERMES_SKILL_DIR}/scripts/start-check.sh"            # fehlt etwas auf diesem Mac? Ändert nichts
"${HERMES_SKILL_DIR}/scripts/code-holen.sh" alle        # holt fehlende Projekte von GitHub oder vom Stick, überschreibt nichts
"${HERMES_SKILL_DIR}/scripts/pruefen.sh" builder        # kostenlose Prüfung vor „fertig“, auch v3 oder avi
```

- Der Start-Check nennt unter „Code“ die Ordner der Projekte. Das ist `ORT` in den Nachschlagedateien.
- `pruefen.sh builder` baut drei Probe-Agenten und dauert. Mit `background=true` und `notify=true` starten.
- Fehlercode 3 heißt „hier nicht prüfbar“, nicht „fehlt“. Läuft `terminal` in Docker oder auf einem anderen Rechner, gilt das Ergebnis
  nicht für diesen Mac.

`references/erfahrungen.md` lesen, bevor du an Stimme, Echo, Auflegen, Guthaben oder den Mac-Fenstern arbeitest:
`skill_view(name="activi-voice:activi-voice", file_path="references/erfahrungen.md")`.

## Freigaben in Hermes

Hermes fragt vor `lk agent deploy`, `git push`, Nummernkauf und Anrufen **nicht** von selbst. Du brauchst dafür ein Ja des Nutzers im Gespräch,
mit `clarify` oder als normale Frage. Eine automatische Freigabe (`approvals.mode`, `/yolo`) ersetzt es nicht. Hat er genau diesen Schritt gerade
selbst verlangt, nicht noch einmal fragen. Ist niemand da, der antworten kann (Zeitplan, Hintergrundlauf), den Schritt lassen und melden.

LiveKit-Doku: Ist der MCP-Server `livekit-docs` in diesem Profil eingerichtet, ihn nehmen, sonst `web_extract` mit `https://docs.livekit.io/llms.txt`.

Werkzeuge von MCP-Servern heißen in Hermes `mcp__SERVER__WERKZEUG`, zum Beispiel `mcp__graphify__graphify_callers`. Siehst du sie nicht direkt, mit
`tool_search` suchen.

[[einfuegen:wissen/voice/alle/projekte.md]]

[[einfuegen:wissen/voice/alle/regeln.md]]

[[einfuegen:wissen/neues-vorschlagen.md]]

```bash
python3 "${HERMES_SKILL_DIR}/scripts/merken.py" voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist.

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

# Die drei Projekte

| Projekt | Wofür | GitHub (alle privat) | Kennung |
|---|---|---|---|
| **Activi Agent Builder** | per Formular eigene Agenten bauen, testen, online stellen. Nur für den Nutzer selbst | `dsactivi-2/activi-agent-builder` | `builder` |
| **Activi Voice V3** | Kunden etwas vorführen: Formular ausfüllen, sofort sprechen | `dsactivi-2/skript-bibliothek`, Unterordner `skripte/Voice-Agenten/voice-demo` | `v3` |
| **A.V.I.** (Activi Voice Ing) | geplanter Builder mit Web-Dashboard. Bisher nur Pläne, kein Code (geprüft 27.12.2026) | `dsactivi-2/Activi-Voice-Ing` | `avi` |

Wo die Ordner auf diesem Mac liegen, zeigt der Start-Check unter „Code“. Ordner nie raten.

**Agent Builder und A.V.I. bleiben getrennt** (Entscheidung des Nutzers, 27.12.2026). Nichts zusammenlegen, keinen Code gemeinsam
nutzen, höchstens Ideen übernehmen.

Vor der Arbeit im Projekt lesen: `AGENTS.md`, `LIESMICH.md` (bei A.V.I. `docs/ÜBERGABE.md`), `git log -5`, dann `git fetch` und den Stand
mit `origin/main` vergleichen. An den Projekten arbeiten manchmal mehrere Agenten. Fremde offene Änderungen nicht anfassen, sondern melden.

**Vor Änderungen am Code** nachsehen, was daran hängt. Gibt es den MCP-Server `graphify`, zuerst dort: `graphify_callers` (wer ruft es auf),
`graphify_impact` (was ist betroffen), `query_graph` (wo steht was). `repository_id` ist der Name aus der Spalte GitHub. Die Antwort gilt nur für den Stand
in `commitSha`: mit `git rev-parse HEAD` vergleichen, Abweichendes im Code nachlesen. Kennt Graphify das Repo nicht oder fehlt der Server, mit `rg`
suchen. Repos dort nicht selbst anmelden, das entscheidet der Nutzer.

Ist etwas nicht angemeldet, macht das der Nutzer selbst: `lk cloud auth`, `gh auth login`, OpenAI-Key in Activi Voice V3.

# Regeln und Prüfliste

## Regeln

1. **Nur mit ausdrücklichem Ja:** online stellen, Nummern kaufen, jemanden anrufen, Nachrichten verschicken, Guthaben laden, `git push`.
2. **Laufende Fenster des Nutzers nie schließen oder ersetzen.** Vor dem Installieren fragen. Eigene Tests laufen mit eigenen
   Ordnern und Ports, siehe die Datei zum jeweiligen Projekt.
3. **Gespräche kosten Geld.** Vorher sagen, über welches LiveKit-Projekt oder welchen Key sie laufen.
4. **Zugänge nie ausgeben**, nicht in Git, nicht in Protokolle, nicht als Angabe hinter einem Befehl.
5. Nicht ändern: MacASS, MacActivi, `~/livekit-gpt-live-agent/agent_gpt_live.py`.
6. Commits mit der GitHub-Noreply-Adresse, sonst lehnt GitHub ab. Vorhandene Einstellung im Repo nutzen.
7. Der Vorschlag von Renovate „update python to >=3.15“ bleibt offen, bis die LiveKit-Pakete damit geprüft sind.
8. Werbeanrufe an Privatpersonen brauchen in Deutschland eine vorherige Einwilligung. Vor dem ersten Anruf ansprechen.

## Was du nie verwechseln darfst

- **GPT Live** und **GPT Realtime** sind zwei verschiedene Modellfamilien. GPT Live hört und spricht gleichzeitig, GPT Realtime
  abwechselnd.
- `gpt-live-1.2` lief direkt bei OpenAI (so nutzt es V3 mit eigenem Key). Über LiveKit Inference standen am 27.12.2026 nur
  `openai/gpt-live-1` und `openai/gpt-live-1.1` in der Doku.
- Modelle, Stimmen und Preise ändern sich. Vor jeder Aussage und jedem Code nachlesen: MCP `livekit-docs` oder
  `https://docs.livekit.io/llms.txt`.

## Prüfliste vor „fertig“

- [ ] `pruefen.sh` für das Projekt bestanden (`builder`, `v3` oder `avi`)
- [ ] Oberfläche wirklich angesehen, nicht nur Tests
- [ ] Bei Änderungen an Stimme, Ablauf oder Werkzeugen: ein echtes Gespräch, mit Erlaubnis
- [ ] Anleitung und Stand (`LIESMICH.md`, `PLAN.md`) passen noch
- [ ] App neu gebaut, falls sich etwas an ihr geändert hat
- [ ] Gesagt, was **nicht** geprüft ist

Fehlt ein Punkt, heißt es nicht „fertig“, sondern „gebaut, noch nicht geprüft: …“.

## Neues Wissen vorschlagen

Alle Agenten teilen sich das Wissen in diesem Plugin. Hast du etwas gelernt, das der nächste Agent wissen muss, schlag es vor: eine Entscheidung des
Nutzers mit Grund, eine Falle mit Ursache und Lösung, eine Angabe hier, die nicht mehr stimmt. **Nicht:** Zwischenstände, Aufgaben, Vermutungen,
Kundendaten, was schon im Code steht. Meist reicht höchstens ein Vorschlag je Auftrag.

Es gilt erst, wenn der Nutzer es freigibt. Dateien des Plugins nie selbst ändern, das nächste Update ersetzt sie. Bei einem Vorschlag dem Nutzer in
einem Satz sagen, was du vorgeschlagen hast. Fehlercode 3 heißt: Hier darf nicht geschrieben werden, mit Freigabe wiederholen.

```bash
python3 "${HERMES_SKILL_DIR}/scripts/merken.py" voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist.

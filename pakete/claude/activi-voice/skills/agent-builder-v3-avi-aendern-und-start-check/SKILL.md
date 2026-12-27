---
name: agent-builder-v3-avi-aendern-und-start-check
description: Activi Agent Builder, Activi Voice V3 und A.V.I. (Activi Voice Ing) bauen, ändern, neu bauen oder erklären, dazu Start-Check und Code holen. Verwenden, wenn an einem dieser drei Projekte gearbeitet wird, bei „mach den Start-Check“, „bau das in den Agent Builder ein“, „wie weit ist A.V.I.“ oder wenn unklar ist, welches Voice-Projekt gemeint ist. Für einen Agenten einer Firma voice-agent-fuer-firma-bauen nehmen.
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/start-check.sh")
---

# Activi Voice: Einstieg

Der Nutzer ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen
(„Cloud“ meint meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

**Nur mit seinem Ja im Gespräch:** online stellen, Nummern kaufen, anrufen, Nachrichten verschicken, Guthaben laden, `git push`. Eine automatische
Freigabe ersetzt das Ja nicht. Hat er genau diesen Schritt gerade verlangt, nicht noch einmal fragen.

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

## Ablauf

1. **Projekt bestimmen.** Ist es unklar, mit `AskUserQuestion` anklickbar fragen.
2. **Start-Check**, sobald gebaut oder geändert wird. Er ändert nichts und zeigt auch die Ordner der Projekte. Genau so aufrufen, dann läuft er ohne
   Rückfrage, bis der Nutzer die nächste Nachricht schickt:

   ```bash
   "${CLAUDE_SKILL_DIR}/scripts/start-check.sh"
   ```

   Fehlercode 1: Etwas fehlt, es steht dabei. Fehlercode 3: Die Sandbox verhindert die Prüfung, es fehlt nichts. Dann außerhalb der Sandbox
   wiederholen.
3. **Code holen**, falls ein Projekt fehlt. Überschreibt nichts, fragt aber nach einer Freigabe, weil es Ordner anlegt:

   ```bash
   "${CLAUDE_SKILL_DIR}/scripts/code-holen.sh" builder     # oder v3, avi, alle
   ```

4. **Lesen:** immer [regeln.md](references/regeln.md), dazu nur die Datei zum Projekt:

   | Projekt | Datei |
   |---|---|
   | Activi Agent Builder | [agent-builder.md](references/agent-builder.md) |
   | Activi Voice V3 | [voice-v3.md](references/voice-v3.md) |
   | A.V.I. | [avi.md](references/avi.md) |

   Vor Arbeiten an Stimme, Echo, Auflegen, Guthaben oder Mac-Fenstern auch `${CLAUDE_PLUGIN_ROOT}/skills/voice-fehler-finden-und-beheben/references/erfahrungen.md`.
5. **Arbeiten**, eine Stufe nach der anderen.
6. **Prüfen**, bevor du „fertig“ sagst. Kostenlos, startet die Tests des Projekts:

   ```bash
   "${CLAUDE_SKILL_DIR}/scripts/pruefen.sh" builder        # oder v3, avi
   ```

   Danach die Prüfliste am Ende von `regeln.md` abarbeiten.

## Neues Wissen vorschlagen

Alle Agenten teilen sich das Wissen in diesem Plugin. Hast du etwas gelernt, das der nächste Agent wissen muss, schlag es vor: eine Entscheidung des
Nutzers mit Grund, eine Falle mit Ursache und Lösung, eine Angabe hier, die nicht mehr stimmt. **Nicht:** Zwischenstände, Aufgaben, Vermutungen,
Kundendaten, was schon im Code steht. Meist reicht höchstens ein Vorschlag je Auftrag.

Es gilt erst, wenn der Nutzer es freigibt. Dateien des Plugins nie selbst ändern, das nächste Update ersetzt sie. Bei einem Vorschlag dem Nutzer in
einem Satz sagen, was du vorgeschlagen hast. Fehlercode 3 heißt: Hier darf nicht geschrieben werden, mit Freigabe wiederholen.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/merken.py" voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist.

## Andere Skills

| Wunsch | Skill |
|---|---|
| einen Agenten für eine Firma bauen | `activi-voice:voice-agent-fuer-firma-bauen` |
| etwas geht nicht | `activi-voice:voice-fehler-finden-und-beheben` |
| Kalender, Telefon, CRM und mehr einbauen | `activi-voice:voice-agent-erweitern-kalender-telefon-crm` |

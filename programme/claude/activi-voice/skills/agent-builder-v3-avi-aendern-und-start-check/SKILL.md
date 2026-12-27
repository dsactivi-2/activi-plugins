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

[[einfuegen:wissen/voice/alle/projekte.md]]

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

[[einfuegen:wissen/neues-vorschlagen.md]]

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

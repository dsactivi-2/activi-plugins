---
name: agent-builder
description: "Agent Builder selbst ändern, erweitern oder neu bauen"
---

# Activi Agent Builder ändern

## Wann verwenden, wann nicht

- **Verwenden** bei Arbeiten am Builder selbst: neue Funktion, neues Feld, neue Version, Neubau auf einem anderen Mac.
- **Nicht**, um nur einen Agenten für eine Firma zu bauen: `activi-voice:voice-agent-bauen`.
- **Nicht**, solange bei einer Störung die Ursache unklar ist: zuerst `activi-voice:voice-fehlersuche`.
- **Nicht** für A.V.I., das ist ein eigenes Projekt: `activi-voice:avi`.

## Ablauf

1. `activi-voice:activi-voice` mit `skill_view` laden, falls noch nicht geschehen (Regeln, Prüfliste).
2. Ordner feststellen, das ist `ORT`:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/code-holen.sh" --nur-zeigen
   ```

3. `references/agent-builder.md` lesen: Aufbau, Befehle, was wo geändert wird, feste Entscheidungen. Bei Stimme, Echo, Auflegen oder Guthaben auch
   `skill_view(name="activi-voice:activi-voice", file_path="references/erfahrungen.md")`. Für den Google Kalender `activi-voice:voice-ausbau`.
4. Ändern, dann mit eigenen Ordnern und eigenem Port testen, nie in der laufenden App des Nutzers.
5. Prüfen, im Hintergrund (`background=true`, `notify=true`), denn es dauert:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/pruefen.sh" builder
   ```

6. Prüfliste aus `activi-voice:activi-voice` abarbeiten und sagen, was nicht geprüft ist.

## Nur nach einem Ja des Nutzers

App ersetzen, online stellen (`lk agent deploy`), `git push`, Nummern kaufen, anrufen, etwas verschicken, Gespräche, die Guthaben kosten. Hermes fragt
dabei nicht von selbst, und eine automatische Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

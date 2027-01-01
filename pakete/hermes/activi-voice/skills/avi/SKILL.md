---
name: avi
description: "A.V.I. (Activi Voice Ing) planen und bauen"
---

# A.V.I. bauen

## Wann verwenden, wann nicht

- **Verwenden**, wenn an A.V.I., Activi Voice Ing oder dessen Web-Dashboard geplant oder gebaut wird.
- **Nicht** für den fertigen Agent Builder: `activi-voice:agent-builder`. Die beiden bleiben getrennt.

## Ablauf

1. `activi-voice:activi-voice` mit `skill_view` laden, falls noch nicht geschehen (Regeln, Prüfliste).
2. Ordner feststellen, das ist `ORT`. Fehlt er, mit `code-holen.sh avi` holen:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/code-holen.sh" --nur-zeigen
   ```

3. `references/avi.md` ganz lesen: Stand, Korrekturen am Plan, Stufen, Fallen, offene Fragen. Den Stand im Ordner neu prüfen.
4. Die dort genannte `erfahrungen.md` liegt hier: `skill_view(name="activi-voice:activi-voice", file_path="references/erfahrungen.md")`.
5. Eine Stufe bauen, prüfen, dann erst die nächste. Offene Fragen mit `clarify` stellen, bevor sie etwas blockieren.
6. Prüfen. Solange es keine Tests gibt, meldet das Skript ehrlich, dass nichts geprüft ist:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/pruefen.sh" avi
   ```

## Nur nach einem Ja des Nutzers

Online stellen, `git push`, Nummern kaufen, anrufen, etwas verschicken, Gespräche, die Guthaben kosten. Hermes fragt dabei nicht von selbst, und eine
automatische Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

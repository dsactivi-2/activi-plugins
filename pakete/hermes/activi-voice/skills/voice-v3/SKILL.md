---
name: voice-v3
description: "Activi Voice V3 starten, prüfen, ändern, neu bauen"
---

# Activi Voice V3 ändern

## Wann verwenden, wann nicht

- **Verwenden** bei Fragen, Fehlern, neuen Funktionen oder einem Neubau von Activi Voice V3, der Mac-App zum Vorführen („Voice-Demo“).
- **Nicht**, um einen eigenen Agenten für eine Firma anzulegen: `activi-voice:voice-agent-bauen`.
- Ist die Ursache einer Störung noch unklar, zuerst `activi-voice:voice-fehlersuche`.

## Ablauf

1. `activi-voice:activi-voice` mit `skill_view` laden, falls noch nicht geschehen (Regeln, Prüfliste).
2. Ordner feststellen, das ist `ORT`:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/code-holen.sh" --nur-zeigen
   ```

3. `references/voice-v3.md` lesen: Aufbau, Befehle, Protokolle, feste Entscheidungen, bekannte Schwächen. Bei Echo, Stimme oder den Mac-Fenstern auch
   `skill_view(name="activi-voice:activi-voice", file_path="references/erfahrungen.md")`.
4. Ändern und mit eigenem Port und eigenem Ordner testen, nie in der laufenden App des Nutzers.
5. Prüfen und die Prüfliste aus `activi-voice:activi-voice` abarbeiten:

   ```bash
   "${HERMES_SKILL_DIR}/../activi-voice/scripts/pruefen.sh" v3
   ```

## Nur nach einem Ja des Nutzers

App ersetzen, online stellen, `git push`, anrufen, etwas verschicken, Gespräche, die Geld kosten. Hermes fragt dabei nicht von selbst, und eine automatische
Freigabe ersetzt das Ja nicht. Hat er den Schritt gerade selbst verlangt, nicht noch einmal fragen.

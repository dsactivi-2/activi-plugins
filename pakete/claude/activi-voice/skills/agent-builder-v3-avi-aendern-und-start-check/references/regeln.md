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

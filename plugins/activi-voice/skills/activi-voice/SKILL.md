---
name: activi-voice
description: Einstieg in die drei Voice-Projekte Activi Agent Builder, Activi Voice V3 und A.V.I. – was wofür da ist, Start-Check, Code holen, Regeln, Prüfliste vor „fertig“. Zuerst laden, wenn an einem dieser Projekte gebaut, etwas repariert oder erklärt werden soll, oder wenn der Nutzer „Activi Voice“ sagt und unklar ist, welches Projekt gemeint ist.
---

# Activi Voice: Einstieg

Der Nutzer ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen
(„Cloud“ meint meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

## Welches Projekt?

| Projekt | Wofür | Ort | GitHub (alle privat) | Skill |
|---|---|---|---|---|
| **Activi Agent Builder** | per Formular eigene Agenten bauen, testen, online stellen. Nur für den Nutzer selbst | `/Users/Agents/Agent-Builder` | `dsactivi-2/activi-agent-builder` | `agent-builder` |
| **Activi Voice V3** | Kunden etwas vorführen: Formular ausfüllen, sofort sprechen | `/Users/Agents/Script Bibliothek/skripte/Voice-Agenten/voice-demo` | `dsactivi-2/skript-bibliothek` | `voice-v3` |
| **A.V.I.** (Activi Voice Ing) | geplanter Builder mit Web-Dashboard. Bisher nur Pläne, kein Code (Stand 27.12.2026) | `~/Projects/Activi-Voice-Ing` | `dsactivi-2/Activi-Voice-Ing` | `avi` |

**Agent Builder und A.V.I. bleiben getrennt.** Das hat der Nutzer am 27.12.2026 entschieden. Nichts zusammenlegen, keinen Code
gemeinsam nutzen, höchstens Ideen übernehmen.

Weitere Skills: `voice-agent-bauen` (einen Agenten für eine Firma bauen), `voice-fehlersuche`, `voice-ausbau` (Kalender, Telefon, CRM).

## So fängst du an

`scripts/` liegt neben dieser Datei, nimm den vollen Pfad.

```bash
scripts/start-check.sh            # fehlt etwas auf diesem Mac? Ändert nichts
scripts/code-holen.sh alle        # holt fehlende Projekte von GitHub oder vom Stick, überschreibt nichts
```

Danach im Projekt: `AGENTS.md`, `LIESMICH.md` (bei A.V.I. `docs/ÜBERGABE.md`), `git log -5`, `git fetch` und der Stand gegen
`origin/main`. An den Projekten arbeiten manchmal mehrere Agenten. Fremde offene Änderungen nicht anfassen, sondern melden.

Ist etwas nicht angemeldet, macht das der Nutzer selbst: `lk cloud auth`, `gh auth login`, OpenAI-Key in Activi Voice V3.

## Was du nie verwechseln darfst

- **GPT Live** und **GPT Realtime** sind zwei verschiedene Modellfamilien. GPT Live hört und spricht gleichzeitig, GPT Realtime
  abwechselnd.
- `gpt-live-1.2` lief direkt bei OpenAI (so nutzt es V3 mit eigenem Key). Über LiveKit Inference standen am 27.12.2026 nur
  `openai/gpt-live-1` und `openai/gpt-live-1.1` in der Doku.
- Modelle, Stimmen und Preise ändern sich. Vor jeder Aussage und jedem Code nachlesen: MCP `livekit-docs` oder
  `https://docs.livekit.io/llms.txt`.

## Regeln

1. **Nur mit ausdrücklichem Ja:** online stellen, Nummern kaufen, jemanden anrufen, Nachrichten verschicken, Guthaben laden, `git push`.
2. **Laufende Fenster des Nutzers nie schließen oder ersetzen.** Vor dem Installieren fragen. Eigene Tests laufen mit eigenen
   Ordnern und Ports, siehe die Skills der Projekte.
3. **Gespräche kosten Geld.** Vorher sagen, über welches LiveKit-Projekt oder welchen Key sie laufen.
4. **Zugänge nie ausgeben**, nicht in Git, nicht in Protokolle, nicht als Angabe hinter einem Befehl.
5. Nicht ändern: MacASS, MacActivi, `~/livekit-gpt-live-agent/agent_gpt_live.py`.
6. Commits mit der GitHub-Noreply-Adresse, sonst lehnt GitHub ab. Vorhandene Einstellung im Repo nutzen.
7. Der Vorschlag von Renovate „update python to >=3.15“ bleibt offen, bis die LiveKit-Pakete damit geprüft sind.
8. Werbeanrufe an Privatpersonen brauchen in Deutschland eine vorherige Einwilligung. Vor dem ersten Anruf ansprechen.

## Prüfliste vor „fertig“

```bash
scripts/pruefen.sh builder        # Tests, je Bauart ein Probe-Agent, Zugangsdaten. Kostenlos
scripts/pruefen.sh v3
```

- [ ] Prüfung oben bestanden
- [ ] Oberfläche wirklich angesehen, nicht nur Tests
- [ ] Bei Änderungen an Stimme, Ablauf oder Werkzeugen: ein echtes Gespräch, mit Erlaubnis
- [ ] Anleitung und Stand (`LIESMICH.md`, `PLAN.md`) passen noch
- [ ] App neu gebaut, falls sich etwas an ihr geändert hat
- [ ] Gesagt, was **nicht** geprüft ist

Fehlt ein Punkt, heißt es nicht „fertig“, sondern „gebaut, noch nicht geprüft: …“.

## Was wir gelernt haben

`references/erfahrungen.md` lesen, bevor du an Stimme, Echo, Auflegen, Guthaben oder den Mac-Fenstern arbeitest.

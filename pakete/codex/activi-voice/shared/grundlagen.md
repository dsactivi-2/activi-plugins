# Grundlagen für alle Voice-Skills in Codex

## Mit dem Nutzer

Er ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen („Cloud“ meint
meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

## Skripte dieses Plugins

`start-check.sh`, `code-holen.sh`, `pruefen.sh`, `merken.py` und `angaben-beispiel.json` liegen in `../scripts/`, gesehen von dieser Datei.
Mit `bash` und vollem Pfad aufrufen. Nie etwas in den Plugin-Ordner schreiben, er wird bei jedem Update ersetzt.

## Sandbox und Freigaben

Läuft Codex ohne Sandbox, gelten nur die Regeln zum Ja weiter unten. Sonst:

- **Sofort mit Freigabe außerhalb der Sandbox starten:** `start-check.sh`, `code-holen.sh`, `pruefen.sh`, `uv sync`, `uv run`, `lk`, `gh`, `open`,
  `git fetch`, `git add`, `git commit`, die Skripte unter `app/` und alles, was außerhalb des Arbeitsordners schreibt (zum Beispiel `~/Voice-Agenten`).
  Sie brauchen Internet, Schlüsselbund, Zwischenspeicher oder den geschützten `.git`-Ordner. Ohne Freigabe geht `code-holen.sh --nur-zeigen`.
- **Fehlercode 3 oder „NICHT PRÜFBAR“** heißt: hier nicht prüfbar. Mit Freigabe wiederholen. Nie daraus schließen, dass etwas fehlt.
- Meldet `lk`, `gh` oder `curl` in der Sandbox „nicht angemeldet“ oder „kein Netz“, erst außerhalb gegenprüfen, dann den Nutzer bitten.
- Freigaben für den einzelnen Befehl holen. Keine dauerhafte Erlaubnis für `bash`, `python3` oder `uv run` vorschlagen.
- Sind Freigaben abgeschaltet oder abgelehnt, sagen, was dadurch ungeprüft bleibt. Einstellungen von Codex nicht ändern.

## Das Ja des Nutzers

**Vorgabe des Nutzers:** Online stellen, Nummern kaufen, anrufen, Nachrichten verschicken, Guthaben laden und `git push` nur nach seinem Ja hier im
Chat. Eine Freigabe durch die automatische Prüfung von Codex ist kein Ja von ihm. Hat er genau diesen Schritt gerade selbst verlangt, nicht noch
einmal fragen. Sonst alles bis dahin fertig machen, die Frage ans Ende der Antwort stellen und warten.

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
python3 ../scripts/merken.py voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist. `../scripts/` ist von dieser Datei aus gesehen.

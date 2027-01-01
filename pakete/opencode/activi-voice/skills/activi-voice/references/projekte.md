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

# Fehlerbilder

## Protokoll lesen

```bash
tail -40 ~/Library/Logs/"Activi Agent Builder"/ablauf.log ~/Library/Logs/"Activi Agent Builder"/fehler.log
tail -40 ~/Library/Logs/"Activi Voice V3"/fehler.log ~/Library/Logs/"Activi Voice V3"/ablauf.log
pgrep -fl "MacOS/AgentBuilder|MacOS/ActiviVoice"      # nur nachsehen, nichts beenden
```

## Zuordnen

| Anzeichen | Wahrscheinliche Ursache | Prüfen | Beheben |
|---|---|---|---|
| Bleibt stumm, 429 im Protokoll | Guthaben des LiveKit-Projekts leer | im Agenten-Ordner `uv run python src/zugang.py` (unter einem Cent) | in der App anderes Projekt wählen |
| Bleibt stumm, kein Fehler | Mikrofon nicht erlaubt oder falsches Gerät | Systemeinstellungen, `lk agent console --list-devices` | Erlaubnis geben, Gerät wählen |
| Hört sich selbst, stottert, bricht ab | Echo | mit Kopfhörern wiederholen. Weg damit: war es Echo | Kopfhörer, in V3 den Weg „API-Key“ |
| „Key kennt OpenAI nicht“ | alter `OPENAI_API_KEY` in der Umgebung oder Key gesperrt | App vom Finder starten, nicht aus dem Terminal | neuen Key in der App eingeben |
| „kein Zugang zu dem Modell“ | Konto nicht freigeschaltet oder Modellname falsch | Name in der aktuellen Doku | anderes Modell oder LiveKit-Weg |
| Legt vor dem Abschied auf | falsche Reihenfolge von Abschied und `end_call` | `art` in `src/agent.json` | siehe `erfahrungen.md` |
| Behauptet, etwas notiert zu haben | kein Webhook, oder Prompt geändert | `ERGEBNIS_WEBHOOK_URL` gesetzt? Nur ja oder nein zeigen | Webhook einrichten oder Prompt richten |
| Ruft das Werkzeug nicht auf (GPT Live) | Werkzeug fehlt in der Delegation policy | `tool_lines()` in `src/agent.py` | dort ergänzen, Test schreiben |
| Lange Pausen vor der Antwort | langsames Werkzeug oder Modell | Zeiten im Protokoll | Werkzeug beschleunigen, `turns/tuning` in der LiveKit-Doku |
| Keine LiveKit-Projekte in der Liste | nicht angemeldet | `lk project list` | Nutzer: `lk cloud auth` |
| Modell-Liste ist alt | Doku war nicht erreichbar | Hinweis oben in der App | Internet prüfen, App neu öffnen |
| Online, antwortet aber nicht | nicht gestartet, Zugänge fehlen, falscher `agent_name` | `lk agent status`, `lk agent logs`, `lk agent secrets` im Agenten-Ordner | fehlenden Zugang ergänzen, nur mit Ja neu online stellen |
| Erste Antwort online dauert sehr lange | Agent schläft und startet erst | `lk agent status` zeigt „Sleeping“ | größerer LiveKit-Tarif oder damit leben |
| Anruf kommt nicht an | Dispatch Rule passt nicht | `lk sip dispatch list`, `lk sip inbound list` | `agent_name` aus `src/agent.json` eintragen |
| App startet nicht | `uv` oder `lk` fehlt | `start-check.sh` | Fehlendes installieren |

## Nachstellen, ohne Geld auszugeben

`uv run pytest` im Agenten-Ordner. Danach `lk agent console --text` (tippen statt sprechen, kostet weniger als ein Gespräch, aber etwas).
`lk agent console --record` nimmt ein Gespräch auf. Vorher fragen, denn Aufnahmen sind persönliche Daten.

## Beheben

1. Den Fehler zuerst mit einem Test festhalten, der scheitert.
2. Kleinste Änderung. Liegt es an der Vorlage, dort beheben, nicht nur im einen Agenten.
3. Prüfliste vor „fertig“ abarbeiten.
4. War es etwas Neues, festhalten, wie am Ende von `erfahrungen.md` beschrieben.

Dem Nutzer sagen: was los war, was jetzt anders ist, was er tun muss, was noch ungeprüft ist.

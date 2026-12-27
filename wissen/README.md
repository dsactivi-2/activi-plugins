# Gemeinsames Wissen

Was alle Agenten über die Projekte wissen müssen. Getrennt nach Projekt, damit jeder nur lädt, was er braucht.

| Bereich | Projekte | Kommt mit dem Plugin |
|---|---|---|
| `voice/` | `agent-builder`, `voice-v3`, `avi`, für mehrere: `alle` | `activi-voice` |
| `skripte/` | `skript-bibliothek`, `audit-kit`, für mehrere: `alle` | `skript-werkstatt` |
| `plugins/` | dieses Repo selbst | keinem, nur für Arbeiten hier |

Der Paketbauer lässt nicht zu, dass ein Plugin Wissen aus einem fremden Bereich mitbringt. Ein Skill öffnet nur die Datei zu seinem Projekt.
Je Projekt: `aufbau.md` (so ist es gebaut) und `entscheidungen.md` (so ist es entschieden, mit Grund). Im Plugin werden beide zu einer Datei.
Wie der Code zusammenhängt, steht nicht hier, das zeigt Graphify.

## Was hinein gehört

Aufbau, Entscheidungen mit Grund, bekannte Fallen, Stand. Nur Geprüftes, mit Datum und Quelle.
**Nicht hinein:** Zugangsdaten, Namen und Daten von Kunden, Gesprächsverläufe, Aufgabenlisten, was schon im Code oder in dessen `AGENTS.md` steht.

## So kommt Neues hinein

1. **Vorschlagen:** Ein Agent ruft `merken.py` auf. Der Vorschlag landet auf dem Mac in `~/.local/share/activi-plugins/eingang/`, nicht hier.
   Er gilt noch nicht.
2. **Prüfen:** Ein Agent geht nach `PFLEGE.md` vor und legt dem Nutzer eine kurze Liste vor.
3. **Freigeben:** Erst mit dem Ja des Nutzers kommt es in diesen Ordner und mit der nächsten Version in alle vier Programme.

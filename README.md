# Activi-Plugins

Zwei Plugins, mit denen Claude Code, OpenCode, Hermes und Codex deine Voice-Projekte und deine Skripte kennen.
Jedes Programm bekommt eine eigene Fassung, das Wissen darin ist für alle dasselbe.

| Plugin | Damit kann der Agent |
|---|---|
| **activi-voice** | Activi Agent Builder, Activi Voice V3 und A.V.I. bauen, prüfen, reparieren und erweitern; Voice-Agenten für Firmen bauen |
| **skript-werkstatt** | Skripte finden, gute Skripte bauen, vorhandene prüfen (**Audit-Kit Check**), neue Automatisierungen finden und bauen (**Audit-Kit Architekt**) |

## Einrichten und erneuern

Doppelklick auf `einrichten.command`. Danach die laufenden Programme neu starten. Von selbst erneuert sich nichts.
Was du in einem Programm ausgeschaltet hast, bleibt aus. Entfernen: Doppelklick auf `entfernen.command`.
Auf einem neuen Mac: Stick einstecken und dort „Skills einrichten“ doppelklicken.

## Das kannst du sagen

| Du möchtest | Sag zum Beispiel |
|---|---|
| einen Voice-Agenten | „Bau mir einen Voice-Agenten für den Obsthof Müller, er soll Äpfel verkaufen.“ |
| eine neue Funktion | „Bau in den Agent Builder den Google Kalender ein.“ |
| einen Fehler finden | „Lina bleibt stumm, woran liegt das?“ |
| wissen, ob alles bereit ist | „Mach den Start-Check für Activi Voice.“ |
| Skripte prüfen | „Lass das Audit-Kit Check über diesen Ordner laufen: …“ |
| Ideen für neue Skripte | „Hier ist mein Projektordner, lass den Audit-Kit Architekt rüberlaufen.“ |
| ein Skript finden | „Such mir ein Skript, das Rechnungen sortiert.“ |

Berichte liegen unter `~/Audit-Berichte/`. Geprüft wird nur durch Lesen, nichts wird gestartet oder verändert.

## Gemeinsames Wissen

Im Ordner `wissen/` steht, was alle Agenten wissen müssen: Aufbau, Entscheidungen und bekannte Fallen, getrennt nach Projekt. Jeder Agent
lädt nur den Teil zu seinem Projekt. Neues können Agenten nur vorschlagen. Es gilt erst, wenn du es freigibst.

Sag zum Beispiel im Ordner Activi-Plugins: „Pfleg das gemeinsame Wissen.“ Du bekommst eine kurze Liste und sagst Ja oder Nein.

## Was die Plugins nicht können

Sie melden dich nirgends an und stellen ohne dein Ja nichts online. Grün im Audit heißt „nichts gefunden“, nicht „sicher“.

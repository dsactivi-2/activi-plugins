# Skript-Werkstatt für Claude Code

Damit findet, prüft und baut Claude Skripte für dich.

## Das kannst du sagen

- „Such mir ein Skript, das Rechnungen sortiert.“
- „Prüf die Skripte in diesem Ordner auf Fehler und Gefahren: …“
- „Hier ist mein Projektordner. Was kann ich da automatisieren?“
- „Schreib mir ein Skript, das meine Screenshots nach Monat sortiert.“

Claude wählt den passenden Skill selbst. Beim Suchen, Prüfen und Untersuchen fragt es einmal um Erlaubnis. Das gilt bis zu deiner nächsten
Nachricht, danach kann es wieder fragen. Berichte liegen unter `~/Audit-Berichte/`.

**Du hast sehr viele Skills?** Ab etwa 80 anderen sieht Claude von diesen hier nur noch die Namen und wählt vielleicht den falschen. Dann rufst du den
Skill selbst auf: `/` tippen, ein Wort aus dem Namen dazu (zum Beispiel `pruefen`), anklicken und den Wunsch dahinter schreiben.

| Wofür | Skill |
|---|---|
| Skripte suchen, die Bibliothek erklären | `skripte-suchen-und-bibliothek-erklaeren` |
| Skripte prüfen | `skripte-pruefen-audit-kit-check` |
| Ideen für neue Skripte | `automatisierung-vorschlagen-audit-kit-architekt` |
| ein Skript schreiben | `skripte-schreiben-und-verbessern` |

## Was es nicht tut

Geprüfte Skripte werden nur gelesen, nie gestartet oder verändert. Fremde Skripte liest ein eigener Helfer, der nichts starten kann. Repariert wird erst
nach deinem Ja. „Grün“ heißt „nichts gefunden“, nicht „sicher“.

Die Suche braucht die App „Skript-Bibliothek“ auf dem Mac oder den eingesteckten Stick. Alles andere geht auch ohne.
Es läuft in Claude Code: im Terminal, im Code-Bereich der Claude-App und in VS Code. Im normalen Claude-Chat ist es nicht dabei.

## Erneuern und entfernen

Doppelklick auf `einrichten.command`, danach in Claude eine neue Sitzung öffnen. Entfernen: Doppelklick auf `entfernen.command`.
Ausschalten ohne Entfernen geht in der Claude-App unter **+** > **Plugins** > **Manage plugins**.

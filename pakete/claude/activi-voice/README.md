# Activi Voice für Claude Code

Damit kennt Claude deine drei Voice-Projekte: den Activi Agent Builder, Activi Voice V3 und A.V.I.

## Das kannst du sagen

- „Mach den Start-Check für Activi Voice und sag mir, was fehlt.“
- „Bau mir einen Voice-Agenten für den Obsthof Müller, er soll Äpfel verkaufen.“
- „Lina bleibt stumm, woran liegt das?“
- „Bau in den Agent Builder den Google Kalender ein.“

Claude wählt den passenden Skill selbst. Beim Start-Check fragt es einmal um Erlaubnis. Das gilt bis zu deiner nächsten Nachricht, danach kann es
wieder fragen.

**Du hast sehr viele Skills?** Ab etwa 80 anderen sieht Claude von diesen hier nur noch die Namen und wählt vielleicht den falschen. Dann rufst du den
Skill selbst auf: `/` tippen, ein Wort aus dem Namen dazu (zum Beispiel `firma`), anklicken und den Wunsch dahinter schreiben.

| Wofür | Skill |
|---|---|
| Agenten für eine Firma bauen | `voice-agent-fuer-firma-bauen` |
| Fehler finden | `voice-fehler-finden-und-beheben` |
| Kalender, Telefon und mehr einbauen | `voice-agent-erweitern-kalender-telefon-crm` |
| Agent Builder, V3 oder A.V.I. ändern, Start-Check | `agent-builder-v3-avi-aendern-und-start-check` |

## Was es nicht tut

Es stellt nichts online, ruft niemanden an, kauft keine Nummern und verschickt nichts, solange du nicht Ja sagst. Es meldet dich nirgends an.
Es läuft in Claude Code: im Terminal, im Code-Bereich der Claude-App und in VS Code. Im normalen Claude-Chat ist es nicht dabei.

## Erneuern und entfernen

Doppelklick auf `einrichten.command`, danach in Claude eine neue Sitzung öffnen. Entfernen: Doppelklick auf `entfernen.command`.
Ausschalten ohne Entfernen geht in der Claude-App unter **+** > **Plugins** > **Manage plugins**.

Lernt Claude etwas Neues, schlägt es das für das gemeinsame Wissen vor. Es gilt erst, wenn du es freigibst. Die Vorschläge bleiben bei Updates und beim Entfernen erhalten.

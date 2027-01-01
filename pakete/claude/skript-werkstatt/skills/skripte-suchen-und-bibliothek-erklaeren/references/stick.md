# Stick

- Er enthält die Dateien selbst, nicht nur Verweise: `Skripte/` (dazu `verzeichnis.json`), `Daten/`, die App, `Plugins/`, `Apps/` und `Vorlagen/`.
  Sind die Skripte auf dem Mac weg, kommen sie von dort zurück.
- Es sind Kopien. Die Originale auf dem Mac wurden nicht verschoben und laufen dort wie immer.
- Die Kopien sind zum Aufbewahren da, nicht zum Starten vom Stick. Viele Skripte brauchen Dateien neben sich oder feste
  Orte auf dem Mac. Erst an den ursprünglichen Ort zurückholen, dann starten.
- Auf dem Stick liegen nur die Skript-Dateien, nicht die ganzen Projekte. Einstellungen, Daten und benötigte Programme
  müssen auf einem neuen Mac separat vorhanden sein.
- Fremde Skripte, die zu installierten Programmen gehören, sind nicht dabei. Sie kommen mit dem Programm zurück.
- Neue oder geänderte Skripte kommen erst nach **Neu einlesen** und **Sichern** auf den Stick.
- Fehlen eigene Skripte auf dem Mac, meldet die App das beim Start mit eingestecktem Stick. Der Nutzer wählt: alle, einzelne
  oder „nicht mehr fragen“. Später geht es über **Sichern** > „Fehlende Skripte vom Stick zurückholen“. Danach steht im
  Bericht, was den zurückgeholten Skripten noch fehlt. Selbst gelöschte Skripte meldet die App nicht von allein.
- Neuer Mac: App vom Stick starten, **Sichern**, „Alles auf diesen Mac übernehmen“. Vorhandenes wird nie überschrieben.
- Vor dem Auswerfen die App schließen.

## Stick auffrischen

Skripte frischt der Nutzer selbst auf: **Sichern**, dann den Stick wählen. Kommen Programme oder Plugins dazu, macht es ein Agent,
aber nur nach einem Ja und mit eingestecktem Stick:

```bash
cd "ORT DER SKRIPT-BIBLIOTHEK" && app/stick.sh /Volumes/SKRIPTE
```

Das formatiert nichts. Es erneuert App, Quelltexte, Plugins und Vorlagen und sichert die Skripte.
Ist der Stick noch ohne Passwort, das dazusagen: Darauf können Skripte mit Zugangsdaten liegen.

## Am Programm selbst arbeiten

GitHub: `dsactivi-2/skript-bibliothek` (privat). Auf diesem Mac liegt es meist unter `/Users/Agents/Script Bibliothek`, sonst unter
`~/Activi/Script Bibliothek`. Zuerst dort `AGENTS.md` lesen. Die Anleitungen für Agenten stehen in `dsactivi-2/activi-plugins`. Ändert sich ein
Knopf, dort auch `wissen/skripte/skript-bibliothek/knoepfe.md` anpassen.

# Entscheidungen: Skript-Bibliothek

Gilt, bis der Nutzer etwas anderes sagt. Widerspricht ihm eine Aufgabe, vorher fragen.

| Datum | Entschieden | Warum | Quelle |
|---|---|---|---|
| 27.12.2026 | Verzeichnis, kein Programm zum Ausführen. Agenten suchen und lesen nur | Gefundene Skripte sind nicht geprüft | `AGENTS.md` der Bibliothek |
| 27.12.2026 | Keine Zeitpläne und kein automatisches Starten von Skripten. Ausnahme: Beim Einstecken öffnet der Stick die App | Der Nutzer hat es abgelehnt | Nutzer, `AGENTS.md` |
| 27.12.2026 | Auf GitHub nur Skripte ohne gefundene Zugangsdaten, das Repo bleibt privat | Zugangsdaten dürfen den Mac nicht verlassen | `AGENTS.md` der Bibliothek |
| 27.12.2026 | Auf dem Stick liegen Kopien, die Originale bleiben, wo sie sind | Über die Hälfte der Skripte braucht Dateien neben sich | `AGENTS.md` der Bibliothek |

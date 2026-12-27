# Erfahrungen aus dem Bau

Stand 27.12.2026. Alles hier ist beim Bauen wirklich aufgetreten. Zahlen und Modellnamen vor Gebrauch neu prüfen.

## Guthaben und Zugänge

| Was war | Woran erkannt | Was hilft |
|---|---|---|
| Agent bleibt stumm | LiveKit meldet 429 `MaxGatewayCredits`: Das KI-Guthaben des Projekts ist leer | anderes LiveKit-Projekt wählen. Jedes Projekt hat eigenes Guthaben. Vor dem Gespräch mit `src/zugang.py` prüfen |
| Sprachmodelle scheitern, der Rest geht | Sprachmodelle haben bei LiveKit ein eigenes Guthaben, eine Prüfung mit einem Textmodell merkt das nicht | das Sprachmodell selbst kurz verbinden, ohne zu sprechen |
| Gültiger Key wird abgelehnt | In der Umgebung des Terminals steckt ein alter `OPENAI_API_KEY` | den Key aus dem Schlüsselbund nehmen und die alte Variable vorher entfernen |
| Falsches LiveKit-Projekt | `LIVEKIT_…` aus der Umgebung gewinnt gegen die Datei | solche Variablen beim Start von Unterprogrammen entfernen, Projekt immer mit `--project` nennen |

## Gespräch

- **Echo:** In der Web-Ansicht eines Mac-Fensters kam die Stimme des Agenten zurück ins Mikrofon (gemessen −22 dB, mit nativem WebRTC
  −84 dB). Folge: Er hört sich selbst und stottert. Deshalb nutzt V3 mit API-Key natives WebRTC. Über LiveKit: Kopfhörer.
- **Auflegen vor dem Abschied:** Duplex-Modelle sprechen, während sie ein Werkzeug aufrufen, also erst verabschieden, dann `end_call`.
  Die anderen Modelle rufen erst `end_call` auf und sprechen den Abschied danach.
- **GPT Live sieht seine Werkzeuge nicht.** Es gibt Aufgaben an ein Denkmodell im Hintergrund ab. Welche Werkzeuge es gibt und wann es
  abgibt, muss im Prompt stehen (Delegation policy).
- **Wörtliche Begrüßung** geht nur bei getrenntem Hören, Denken und Sprechen. Sprachmodelle formulieren selbst.
- **Versprechen:** Ohne Werkzeug behauptet ein Agent leicht, er habe etwas notiert. Deshalb steht im Prompt, was er nicht kann.
- **Ergebnis speichern** vor dem Abschied, sonst legt er auf, bevor es gespeichert ist.
- Gemini Live Duplex spricht laut Doku nur Englisch.

## Mac-Fenster

- Die Fenster sind Swift um einen lokalen Python-Server. Bricht das Fenster ab, muss der Server von selbst enden: Er bekommt die
  Nummer des Elternprozesses und prüft sie.
- Programme aus dem Finder kennen die Pfade des Terminals nicht. Startskripte setzen `PATH` selbst.
- Mit Apple-Zertifikat merkt sich macOS die Mikrofon-Erlaubnis auch nach einem Neubau, ohne fragt es jedes Mal.
- V3 behält Kennung und Schlüsselbund-Dienst `Activi Voice V2 Demo`. Umbenennen würde Erlaubnis, Key und Daten verlieren.

## Bauen und Testen

- Nur Standardbibliothek im Agent Builder: Er startet dadurch auch auf einem neuen Mac sofort.
- Eingaben werden in einem einzigen Durchgang in die Vorlage gesetzt. So kann `{{…}}` in einer Eingabe nichts auslösen.
- `.env`-Dateien gehören in `.dockerignore`. Nach dem Bau im Paket nachsehen, nicht darauf vertrauen.
- GitHub lehnt Commits mit privater E-Mail ab (GH007).

## Noch nie geprüft

Online stellen über den Builder, Telefon (Nummer, SIP, echte Anrufe), Gemini Live Duplex im Gespräch, Umzug auf einen zweiten Mac.

## Neues festhalten

Neue Erfahrungen gehören nicht in diese Datei, sie wäre nach dem nächsten Update weg. Unten anfügen in
`~/.local/share/activi-plugins/erfahrungen.md` (bei Bedarf anlegen): Datum, Anzeichen, Ursache, Lösung, kein Kundenname, keine Zugänge.
Diese Datei ebenfalls lesen, falls es sie gibt.

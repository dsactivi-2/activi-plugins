---
name: activi-voice
description: Einstieg in die drei Voice-Projekte Activi Agent Builder, Activi Voice V3 und A.V.I. – was wofür da ist, Start-Check, Code holen, Regeln, Prüfliste vor „fertig“. Zuerst laden, wenn an einem dieser Projekte gebaut, etwas repariert oder erklärt werden soll, oder wenn der Nutzer „Activi Voice“ sagt und unklar ist, welches Projekt gemeint ist.
---

# Activi Voice: Einstieg

Der Nutzer ist kein Entwickler und diktiert oft. Antworte auf Deutsch, kurz, mit einfachen Worten. Verhörtes nach Sinn verstehen
(„Cloud“ meint meist Claude). Er bedient alles mit der Maus: Eine Lösung, die ein Terminal verlangt, ist für ihn keine.

## Ablauf

1. `references/regeln.md` und `references/projekte.md` lesen. Sie liegen neben dieser Datei und gelten für alle Voice-Skills.
2. Start-Check mit dem Werkzeug `shell` starten. Nimm den vollen Pfad zum Ordner dieses Skills:

   ```bash
   scripts/start-check.sh            # fehlt etwas auf diesem Mac? Ändert nichts
   scripts/code-holen.sh alle        # holt fehlende Projekte von GitHub oder vom Stick, überschreibt nichts
   ```

   Fehlercode 3 heißt „hier nicht prüfbar“, nicht „fehlt“.
3. Dem Nutzer in wenigen Sätzen sagen, was bereit ist, was fehlt und was davon nur er selbst machen kann (Anmeldungen).
4. Den passenden Skill laden (Werkzeug `skill`):

   | Aufgabe | Skill |
   |---|---|
   | am Activi Agent Builder arbeiten | `agent-builder` |
   | an Activi Voice V3 arbeiten | `voice-v3` |
   | an A.V.I. arbeiten | `avi` |
   | einen Agenten für eine Firma bauen | `voice-agent-bauen` |
   | etwas geht nicht | `voice-fehlersuche` |
   | Kalender, Telefon, CRM, nächste Stufe | `voice-ausbau` |

   Ist unklar, welches Projekt gemeint ist, mit dem Werkzeug `question` fragen und die drei Projekte zur Auswahl geben.

## Bevor du „fertig“ sagst

```bash
scripts/pruefen.sh builder           # Tests, je Bauart ein Probe-Agent, Zugangsdaten. Kostenlos. Auch: v3, avi
```

Das dauert einige Minuten, also im Hintergrund starten. Danach die Prüfliste in `references/regeln.md` abarbeiten.

## Freigaben

Online stellen, Nummern kaufen, anrufen, Nachrichten verschicken, Guthaben laden und `git push` nur nach einem Ja des Nutzers im
Gespräch. Dass OpenCode einen Befehl ohne Nachfrage ausführt, ersetzt dieses Ja nicht. Hat er genau diesen Schritt gerade selbst
verlangt, nicht noch einmal fragen.

## Nachlesen

- `references/erfahrungen.md`: vor Arbeiten an Stimme, Echo, Auflegen, Guthaben oder den Mac-Fenstern lesen.
- LiveKit nie aus dem Gedächtnis: Gibt es den MCP-Server `livekit-docs`, läuft er über das Werkzeug `execute`
  (`search({ namespace: "livekit-docs" })`). Sonst `https://docs.livekit.io/llms.txt` mit `webfetch`.

## Neues Wissen vorschlagen

Alle Agenten teilen sich das Wissen in diesem Plugin. Hast du etwas gelernt, das der nächste Agent wissen muss, schlag es vor: eine Entscheidung des
Nutzers mit Grund, eine Falle mit Ursache und Lösung, eine Angabe hier, die nicht mehr stimmt. **Nicht:** Zwischenstände, Aufgaben, Vermutungen,
Kundendaten, was schon im Code steht. Meist reicht höchstens ein Vorschlag je Auftrag.

Es gilt erst, wenn der Nutzer es freigibt. Dateien des Plugins nie selbst ändern, das nächste Update ersetzt sie. Bei einem Vorschlag dem Nutzer in
einem Satz sagen, was du vorgeschlagen hast. Fehlercode 3 heißt: Hier darf nicht geschrieben werden, mit Freigabe wiederholen.

```bash
python3 scripts/merken.py voice/avi "Kurzer Titel" \
  --was "Was gilt" --warum "Grund oder Ursache" --quelle "Datei, Test oder Nutzer"
```

Statt `voice/avi` auch `voice/agent-builder`, `voice/voice-v3`, `voice/alle`. Mit `--offen` zeigt es, was schon vorgeschlagen ist.

# A.V.I. bauen

`ORT` ist der Ordner, den der Start-Check bei `avi` nennt.

**Stand 27.12.2026:** nur Pläne und leere Ordner, noch kein Code. Vor dem Start neu prüfen, daran arbeiten auch andere Agenten:

```bash
cd ORT
git fetch && git status -sb && git log --oneline -5
find builder dashboard tests -name '*.py' -size +0
```

## Grenze zum Agent Builder

A.V.I. bleibt ein **eigenes Projekt** (Entscheidung des Nutzers, 27.12.2026). Nichts zusammenlegen, keinen Code voneinander laden.
Der Agent Builder und V3 dürfen gelesen werden, um bewährte Lösungen nachzubauen. Dort nichts ändern.

Beide wollen nach `~/Voice-Agenten/<name>` schreiben. Damit sie sich nicht in die Quere kommen, bekommt A.V.I. einen eigenen Ordner.
Vorschlag: `~/Voice-Agenten-AVI/`. Vorher den Nutzer fragen, denn der Plan nennt noch den gemeinsamen Ordner.

## Lesen, in dieser Reihenfolge

`AGENTS.md` → `docs/ÜBERGABE.md` → `docs/architektur.md` → `docs/ablauf.md` → `docs/modelle.md` → `docs/tools.md`, dann
`erfahrungen.md` aus diesem Plugin. Die Fehler darin muss A.V.I. nicht noch einmal machen.

## Am Plan zu korrigieren

| Im Plan steht | Geprüft am 27.12.2026 |
|---|---|
| `inference.DuplexModel(model="openai/gpt-live-1.2")` | Über LiveKit Inference nennt die Doku nur `gpt-live-1` und `gpt-live-1.1`. 1.2 nur direkt bei OpenAI |
| Modelle und Stimmen fest in `modelle.py`, `stimmen.py` | veraltet schnell. Besser aus der Live-Doku lesen, mit gespeichertem Stand als Ersatz |
| `gemini-live-duplex-1` für alle | spricht laut Doku nur Englisch |
| Kalender über n8n mit Google oder Cal.com | der Nutzer hat **Google** gewählt |
| Zugänge in `.env.local` | dorthin schreibt `lk` den LiveKit-Zugang und kann überschreiben. Eigene Zugänge in eine zweite Datei |

## Bauen, eine Stufe nach der anderen

| Stufe | Ergebnis | Fertig, wenn |
|---|---|---|
| 1a | ein Agent von Hand, der läuft (GPT Live, Auflegen) | Tests bestanden, ein Gespräch geführt |
| 1b | `builder/builder.py` macht daraus eine Vorlage (Jinja2), Angaben aus JSON | drei Bauarten gebaut, deren Tests bestanden |
| 2 | Werkzeuge einzeln: Ergebnis, Google Kalender, Telefon, Kundendaten, CRM | je Werkzeug Tests für Erfolg, Fehler und Zeitüberschreitung |
| 3 | Dashboard auf `localhost` | Formular im Browser angesehen, falsche Eingaben verständlich gemeldet |
| 4 | Online stellen, nur nach Rückfrage | Ablauf mit Testprojekt geprüft, Zurückrollen geht |
| 5 | automatische Prüfungen auf GitHub | laufen ohne Zugänge |

Stufe 1a zuerst. Ein Generator für einen Agenten, der noch nie gelaufen ist, vervielfacht nur Fehler.

```bash
uv sync
uv run pytest
uv run ruff format && uv run ruff check
```

## Fallen für einen Builder

- Eingaben des Nutzers nie als Vorlage auswerten: In Jinja2 nur als Werte übergeben, Python-Code nie aus Eingaben zusammensetzen.
  Besser liest ein fester `agent.py` alles aus einer JSON-Datei.
- Dashboard nur an `127.0.0.1` binden und den `Host`-Kopf prüfen, sonst kann eine fremde Webseite es bedienen.
- Vorhandene Agenten nie überschreiben.
- Vor „Start“ Guthaben und Modell prüfen, sonst bleibt der Agent stumm.

## Offene Fragen an den Nutzer

Ist A.V.I. nur für ihn oder für Kunden? Für Kunden kommen Anmeldung, getrennte Zugänge je Kunde, Kostengrenzen und Datenschutz dazu.
Das ändert Stufe 3 und 4 stark. Vor dem Dashboard klären. Stufe 1 und 2 hängen nicht davon ab.

# Entscheidungen: A.V.I. (Activi Voice Ing)

Gilt, bis der Nutzer etwas anderes sagt. Widerspricht ihm eine Aufgabe, vorher fragen.

| Datum | Entschieden | Warum | Quelle |
|---|---|---|---|
| 27.12.2026 | Eigenes Projekt, nichts mit dem Agent Builder zusammenlegen | nicht festgehalten | Nutzer |
| 27.12.2026 | Kalender ist Google, nicht Cal.com | nicht festgehalten | Nutzer |
| 27.12.2026 | Kein Code ohne Test, jedes Werkzeug ist ein eigenes Modul | nicht festgehalten | `AGENTS.md` von A.V.I. |

"""Baut mit dem Agent Builder einen Probe-Agenten ohne Zugänge. Aufruf: probe-agent.py PROGRAMM-ORDNER ART ZIEL"""

import json
import sys
from pathlib import Path

programm, art, ziel = sys.argv[1:]
sys.path.insert(0, programm)
import bauen  # noqa: E402

katalog = json.loads((Path(programm) / "katalog.json").read_text("utf-8"))
beispiel = Path(__file__).resolve().parents[2] / "voice-agent-bauen/assets/angaben-beispiel.json"
angaben = json.loads(beispiel.read_text("utf-8")) | {"art": art, "stimme": ""}
for feld in ("stt", "llm", "tts") if art == "baukasten" else (art,):
    moeglich = [m["id"] for m in bauen.auswahl(katalog, feld, angaben["sprache"])]
    wahl = next((m for m in bauen.VORSCHLAG[feld] if m in moeglich), moeglich[0])
    angaben["modell" if feld == art else feld] = wahl
print("Gebaut:", bauen.baue(angaben, {}, katalog, Path(ziel)).name)

#!/usr/bin/env python3
"""Zeigt, was am gemeinsamen Wissen zu pflegen ist. Liest nur. Ablauf: PFLEGE.md

Aufruf: uv run wissen/pflegen.py
        uv run wissen/pflegen.py --erledigt voice/avi/titel.md    legt einen Vorschlag in den Papierkorb
"""

import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

from merken import eingang, offene

HIER = Path(__file__).resolve().parent
FUELLWOERTER = {
    "nicht",
    "eine",
    "einen",
    "einer",
    "wird",
    "werden",
    "sind",
    "oder",
    "nach",
    "beim",
    "auch",
    "wenn",
    "dann",
    "durch",
    "projekt",
    "quelle",
    "warum",
}


def woerter(text: str) -> set[str]:
    return {w for w in re.findall(r"[\wäöüß]{4,}", text.lower()) if w not in FUELLWOERTER}


def aehnlich(vorschlag: str, projekt: str) -> list[str]:
    """Zeilen aus demselben Projekt, die viele Wörter mit dem Vorschlag teilen."""
    neu, treffer = woerter(vorschlag), []
    for datei in sorted((HIER / projekt).glob("*.md")):
        for nummer, zeile in enumerate(datei.read_text("utf-8").splitlines(), 1):
            alt = woerter(zeile)
            gleich = len(neu & alt)
            if gleich >= 3 and gleich / min(len(neu), len(alt)) >= 0.35:
                treffer.append(f"{datei.relative_to(HIER)}:{nummer}")
    return treffer[:3]


def erledigt(wunsch: str) -> None:
    datei = (eingang() / wunsch).resolve()
    if not datei.is_relative_to(eingang().resolve()) or datei.suffix != ".md" or not datei.is_file():
        sys.exit(f"Fehler: Diesen Vorschlag gibt es nicht: {wunsch}")
    papierkorb = Path.home() / ".Trash"
    papierkorb.mkdir(exist_ok=True)
    shutil.move(datei, papierkorb / f"{datei.stem}-{datetime.datetime.now():%Y%m%d-%H%M%S}.md")
    print(f"In den Papierkorb gelegt: {wunsch}")


def main() -> None:
    p = argparse.ArgumentParser(description="Zeigt, was am gemeinsamen Wissen zu pflegen ist.")
    p.add_argument("--erledigt", metavar="DATEI")
    a = p.parse_args()
    if a.erledigt:
        return erledigt(a.erledigt)
    liste = offene()
    print(f"## Offene Vorschläge: {len(liste)}\n")
    for datei in liste:
        text, projekt = datei.read_text("utf-8"), datei.parent.relative_to(eingang()).as_posix()
        print(f"### {datei.relative_to(eingang())}\n{text}")
        if treffer := aehnlich(text, projekt):
            print(f"Ähnlich, bitte vergleichen: {', '.join(treffer)}\n")
    lang = [d for d in sorted(HIER.rglob("*.md")) if len(d.read_text("utf-8").splitlines()) > 120]
    print("## Zu lange Dateien\n")
    print("\n".join(f"- {d.relative_to(HIER)}" for d in lang) or "keine")


if __name__ == "__main__":
    main()

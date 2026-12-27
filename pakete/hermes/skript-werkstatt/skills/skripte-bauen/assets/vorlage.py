#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Entfernt doppelte Zeilen aus einer Textdatei.   <- hier in ein bis zwei Sätzen: Was tut es?

Aufruf: vorlage.py DATEI [--wirklich]     ohne --wirklich: nur Vorschau
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path


def ohne_doppelte(zeilen: list[str]) -> list[str]:
    """Die eigentliche Arbeit steht in Funktionen ohne Dateizugriff. So lässt sie sich leicht testen."""
    return list(dict.fromkeys(zeilen))


def ersetze(datei: Path, text: str) -> None:
    """Schreibt erst daneben und tauscht dann. Bricht etwas ab, bleibt die alte Datei heil."""
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=datei.parent, delete=False) as neu:
        neu.write(text)
    os.chmod(neu.name, datei.stat().st_mode)
    os.replace(neu.name, datei)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    p.add_argument("datei", type=Path, help="Textdatei")
    p.add_argument("--wirklich", action="store_true", help="Änderung ausführen, sonst nur Vorschau")
    a = p.parse_args()
    if not a.datei.is_file():
        sys.exit(f"Fehler: Die Datei „{a.datei}“ gibt es nicht.")

    alt = a.datei.read_text("utf-8").splitlines()
    neu = ohne_doppelte(alt)
    weg = len(alt) - len(neu)
    if not weg:
        print("Nichts zu tun: keine doppelten Zeilen.")
    elif a.wirklich:
        ersetze(a.datei, "\n".join(neu) + "\n")
        print(f"Fertig: {weg} doppelte Zeilen entfernt.")
    else:
        print(f"Vorschau: {weg} doppelte Zeilen würden entfernt. Zum Ausführen --wirklich anhängen.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Zählt, welche Befehle auf diesem Mac oft getippt werden. Nur mit Erlaubnis des Nutzers starten.

Nennt nur Programm und Unterbefehl, zum Beispiel „git push“. Angaben, Namen und Adressen werden nie ausgegeben.
Aufruf: python3 verlauf.py
"""

import re
from collections import Counter
from pathlib import Path


def verlauf():
    """Zählt nur Programm und erstes Unterwort. Angaben, Namen und Adressen werden nie übernommen."""
    datei = Path.home() / ".zsh_history"
    text = datei.read_text("utf-8", "replace") if datei.is_file() else ""
    zaehler = Counter()
    for zeile in text.splitlines():
        worte = re.sub(r"^: \d+:\d+;", "", zeile).split()
        if not worte or not re.fullmatch(r"[a-z][\w.-]{1,20}", worte[0]):
            continue
        zweites = worte[1] if len(worte) > 1 and worte[0] in {"git", "docker", "npm", "pnpm", "uv", "lk", "gh", "brew", "make", "just"} else ""
        zaehler[" ".join([worte[0], zweites]) if re.fullmatch(r"[a-z][a-z:-]{1,15}", zweites) else worte[0]] += 1
    return [[b, n] for b, n in zaehler.most_common(40) if n >= 5 and b not in {"cd", "ls", "clear", "exit", "pwd", "cat"}][:25]


if __name__ == "__main__":
    print("\n".join(f"{n}×  {b}" for b, n in verlauf()) or "Kein Verlauf gefunden.")

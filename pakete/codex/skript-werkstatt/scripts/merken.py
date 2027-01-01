#!/usr/bin/env python3
"""Schlägt neues Wissen für das gemeinsame Gedächtnis vor. Gültig wird es erst, wenn der Nutzer es freigibt.

Aufruf: merken.py PROJEKT "Titel" --was "…" --warum "…" --quelle "…"
        merken.py --offen [PROJEKT]     zeigt, was schon vorgeschlagen ist
"""

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

PROJEKTE = (
    "voice/agent-builder",
    "voice/voice-v3",
    "voice/avi",
    "voice/alle",
    "skripte/skript-bibliothek",
    "skripte/audit-kit",
    "skripte/alle",
    "plugins",
)
GRENZEN = {"titel": 90, "was": 600, "warum": 400, "quelle": 200}
GEHEIM = re.compile(
    r"-----BEGIN|\bsk-[\w-]{16,}|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bAKIA[A-Z2-7]{16}\b|\bxox[abp]-[\w-]{10,}|\bAIza[\w-]{30,}"
    r"|\beyJ[\w-]{10,}\.[\w-]{10,}|(?i:(?:api_?key|secret|token|passwor[dt])\w*\s*[=:]\s*\S{8,})|://[^\s/:@]+:[^\s/@]+@"
)
PERSON = re.compile(r"[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}|(?<![\w.])(?:\+|00)\d[\d ()/-]{7,}\d")


def eingang() -> Path:
    return Path.home() / ".local/share/activi-plugins/eingang"


def name(titel: str) -> str:
    text = titel.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60]


def offene(projekt=None) -> list:
    return sorted(d for p in ([projekt] if projekt else PROJEKTE) for d in (eingang() / p).glob("*.md"))


def main() -> None:
    p = argparse.ArgumentParser(description="Schlägt Wissen vor. Gültig wird es erst mit dem Ja des Nutzers.")
    p.add_argument("projekt", nargs="?", choices=PROJEKTE, metavar="PROJEKT", help=", ".join(PROJEKTE))
    p.add_argument("titel", nargs="?", help="ein Satz")
    p.add_argument("--was", help="Was gilt oder was passiert ist")
    p.add_argument("--warum", help="Grund oder Ursache")
    p.add_argument("--quelle", help="Datei, Doku-Adresse, Test oder „Nutzer“")
    p.add_argument("--offen", action="store_true", help="offene Vorschläge zeigen")
    a = p.parse_args()
    if a.offen:
        liste = offene(a.projekt)
        for datei in liste:
            print(f"{datei.parent.relative_to(eingang())}: {datei.read_text('utf-8').splitlines()[0].lstrip('# ')}")
        print(f"{len(liste)} offene Vorschläge. Sie gelten noch nicht.")
        return
    werte = {feld: " ".join((getattr(a, feld) or "").split()) for feld in GRENZEN}
    if not a.projekt or not all(werte.values()):
        sys.exit("Fehler: Es braucht Projekt, Titel, --was, --warum und --quelle. Ohne Grund und Quelle ist es nicht prüfbar.")
    if lang := [f"{f} (höchstens {g} Zeichen)" for f, g in GRENZEN.items() if len(werte[f]) > g]:
        sys.exit(f"Fehler: Zu lang: {', '.join(lang)}. Ein Vorschlag, ein Gedanke.")
    alles = " ".join(werte.values())
    if GEHEIM.search(alles):
        sys.exit("Fehler: Das sieht nach Zugangsdaten aus. Nichts gespeichert.")
    if PERSON.search(alles):
        sys.exit("Fehler: E-Mail-Adressen und Telefonnummern gehören nicht ins Wissen. Nichts gespeichert.")
    kurz = name(werte["titel"])
    if not kurz:
        sys.exit("Fehler: Der Titel braucht Buchstaben oder Zahlen.")
    ordner = eingang() / a.projekt
    text = (
        f"# {werte['titel']}\n\n- Projekt: {a.projekt}\n- Vorgeschlagen: {datetime.date.today():%d.%m.%Y}\n"
        f"- Was: {werte['was']}\n- Warum: {werte['warum']}\n- Quelle: {werte['quelle']}\n"
    )
    try:
        ordner.mkdir(parents=True, exist_ok=True, mode=0o700)
        with os.fdopen(os.open(ordner / f"{kurz}.md", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as datei:
            datei.write(text)
    except FileExistsError:
        sys.exit("Das ist schon vorgeschlagen. Nichts geändert.")
    except OSError:
        print("NICHT PRÜFBAR: Hier darf ich nicht schreiben. Mit Freigabe außerhalb der Sandbox starten.", file=sys.stderr)
        sys.exit(3)
    print("Vorgeschlagen. Es gilt erst, wenn der Nutzer es bei der nächsten Pflege freigibt.")


if __name__ == "__main__":
    main()

#!/usr/bin/env -S uv run --quiet --no-config --script
# /// script
# requires-python = ">=3.12"
# ///
"""Audit-Kit Check: prüft vorhandene Skripte auf Fehler, Zugangsdaten und gefährliche Befehle.

Liest nur. Startet kein geprüftes Skript und schreibt nichts in den geprüften Ordner.
Aufruf: uv run --no-config --script check.py ORDNER_ODER_DATEI [--ausgabe ORDNER] [--streng]
"""

import argparse
import ast
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings
from collections import Counter
from pathlib import Path

if sys.version_info < (3, 12):  # noqa: UP036  gilt für den Start ohne uv
    sys.exit("Fehler: Das braucht Python 3.12 oder neuer. Bitte mit „uv run --no-config --script“ starten.")

ENDUNGEN = {
    ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".command": "Shell", ".py": "Python", ".js": "JavaScript",
    ".mjs": "JavaScript", ".cjs": "JavaScript", ".ts": "TypeScript", ".rb": "Ruby", ".pl": "Perl", ".php": "PHP",
    ".applescript": "AppleScript", ".ps1": "PowerShell",
}  # fmt: skip
SHEBANG = (("python", "Python"), ("node", "JavaScript"), ("bun", "TypeScript"), ("ruby", "Ruby"), ("perl", "Perl"),
           ("osascript", "AppleScript"), ("pwsh", "PowerShell"), ("sh", "Shell"))  # fmt: skip
UEBERSPRINGEN = {
    "node_modules", ".git", ".venv", "venv", "env", "__pycache__", "dist", "build", "vendor", "site-packages", ".next", ".cache",
    "target", "Pods", ".tox", ".mypy_cache", ".ruff_cache", ".pytest_cache", "DerivedData", ".build",
}  # fmt: skip
MAX_BYTES, MAX_SKRIPTE = 2_000_000, 3000
STUFEN = ("rot", "gelb", "hinweis")

# (Stufe, Regel, Sprachen, Muster, was passiert, was besser ist)
ALLE = ("Shell", "Python", "JavaScript", "TypeScript", "Ruby", "Perl", "PHP", "AppleScript", "PowerShell")
MUSTER = [
    ("rot", "internet-code", ALLE, r"\b(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b|\b(ba|z)?sh\s+<\(\s*(curl|wget)\b",
     "Lädt Code aus dem Internet und startet ihn sofort.", "Erst in eine Datei laden, Prüfsumme vergleichen, ansehen, dann starten."),
    ("rot", "loescht-alles", ("Shell",), r"\brm\s+(-\w+\s+)+[\"']?(/|~/?|\$HOME/?|\$\{HOME\}/?)[\"']?(\s|$|\*)",
     "Löscht den ganzen Home-Ordner oder das ganze Laufwerk.", "Nur feste Unterordner löschen und vorher anzeigen, was wegkommt."),
    ("rot", "loescht-ungeschuetzt", ("Shell",), r"\brm\s+-\w*[rR]\w*\s+([^\n\"']*\s)?\$",
     "Löscht einen Ordner aus einer Variable ohne Anführungszeichen. Ist sie leer oder enthält Leerzeichen, trifft es das Falsche.",
     "So schreiben: rm -rf -- \"${ordner:?}/tmp\""),
    ("rot", "laufwerk", ALLE, r"\bmkfs|\bdd\s[^\n]*\bof=/dev/|diskutil\s+(erase|partition|apfs\s+delete)",
     "Schreibt direkt auf ein Laufwerk oder löscht es.", "Name, Größe und Inhalt anzeigen und nachfragen."),
    ("rot", "datenbank-loeschen", ALLE, r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE)\b",
     "Löscht Tabellen einer Datenbank.", "Vorher sichern, Anzahl anzeigen, nachfragen."),
    ("gelb", "alle-zeilen-loeschen", ALLE, r"\bDELETE\s+FROM\s+\w+\s*[;\"']",
     "Löscht alle Zeilen einer Tabelle.", "Mit WHERE eingrenzen oder vorher die Anzahl anzeigen."),
    ("rot", "git-verwerfen", ALLE, r"git\s+(reset\s+--hard|clean\s+-\w*f|push\s[^\n]*(--force(?!-with-lease)|\s-f\b))",
     "Verwirft Änderungen oder überschreibt den Stand auf GitHub.", "Vorher `git status` prüfen; statt --force: --force-with-lease."),
    ("rot", "server-loeschen", ALLE, r"\b(docker|podman)\b[^\n]*\bprune\b[^\n]*(-a|--all|--volumes)|kubectl\s+delete|terraform\s+destroy",
     "Löscht Container, Daten oder Server.", "Genau benennen, was weg soll, und nachfragen."),
    ("rot", "jeder-darf", ALLE, r"\bchmod\s+(-R\s+)?0?777\b", "Jeder darf die Datei lesen und ändern.", "chmod 700 oder 755."),
    ("gelb", "loescht", ALLE, r"\brm\s+-\w*[rR]|\bfind\b[^\n]*-delete|shutil\.rmtree\(|\brmSync\(|fs(\.promises)?\.rm\(",
     "Löscht Ordner ohne Papierkorb.", "Vorschau als Standard, erst mit --wirklich löschen; oder in den Papierkorb legen."),
    ("gelb", "admin", ALLE, r"\bsudo\b|with administrator privileges", "Braucht Admin-Rechte.",
     "Nur den einen nötigen Befehl als Admin starten und vorher erklären."),
    ("gelb", "eval", ("Shell", "JavaScript", "PHP", "Ruby"), r"(?<![\w.-])eval[\s(]+[\"'`]?.*[$a-zA-Z]",
     "Führt Text als Code aus. Falscher Inhalt wird zum Befehl.", "Werte in Variablen oder Listen übergeben."),
    ("gelb", "fester-pfad", ALLE, r"/Users/(?!Shared\b)[\w.-]+/|/home/[\w.-]+/", "Fester Ordner einer bestimmten Person.",
     "$HOME nehmen oder den Ort als Angabe übergeben."),
    ("gelb", "ungeprueftes-zertifikat", ALLE, r"\bcurl\b[^\n]*\s(-k|--insecure)\b|verify\s*=\s*False|rejectUnauthorized:\s*false",
     "Prüft nicht, ob die Gegenstelle echt ist.", "Prüfung anlassen."),
    ("hinweis", "keine-zeitgrenze", ("Shell",), r"\bcurl\b(?![^\n]*(\s-\w*m\s|--max-time|--connect-timeout))",
     "Wartet ohne Ende, wenn der Server nicht antwortet.", "curl mit --max-time 30 starten."),
]  # fmt: skip
MUSTER = [(s, r, a, re.compile(m, re.I), w, b) for s, r, a, m, w, b in MUSTER]

RUFF = "E9,E722,F,B006,B904,S102,S105,S106,S110,S113,S301,S306,S307,S501,S506,S602,S605,S608"
RUFF_ROT = {"S102", "S307", "S602", "S605"}
RUFF_WAS = {
    "F401": ("hinweis", "Lädt etwas, das nie benutzt wird."), "F841": ("hinweis", "Merkt sich einen Wert, der nie benutzt wird."),
    "F821": ("rot", "Benutzt einen Namen, den es nicht gibt. Das Skript bricht dort ab."),
    "E722": ("gelb", "Fängt jeden Fehler ab, auch Strg+C."), "S110": ("gelb", "Verschluckt Fehler, ohne sie zu melden."),
    "S113": ("gelb", "Wartet ohne Ende, wenn der Server nicht antwortet."), "S602": ("rot", "Startet Befehle über die Shell (shell=True)."),
    "S105": ("gelb", "Sieht nach einem festen Passwort aus."), "S106": ("gelb", "Sieht nach einem festen Passwort aus."),
}  # fmt: skip
SHELLCHECK_WAS = {
    2086: "Variable ohne Anführungszeichen. Bei Leerzeichen im Namen geht es schief.",
    2046: "Ergebnis eines Befehls ohne Anführungszeichen. Bei Leerzeichen geht es schief.",
    2164: "Klappt der Ordnerwechsel (cd) nicht, läuft das Skript im falschen Ordner weiter.",
    2115: "Ist die Variable leer, löscht das Skript ganz oben im Laufwerk.",
    2155: "Ein Fehler in diesem Befehl bleibt unbemerkt.",
    2034: "Merkt sich einen Wert, der nie benutzt wird.",
    2154: "Benutzt eine Variable, die nirgends gesetzt wird.",
    2162: "read ohne -r verändert Eingaben mit Backslash.",
    2012: "Liest Dateinamen aus ls. Bei Leerzeichen geht es schief.",
    2045: "Liest Dateinamen aus ls. Bei Leerzeichen geht es schief.",
    2181: "Prüft den Fehlercode umständlich über $?.",
}
GEHEIM = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY|\bsk-[\w-]{20,}|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bAKIA[A-Z2-7]{16}\b|\bxox[abp]-[\w-]{20,}"
    r"|\bAIza[\w-]{30,}|(?i:(?:api_?key|secret|token|passwor[dt])\w*\s*[=:]\s*[\"'][^\s\"'$<{]{12,}[\"'])"
)


def sauber(text: object, laenge: int = 220) -> str:
    """Text aus fremden Dateien für den Bericht: einzeilig, ohne Zugangsdaten und ohne Markdown-Wirkung."""
    text = GEHEIM.sub("[geschwärzt]", " ".join(str(text).split()))
    return re.sub(r"([|`<>\[\]*])", r"\\\1", "".join(c for c in text if c.isprintable()))[:laenge]


def sprache(datei: Path) -> str:
    if datei.name.endswith((".min.js", ".d.ts")):
        return ""
    art = ENDUNGEN.get(datei.suffix.lower(), "")
    if datei.suffix and not art:
        return ""
    try:
        kopf = kopfzeile(datei)
    except OSError:
        return ""
    # Die erste Zeile zählt mehr als die Endung: Es gibt Python-Skripte, die auf .sh enden.
    return next((a for wort, a in SHEBANG if wort in kopf), art) if kopf.startswith("#!") else art


def finde(ziel: Path) -> tuple[list[tuple[Path, str]], list[str]]:
    """Alle Skripte unter dem Ziel. Verweise (Symlinks) werden nicht verfolgt."""
    if ziel.is_file():
        art = sprache(ziel)
        return ([(ziel, art)] if art else []), ([] if art else [f"{ziel.name}: kein erkanntes Skript"])
    gefunden, ausgelassen = [], []
    for ordner, unter, dateien in os.walk(ziel):
        unter[:] = sorted(d for d in unter if d not in UEBERSPRINGEN and not d.endswith(".app"))
        for name in sorted(dateien):
            datei = Path(ordner, name)
            if datei.is_symlink() or not datei.is_file() or not (art := sprache(datei)):
                continue
            if datei.stat().st_size > MAX_BYTES:
                ausgelassen.append(f"{datei.relative_to(ziel)}: größer als 2 MB")
            elif len(gefunden) >= MAX_SKRIPTE:
                return gefunden, [*ausgelassen, f"Mehr als {MAX_SKRIPTE} Skripte. Bitte Unterordner einzeln prüfen."]
            else:
                gefunden.append((datei, art))
    return gefunden, ausgelassen


def lauf(befehl: list[str], cwd: str, zeit: int = 120, eingabe: str | None = None) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(befehl, capture_output=True, text=True, errors="replace", timeout=zeit, cwd=cwd,
                              input=eingabe, stdin=None if eingabe is not None else subprocess.DEVNULL)  # fmt: skip
    except (OSError, subprocess.TimeoutExpired):
        return None


def schreibweise(datei: Path, art: str, text: str, cwd: str) -> tuple[int, str] | None:
    """Prüft nur die Schreibweise. Kein Programm führt die Datei dabei aus."""
    if art == "Python":
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as e:
            return getattr(e, "lineno", None) or 0, getattr(e, "msg", None) or type(e).__name__
        return None
    if art == "Shell":
        zsh = datei.suffix == ".zsh" or "zsh" in text.split("\n", 1)[0]
        befehl = ["zsh", "-f", "-n", str(datei)] if zsh else ["bash", "--norc", "-n", str(datei)]
    elif art == "JavaScript" and shutil.which("node"):
        befehl = ["node", "--check", str(datei)]
    else:
        return None
    fertig = lauf(befehl, cwd, 20)
    if not fertig or not fertig.returncode:
        return None
    meldung = fertig.stderr.replace(str(datei), datei.name)
    zeile = re.search(r"(?:line |:)(\d+)", meldung)
    grund = re.search(r"SyntaxError: .*", meldung)
    return int(zeile[1]) if zeile else 0, grund[0] if grund else (meldung.strip().splitlines() or ["Schreibfehler"])[0]


def ohne_kommentar(zeile: str, art: str) -> str:
    zeichen = "//" if art in ("JavaScript", "TypeScript", "PHP") else "--" if art == "AppleScript" else "#"
    return "" if zeile.lstrip().startswith(zeichen) else zeile


NUR_TEXT = re.compile(r"\s*(echo|printf|log\w*|info|warn\w*|die|fail|assert\w*)\b", re.I)


def shell_ohne_text(text: str) -> str:
    """Nimmt Ausgabetexte heraus, damit „echo 'rm -rf …'“ nicht als Löschen gilt. Die Zeilennummern bleiben gleich."""

    def leer(m: re.Match) -> str:
        return m[1] + "\n" * m[0][len(m[1]) :].count("\n")

    text = re.sub(r"(^[^\n#]*\bcat\b[^\n|]*<<-?\s*['\"]?(\w+)['\"]?[^\n|]*\n)[\s\S]*?^\s*\2[ \t]*$", leer, text, flags=re.M)
    zeilen = []
    for zeile in text.split("\n"):
        if NUR_TEXT.match(zeile) or re.fullmatch(r"\s*(\"[^\"]*\"|'[^']*')\s*\\?\s*", zeile):
            zeile = re.sub(r"\"(?:[^\"$`]|\$(?!\())*\"|'[^']*'", "''", zeile)
        zeilen.append(zeile)
    return "\n".join(zeilen)


def eigene_regeln(datei: Path, art: str, text: str):
    zeilen = text.splitlines()
    for nummer, zeile in enumerate((shell_ohne_text(text) if art == "Shell" else text).splitlines(), 1):
        code = ohne_kommentar(zeile, art)[:2000]
        if not code.strip():
            continue
        for stufe, regel, sprachen, muster, was, besser in MUSTER:
            if art in sprachen and muster.search(code):
                yield stufe, regel, nummer, was, besser
    startbar = art == "Shell" or text.startswith("#!") or "__main__" in text
    if not startbar:
        return
    if art == "Shell":
        if not text.startswith("#!"):
            yield "gelb", "kein-shebang", 1, "Die erste Zeile sagt nicht, welche Shell gemeint ist.", "Mit #!/bin/bash beginnen."
        if len(zeilen) > 5 and not re.search(r"^\s*set\s+-\w*e|^\s*set\s+-o\s+errexit|setopt\s+.*err_?exit", text, re.M | re.I):
            yield "gelb", "laeuft-weiter", 1, "Läuft nach einem Fehler einfach weiter.", "Am Anfang: set -euo pipefail"
    kopf = "\n".join(zeilen[:8])
    if not re.search(r"^\s*(#(?!!)|//|\"\"\"|'''|/\*|--)\s*\S|^\s*[\"']{3}", kopf, re.M):
        yield "hinweis", "keine-beschreibung", 1, "Oben steht nicht, was das Skript tut.", "Ein bis zwei Sätze als Kommentar an den Anfang."


def shellcheck(skripte: list[tuple[Path, str]], kaputt: set[Path], cwd: str):
    dateien = [str(d) for d, art in skripte if art == "Shell" and d.suffix != ".zsh" and "zsh" not in kopfzeile(d)]
    for i in range(0, len(dateien), 100):
        fertig = lauf(["shellcheck", "--norc", "--format=json", "--severity=info", "--", *dateien[i : i + 100]], cwd)
        for f in _json(fertig):
            if f["code"] in (1072, 1073, 1090, 1091, 1110, 1111, 1112, 2148) or (f["code"] < 2000 and Path(f["file"]) in kaputt):
                continue  # steht schon woanders, oder es sind nur deutsche Anführungszeichen in einem Text
            stufe = "gelb" if f["code"] == 1087 else {"error": "rot", "warning": "gelb"}.get(f["level"], "hinweis")
            link = f"Erklärung: https://www.shellcheck.net/wiki/SC{f['code']}"
            yield Path(f["file"]), (stufe, f"SC{f['code']}", f["line"], SHELLCHECK_WAS.get(f["code"], f["message"]), link)


def ruff(skripte: list[tuple[Path, str]], kaputt: set[Path], cwd: str):
    dateien = [str(d) for d, art in skripte if art == "Python" and d not in kaputt]
    for i in range(0, len(dateien), 200):
        fertig = lauf(["ruff", "check", "--isolated", "--no-cache", "--quiet", "--ignore-noqa", "--select", RUFF,
                       "--output-format=json", "--exit-zero", "--", *dateien[i : i + 200]], cwd)  # fmt: skip
        for f in _json(fertig):
            regel = f.get("code") or "Schreibweise"
            if regel == "invalid-syntax":
                continue
            stufe, was = RUFF_WAS.get(regel, ("rot" if regel in RUFF_ROT else "gelb", f["message"]))
            yield Path(f["filename"]), (stufe, regel, f["location"]["row"], was, f"Erklärung: https://docs.astral.sh/ruff/rules/{regel}")


def zugangsdaten(skripte: list[tuple[Path, str]], basis: Path, cwd: str):
    """gitleaks prüft Kopien in einem privaten Ordner: So wirken keine Ausnahmen aus dem geprüften Ordner."""
    besser = "Aus der Datei nehmen, beim Anbieter erneuern und aus dem Schlüsselbund oder einer .env-Datei lesen."
    kopien = Path(cwd, "kopien")
    for datei, _ in skripte:
        kopie = kopien / datei.relative_to(basis)
        kopie.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(datei, kopie)
    bericht = Path(cwd, "gitleaks.json")
    fertig = lauf(["gitleaks", "dir", "--no-banner", "--redact=100", "--exit-code=0", "--ignore-gitleaks-allow", "--report-format=json",
                   f"--report-path={bericht}", str(kopien)], cwd, 300)  # fmt: skip
    if not fertig or fertig.returncode or not bericht.exists():
        raise RuntimeError("gitleaks ist fehlgeschlagen")
    for f in json.loads(bericht.read_text() or "[]"):
        ort = basis / Path(f["File"]).resolve().relative_to(kopien.resolve())
        bis = f" bis Zeile {f['EndLine']}" if f["EndLine"] > f["StartLine"] else ""
        yield ort, ("rot", "zugangsdaten", f["StartLine"], f"Mögliche Zugangsdaten im Skript{bis} ({f['RuleID']}).", besser)


def zugangsdaten_einfach(text: str):
    zeilen = text.splitlines()
    for nummer, zeile in enumerate(zeilen, 1):
        if GEHEIM.search(zeile[:4000]):
            ende = next((n for n, z in enumerate(zeilen[nummer - 1 :], nummer) if "-----END" in z), nummer) if "-----BEGIN" in zeile else nummer
            bis = f" bis Zeile {ende}" if ende > nummer else ""
            yield "rot", "zugangsdaten", nummer, f"Mögliche Zugangsdaten im Skript{bis}.", "Aus der Datei nehmen und beim Anbieter erneuern."


def kopfzeile(datei: Path) -> str:
    with datei.open("rb") as f:
        return f.readline(200).decode("utf-8", "replace")


def _json(fertig) -> list[dict]:
    try:
        return json.loads(fertig.stdout) if fertig else []
    except json.JSONDecodeError:
        return []


def pruefe(ziel: Path) -> dict:
    basis = ziel if ziel.is_dir() else ziel.parent
    skripte, ausgelassen = finde(ziel)
    befunde: dict[Path, set[tuple]] = {datei: set() for datei, _ in skripte}
    ungeprueft, kaputt = [], set()
    with tempfile.TemporaryDirectory() as cwd:
        for datei, art in skripte:
            text = datei.read_text("utf-8", "replace")
            if fehler := schreibweise(datei, art, text, cwd):
                kaputt.add(datei)
                befunde[datei].add(("rot", "schreibfehler", fehler[0], f"Startet nicht oder bricht ab: {fehler[1]}", "Diese Stelle zuerst beheben."))
            befunde[datei] |= set(eigene_regeln(datei, art, text))
        for name, arbeit in (
            ("shellcheck", lambda: shellcheck(skripte, kaputt, cwd)),
            ("ruff", lambda: ruff(skripte, kaputt, cwd)),
            ("gitleaks", lambda: zugangsdaten(skripte, basis, cwd)),
        ):
            try:
                if not shutil.which(name):
                    raise RuntimeError(f"{name} ist nicht installiert (brew install {name})")
                for datei, befund in arbeit():
                    befunde[datei].add(befund)
            except (RuntimeError, OSError, KeyError, ValueError) as e:
                ungeprueft.append(sauber(e))
                if name == "gitleaks":
                    for datei, _ in skripte:
                        befunde[datei] |= set(zugangsdaten_einfach(datei.read_text("utf-8", "replace")))
    if nicht := Counter(art for _, art in skripte if art not in ("Shell", "Python", "JavaScript")):
        ungeprueft.append("Schreibweise nicht geprüft bei: " + ", ".join(f"{art} ({n})" for art, n in nicht.items()))
    ergebnis = []
    for datei, art in skripte:
        liste = sorted(befunde[datei], key=lambda b: (STUFEN.index(b[0]), b[2], b[1]))
        ampel = "rot" if any(b[0] == "rot" for b in liste) else "gelb" if any(b[0] == "gelb" for b in liste) else "gruen"
        ergebnis.append({
            "datei": str(datei.relative_to(basis)), "sprache": art, "ampel": ampel,
            "befunde": [{"stufe": s, "regel": r, "zeile": z, "was": sauber(w), "besser": b} for s, r, z, w, b in liste],
        })  # fmt: skip
    ergebnis.sort(key=lambda s: (("rot", "gelb", "gruen").index(s["ampel"]), -len(s["befunde"]), s["datei"]))
    return {"ziel": str(ziel), "zeit": datetime.datetime.now().isoformat(timespec="seconds"), "skripte": ergebnis,
            "ungeprueft": ungeprueft, "ausgelassen": [sauber(a) for a in ausgelassen]}  # fmt: skip


def bericht(e: dict) -> str:
    zahl = Counter(s["ampel"] for s in e["skripte"])
    aus = [
        f"# Audit-Kit Check: {sauber(Path(e['ziel']).name)}", "",
        f"Geprüft am {e['zeit'].replace('T', ' um ')}. Nur gelesen, nichts gestartet, nichts geändert.", "",
        "## Ergebnis", "", "| Ampel | Skripte | Bedeutung |", "|---|---|---|",
        f"| 🔴 Rot | {zahl['rot']} | Zuerst ansehen: kaputt, Zugangsdaten oder gefährlicher Befehl |",
        f"| 🟡 Gelb | {zahl['gelb']} | Läuft vermutlich, sollte aber verbessert werden |",
        f"| 🟢 Grün | {zahl['gruen']} | Nichts gefunden. Das ist keine Garantie |", "",
    ]  # fmt: skip
    rot = [(s, b) for s in e["skripte"] for b in s["befunde"] if b["stufe"] == "rot"]
    if rot:
        aus += ["## Zuerst beheben", "", "| Skript | Zeile | Was ist los | Besser so |", "|---|---|---|---|"]
        aus += [f"| {sauber(s['datei'])} | {b['zeile'] or '–'} | {b['was']} | {b['besser']} |" for s, b in rot[:40]]
        aus += [f"\nWeitere {len(rot) - 40} rote Befunde stehen in `befunde.json`."] if len(rot) > 40 else []
        aus.append("")
    if gelb := [s for s in e["skripte"] if any(b["stufe"] == "gelb" for b in s["befunde"])]:
        aus += ["## Verbessern", ""]
        for s in gelb[:60]:
            aus.append(f"**{sauber(s['datei'])}**\n")
            gruppen: dict[tuple, list[int]] = {}
            for b in s["befunde"]:
                if b["stufe"] == "gelb":
                    gruppen.setdefault((b["was"], b["besser"]), []).append(b["zeile"])
            for (was, besser), zeilen in list(gruppen.items())[:10]:
                aus.append(f"- Zeile {', '.join(map(str, zeilen[:5]))}{' …' if len(zeilen) > 5 else ''}: {was} {besser}")
            aus.append("")
        aus += [f"Weitere {len(gelb) - 60} Skripte stehen in `befunde.json`.", ""] if len(gelb) > 60 else []
    if hinweise := Counter(b["regel"] for s in e["skripte"] for b in s["befunde"] if b["stufe"] == "hinweis"):
        aus += ["## Kleinigkeiten", "", ", ".join(f"{r} ({n}×)" for r, n in hinweise.most_common(12)) + ". Einzelheiten in `befunde.json`.", ""]
    aus += ["## Nicht geprüft", "", *(f"- {u}" for u in [*e["ungeprueft"], *e["ausgelassen"][:20]])]
    aus += ["- Ob ein Skript inhaltlich das Richtige tut. Dafür muss es jemand lesen."]
    return "\n".join(aus) + "\n"


def ausgabe_ordner(ziel: Path | None, wunsch: str | None, name: str) -> Path:
    """Ort für den Bericht. Ist ~/Audit-Berichte gesperrt (Sandbox), nimmt es den Ordner für vorübergehende Dateien und sagt das."""
    name = f"{name}-{datetime.datetime.now():%Y%m%d-%H%M%S}"
    if wunsch:
        orte = [Path(wunsch).expanduser().resolve()]
    else:
        orte = [Path.home() / "Audit-Berichte" / name]
        try:
            orte.append(Path(tempfile.gettempdir()) / "Audit-Berichte" / name)
        except FileNotFoundError:
            pass  # Nur-Lesen-Modus: Es gibt gar keinen beschreibbaren Ort
    for nummer, ordner in enumerate(orte):
        if ziel and ziel.is_dir() and ordner.resolve().is_relative_to(ziel):
            sys.exit("Fehler: Der Bericht darf nicht in den geprüften Ordner. Bitte --ausgabe anders wählen.")
        try:
            ordner.mkdir(parents=True, exist_ok=True, mode=0o700)
            probe = ordner / ".probe"
            probe.touch()
            probe.unlink()
        except OSError:
            continue
        if nummer:
            print(f"Achtung: ~/Audit-Berichte ist hier gesperrt. Der Bericht liegt nur vorübergehend in {ordner}")
        return ordner
    print("NICHT PRÜFBAR: Der Bericht lässt sich hier nirgends speichern. Mit Freigabe starten oder --ausgabe ORDNER angeben.", file=sys.stderr)
    sys.exit(3)


def main() -> None:
    p = argparse.ArgumentParser(description="Prüft Skripte auf Fehler, Zugangsdaten und gefährliche Befehle. Liest nur.")
    p.add_argument("ziel", help="Ordner oder einzelnes Skript")
    p.add_argument("--ausgabe", help="Ordner für den Bericht (sonst ~/Audit-Berichte/…)")
    p.add_argument("--streng", action="store_true", help="Endet mit Fehlercode 1, wenn etwas rot ist")
    a = p.parse_args()
    ziel = Path(a.ziel).expanduser().resolve()
    if not ziel.exists():
        sys.exit(f"Fehler: {ziel} gibt es nicht.")
    if not finde(ziel)[0]:
        sys.exit("Keine Skripte gefunden. Für Ordner ohne Skripte ist das Audit-Kit Architekt da.")
    ordner = ausgabe_ordner(ziel, a.ausgabe, f"{ziel.stem or 'mac'}-check")
    ergebnis = pruefe(ziel)
    (ordner / "befunde.json").write_text(json.dumps(ergebnis, indent=2, ensure_ascii=False) + "\n", "utf-8")
    (ordner / "bericht.md").write_text(bericht(ergebnis), "utf-8")
    zahl = Counter(s["ampel"] for s in ergebnis["skripte"])
    print(f"{len(ergebnis['skripte'])} Skripte: {zahl['rot']} rot, {zahl['gelb']} gelb, {zahl['gruen']} grün")
    for u in ergebnis["ungeprueft"]:
        print(f"Achtung: {u}")
    print(f"Bericht: {ordner / 'bericht.md'}")
    sys.exit(1 if a.streng and zahl["rot"] else 0)


if __name__ == "__main__":
    main()

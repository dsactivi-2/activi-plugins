#!/usr/bin/env -S uv run --quiet --no-config --script
# /// script
# requires-python = ">=3.12"
# ///
"""Audit-Kit Architekt: sammelt Fakten über einen Projektordner oder ein Programm als Grundlage für Skript-Vorschläge.

Liest nur. Startet nichts aus dem Ordner, öffnet keine .env-Dateien und schreibt nichts hinein.

Aufruf:
  uv run --no-config --script analyse.py ORDNER
  uv run --no-config --script analyse.py --programm "/Applications/Notes.app"
  uv run --no-config --script analyse.py --programm lk
Zusatz: --ausgabe ORDNER
"""

import argparse
import datetime
import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

if sys.version_info < (3, 12):  # noqa: UP036  gilt für den Start ohne uv
    sys.exit("Fehler: Das braucht Python 3.12 oder neuer. Bitte mit „uv run --no-config --script“ starten.")

import tomllib  # noqa: E402  gibt es erst ab Python 3.11

UEBERSPRINGEN = {
    "node_modules", ".git", ".venv", "venv", "__pycache__", "dist", "build", "vendor", "site-packages", ".next", ".cache", "target",
    "Pods", ".tox", ".mypy_cache", ".ruff_cache", ".pytest_cache", "DerivedData", ".build",
}  # fmt: skip
SKRIPTE = {".sh", ".bash", ".zsh", ".command", ".py", ".js", ".mjs", ".ts", ".rb", ".pl", ".applescript", ".ps1"}
MUELL = re.compile(r"(\.(tmp|bak|old|orig|log)|~|[ _-](kopie|copy|alt|old|backup)( ?\d+)?(\.\w+)?| \(\d+\)\.\w+|\.DS_Store)$", re.I)
GEHEIM_DATEI = re.compile(r"^\.env(\..+)?$|\.(pem|p12|key)$|^id_(rsa|ed25519)$|credentials.*\.json$", re.I)
MUSTER_DATEI = re.compile(r"\.(example|sample|template|muster)$", re.I)
GEHEIM = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY|\bsk-[\w-]{20,}|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}|\bAKIA[A-Z2-7]{16}\b|\bxox[abp]-[\w-]{20,}"
    r"|\bAIza[\w-]{30,}|://[^\s/:@]+:[^\s/@]+@|(?i:(?:key|secret|token|passwor[dt])\w*\s*[=:]\s*\S{8,})|(?i:bearer\s+\S{8,})"
)
MAX_DATEIEN = 60_000


def sauber(text: object, laenge: int = 160) -> str:
    """Text aus fremden Dateien: einzeilig, ohne Zugangsdaten und ohne Markdown-Wirkung."""
    text = GEHEIM.sub("[geschwärzt]", " ".join(str(text).split()))
    return re.sub(r"([|`<>\[\]*])", r"\\\1", "".join(c for c in text if c.isprintable()))[:laenge]


def groesse(b: int) -> str:
    return f"{b / 1e9:.1f} GB" if b >= 1e9 else f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.0f} KB"


def lies(datei: Path, grenze: int = 400_000) -> str:
    try:
        if datei.is_symlink() or not datei.is_file():
            return ""
        with datei.open("rb") as f:
            return f.read(grenze).decode("utf-8", "replace")
    except OSError:
        return ""


def git(ordner: Path, *teile: str) -> str:
    """Nur Befehle, die keine Programme aus der Git-Einstellung des Ordners starten. Deshalb auch kein `git status`."""
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1"}
    aus = ["-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "log.showSignature=false", "-c", "core.pager=cat"]
    try:
        fertig = subprocess.run(["git", *aus, "-C", str(ordner), "--no-pager", *teile], capture_output=True, text=True, errors="replace",
                                timeout=30, env=env, stdin=subprocess.DEVNULL)  # fmt: skip
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return fertig.stdout if fertig.returncode == 0 else ""


def dateien(ordner: Path) -> tuple[list[tuple[Path, os.stat_result]], bool]:
    liste = []
    for wo, unter, namen in os.walk(ordner):
        unter[:] = sorted(d for d in unter if d not in UEBERSPRINGEN and not d.endswith(".app"))
        for name in namen:
            datei = Path(wo, name)
            try:
                stand = datei.lstat()
            except OSError:
                continue
            if datei.is_symlink() or not datei.is_file():
                continue
            if len(liste) >= MAX_DATEIEN:
                return liste, True
            liste.append((datei, stand))
    return liste, False


def fertige_befehle(ordner: Path, alle: list[Path]) -> list[dict]:
    """Befehle, die das Projekt schon kennt."""
    gefunden = []
    for datei in alle:
        if len(datei.relative_to(ordner).parts) > 3:
            continue
        ort = str(datei.relative_to(ordner))
        try:
            if datei.name == "package.json":
                skripte = json.loads(lies(datei) or "{}").get("scripts") or {}
                gefunden += [{"ort": ort, "name": n, "befehl": sauber(b)} for n, b in list(skripte.items())[:25]]
            elif datei.name == "pyproject.toml":
                skripte = tomllib.loads(lies(datei)).get("project", {}).get("scripts") or {}
                gefunden += [{"ort": ort, "name": n, "befehl": sauber(b)} for n, b in list(skripte.items())[:25]]
            elif datei.name in ("Makefile", "makefile", "justfile", "Justfile"):
                ziele = re.findall(r"^([\w][\w.-]*)[^:=\n]*:(?!=)", lies(datei), re.M)
                gefunden += [{"ort": ort, "name": z, "befehl": ""} for z in dict.fromkeys(ziele)][:25]
        except (ValueError, AttributeError, TypeError):
            continue
    return gefunden


def handarbeit(ordner: Path, texte: list[Path]) -> list[dict]:
    """Befehle und nummerierte Schritte in Anleitungen: Was dort steht, macht jemand von Hand."""
    gefunden = []
    for datei in texte[:80]:
        text, ort = lies(datei), str(datei.relative_to(ordner))
        for block in re.finditer(r"```(?:bash|sh|zsh|shell|console)\n(.{1,3000}?)```", text, re.S):
            befehle = [z.strip().lstrip("$ ") for z in block[1].splitlines() if z.strip() and not z.strip().startswith("#")]
            if len(befehle) >= 2:
                gefunden.append({"ort": ort, "art": "Befehle nacheinander", "schritte": [sauber(b, 120) for b in befehle[:8]]})
        for liste in re.finditer(r"(?:^ {0,3}\d{1,2}[.)] .+\n(?:(?! {0,3}\d{1,2}[.)] ).+\n)*){3,}", text + "\n", re.M):
            schritte = re.findall(r"^ {0,3}\d{1,2}[.)] (.+)$", liste[0], re.M)
            gefunden.append({"ort": ort, "art": "Anleitung in Schritten", "schritte": [sauber(s, 120) for s in schritte[:8]]})
    return gefunden[:25]


def doppelte(liste: list[tuple[Path, os.stat_result]], ordner: Path) -> list[list[str]]:
    nach_groesse: dict[int, list[Path]] = {}
    for datei, stand in liste:
        if 10_000 <= stand.st_size <= 200_000_000:
            nach_groesse.setdefault(stand.st_size, []).append(datei)
    gruppen: dict[str, list[str]] = {}
    for gleich in [g for g in nach_groesse.values() if len(g) > 1][:300]:
        for datei in gleich[:20]:
            try:
                with datei.open("rb") as f:
                    summe = hashlib.file_digest(f, "sha256").hexdigest()
            except OSError:
                continue
            gruppen.setdefault(summe, []).append(str(datei.relative_to(ordner)))
    return [g for g in gruppen.values() if len(g) > 1][:20]


def ordner_fakten(ordner: Path) -> dict:
    liste, gekuerzt = dateien(ordner)
    alle = [d for d, _ in liste]
    if not alle:
        sys.exit("Der Ordner ist leer oder nicht lesbar.")
    namen = {d.name.lower() for d in alle}
    oben = {d.name for d in ordner.iterdir()} if ordner.is_dir() else set()
    monat = time.time() - 30 * 86400
    geheim = [d for d in alle if GEHEIM_DATEI.search(d.name) and not MUSTER_DATEI.search(d.name)]
    texte = [d for d in alle if d.suffix.lower() in (".md", ".txt", ".rst") and len(d.relative_to(ordner).parts) <= 4]
    todo = Counter()
    for d in alle:
        if d.suffix.lower() in SKRIPTE | {".md", ".swift", ".tsx", ".jsx", ".go", ".rs"} and (
            n := len(re.findall(r"\b(?:TODO|FIXME|HACK)\b", lies(d)))
        ):
            todo[str(d.relative_to(ordner))] = n
    fakten = {
        "art": "ordner", "ziel": str(ordner), "gekuerzt": gekuerzt, "dateien": len(alle), "groesse": groesse(sum(s.st_size for _, s in liste)),
        "typen": Counter(d.suffix.lower() or "(ohne Endung)" for d in alle).most_common(12),
        "kuerzlich": sum(s.st_mtime > monat for _, s in liste),
        "groesste": [[str(d.relative_to(ordner)), groesse(s.st_size)] for d, s in sorted(liste, key=lambda x: -x[1].st_size)[:6]],
        "befehle": fertige_befehle(ordner, alle),
        "skripte": sorted(str(d.relative_to(ordner)) for d in alle if d.suffix.lower() in {".sh", ".command", ".zsh", ".bash", ".applescript"}),
        "handarbeit": handarbeit(ordner, sorted(texte, key=lambda d: (len(d.parts), d.name))),
        "todo": todo.most_common(8), "muell": [str(d.relative_to(ordner)) for d in alle if MUELL.search(d.name)][:30],
        "doppelt": doppelte(liste, ordner), "geheim": [str(d.relative_to(ordner)) for d in geheim][:20],
        "vorhanden": {
            "README": any(n.startswith(("readme", "liesmich")) for n in namen),
            "Tests": any(re.search(r"(^|[._-])tests?([._-]|$)|\.spec\.", n) for n in namen) or bool(oben & {"tests", "test"}),
            "Git": ".git" in oben, ".gitignore": ".gitignore" in oben,
            "Automatische Prüfung (CI)": any(".github/workflows" in str(d) for d in alle) or ".gitlab-ci.yml" in oben,
            "Docker": any(n.startswith(("dockerfile", "docker-compose", "compose.y")) for n in namen),
        },
    }  # fmt: skip
    if fakten["vorhanden"]["Git"]:
        verlauf = git(ordner, "log", "-n", "300", "--no-ext-diff", "--no-textconv", "--name-only", "--format=%x00%ad", "--date=short")
        tage = re.findall(r"\x00(\S+)", verlauf)
        oft = Counter(z for z in verlauf.splitlines() if z and not z.startswith("\x00"))
        verfolgt = set(git(ordner, "ls-files", "-z").split("\0"))
        fakten["git"] = {
            "commits": len(tage), "letzter": tage[0] if tage else "", "entfernt": bool(git(ordner, "remote").strip()),
            "oft_geaendert": [[sauber(d), n] for d, n in oft.most_common(8) if n > 2],
            "geheim_in_git": [g for g in fakten["geheim"] if g in verfolgt],
        }  # fmt: skip
    return fakten


def app_fakten(app: Path) -> dict:
    """Welche Türen hat das Programm: AppleScript, Kurzbefehle, Adressen, mitgelieferte Befehle."""
    inhalt = app / "Contents"
    try:
        info = plistlib.loads((inhalt / "Info.plist").read_bytes())
    except (OSError, plistlib.InvalidFileException, ValueError):
        sys.exit("Das ist kein lesbares Mac-Programm (Info.plist fehlt).")
    res = inhalt / "Resources"
    befehle = []
    for sdef in sorted(res.glob("*.sdef"))[:3]:
        text = lies(sdef, 2_000_000)
        if "<!ENTITY" in text:
            continue
        try:
            wurzel = ET.fromstring(text)
        except ET.ParseError:
            continue
        befehle += [{"name": sauber(c.get("name", "")), "zweck": sauber(c.get("description", ""))} for c in wurzel.iter("command")]
    adressen = [s for t in info.get("CFBundleURLTypes", []) for s in t.get("CFBundleURLSchemes", [])]
    werkzeuge = [d for wo in ("MacOS", "Helpers", "SharedSupport/bin", "Resources/bin", "Resources/app/bin") for d in (inhalt / wo).glob("*")
                 if d.is_file() and os.access(d, os.X_OK) and d.name != info.get("CFBundleExecutable")]  # fmt: skip
    return {
        "art": "app", "ziel": str(app), "name": sauber(info.get("CFBundleName") or app.stem), "kennung": sauber(info.get("CFBundleIdentifier", "")),
        "version": sauber(info.get("CFBundleShortVersionString", "")), "applescript": bool(befehle) or bool(info.get("NSAppleScriptEnabled")),
        "applescript_befehle": befehle[:40], "adressen": [sauber(a) for a in adressen[:15]],
        "kurzbefehle": any(res.glob("Metadata.appintents")), "werkzeuge": sorted({str(d.relative_to(app)) for d in werkzeuge})[:20],
        "dateitypen": sorted({sauber(e) for t in info.get("CFBundleDocumentTypes", []) for e in t.get("CFBundleTypeExtensions", [])})[:30],
    }  # fmt: skip


def befehl_fakten(name: str) -> dict:
    """Ein Terminal-Programm: nur Ort und Handbuch. Gestartet wird es nicht."""
    pfad = shutil.which(name)
    if not pfad:
        sys.exit(f"„{name}“ ist auf diesem Mac nicht zu finden.")
    try:
        roh = subprocess.run(
            ["man", "-P", "cat", name], capture_output=True, text=True, errors="replace", timeout=20, stdin=subprocess.DEVNULL
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        roh = ""
    text = re.sub(r".\x08", "", roh)
    return {"art": "befehl", "ziel": name, "pfad": pfad, "echter_pfad": os.path.realpath(pfad), "handbuch": bool(text),
            "optionen": [sauber(z) for z in re.findall(r"^\s{2,}(-{1,2}\w[^\n]{0,140})", text, re.M)][:60]}  # fmt: skip


def hinweise(f: dict) -> list[str]:
    """Anhaltspunkte, keine fertigen Vorschläge. Bewerten muss sie der Agent."""
    aus = []
    if f["art"] == "app":
        if f["applescript_befehle"]:
            aus.append(f"Lässt sich mit AppleScript steuern ({len(f['applescript_befehle'])} Befehle).")
        if f["kurzbefehle"]:
            aus.append("Bringt Aktionen für die App „Kurzbefehle“ mit.")
        if f["werkzeuge"]:
            aus.append("Bringt eigene Terminal-Befehle mit.")
        if f["adressen"]:
            aus.append("Lässt sich über eigene Adressen öffnen (URL-Schema).")
        return aus or ["Keine Tür für Skripte gefunden. Es bleiben Dateien (Export, Import) oder Bedienung über die Oberfläche."]
    if f["art"] == "befehl":
        return ["Ist ein Terminal-Programm und lässt sich direkt in Skripten benutzen."]
    da, g = f["vorhanden"], f.get("git", {})
    if g.get("geheim_in_git"):
        aus.append("DRINGEND: Dateien mit möglichen Zugangsdaten sind in Git gespeichert.")
    elif f["geheim"] and not da["Git"]:
        aus.append("Dateien mit möglichen Zugangsdaten liegen im Ordner. Vor Git oder Sicherung ausschließen.")
    if not da["Git"]:
        aus.append("Keine Versionen (Git). Ein Skript zum Sichern lohnt sich.")
    elif not g.get("entfernt"):
        aus.append("Git gibt es nur auf diesem Mac. Eine Sicherung woanders fehlt.")
    if f["handarbeit"]:
        aus.append(f"Handarbeit in Anleitungen gefunden ({len(f['handarbeit'])}×). Das ist die beste Quelle für neue Skripte.")
    if len(f["muell"]) > 5 or f["doppelt"]:
        aus.append("Alte, doppelte oder vorübergehende Dateien. Ein Aufräum-Skript mit Vorschau passt.")
    if f["befehle"] and not f["skripte"]:
        aus.append("Es gibt Projektbefehle, aber kein Skript zum Doppelklicken.")
    if f["befehle"] and not da["Tests"]:
        aus.append("Keine Tests gefunden. Ein Prüf-Skript vor dem Veröffentlichen fehlt.")
    if f["skripte"]:
        aus.append(f"Vorhandene Skripte: {len(f['skripte'])}. Zuerst mit dem Audit-Kit Check prüfen.")
    return aus


def bericht(f: dict) -> str:
    aus = [f"# Audit-Kit Architekt: Fakten zu {sauber(Path(f['ziel']).name)}", "", "Nur gelesen, nichts gestartet, nichts geändert.", ""]
    aus += ["## Anhaltspunkte", "", *(f"- {h}" for h in f["hinweise"]), ""]
    if f["art"] == "ordner":
        aus += ["## Überblick", "", f"- {f['dateien']} Dateien, {f['groesse']}, {f['kuerzlich']} davon in den letzten 30 Tagen geändert",
                "- Typen: " + ", ".join(f"{sauber(t)} ({n})" for t, n in f["typen"]),
                "- Vorhanden: " + (", ".join(k for k, v in f["vorhanden"].items() if v) or "nichts davon"),
                "- Fehlt: " + (", ".join(k for k, v in f["vorhanden"].items() if not v) or "nichts"), ""]  # fmt: skip
        if f["gekuerzt"]:
            aus += [f"**Achtung:** Nur die ersten {MAX_DATEIEN} Dateien angesehen.", ""]
        if f["handarbeit"]:
            aus += ["## Handarbeit laut Anleitungen", ""]
            for h in f["handarbeit"]:
                aus += [f"**{sauber(h['ort'])}** ({h['art']})", "", *(f"{i}. {s}" for i, s in enumerate(h["schritte"], 1)), ""]
        if f["befehle"]:
            aus += ["## Befehle, die das Projekt schon kennt", "", "| Wo | Name | Befehl |", "|---|---|---|"]
            aus += [f"| {sauber(b['ort'])} | {sauber(b['name'])} | {b['befehl'] or '–'} |" for b in f["befehle"][:30]] + [""]
        for titel, werte in (
            ("Vorhandene Skripte", f["skripte"][:40]),
            ("Aufräum-Kandidaten", f["muell"][:15]),
            ("Gleiche Dateien", [" = ".join(g[:4]) for g in f["doppelt"][:8]]),
            ("Mögliche Zugangsdaten (nur Dateinamen, nicht geöffnet)", f["geheim"]),
            ("Größte Dateien", [" – ".join(g) for g in f["groesste"] if not g[1].endswith("KB")]),
            ("Oft geändert (Git)", [f"{d} ({n}×)" for d, n in f.get("git", {}).get("oft_geaendert", [])]),
            ("Offene TODOs", [f"{d} ({n})" for d, n in f["todo"]]),
        ):
            if werte:
                aus += [f"## {titel}", "", *(f"- {sauber(w)}" for w in werte), ""]
    else:
        aus += [
            "## Fakten",
            "",
            "```json",
            json.dumps({k: v for k, v in f.items() if k != "hinweise"}, indent=2, ensure_ascii=False).replace("```", "'''"),
            "```",
            "",
        ]
    return "\n".join(aus)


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
    p = argparse.ArgumentParser(description="Sammelt Fakten für Skript-Vorschläge. Liest nur.")
    p.add_argument("ordner", nargs="?", help="Projektordner")
    p.add_argument("--programm", help="Mac-Programm (.app) oder Name eines Terminal-Programms")
    p.add_argument("--ausgabe", help="Ordner für den Bericht (sonst ~/Audit-Berichte/…)")
    a = p.parse_args()
    if bool(a.ordner) == bool(a.programm):
        p.error("Bitte entweder einen Ordner oder --programm angeben.")
    ziel = Path(a.ordner or a.programm).expanduser().resolve()
    if a.programm:
        f = app_fakten(ziel) if ziel.suffix == ".app" and ziel.is_dir() else befehl_fakten(a.programm)
    elif ziel.is_dir():
        f = ordner_fakten(ziel)
    else:
        sys.exit(f"Fehler: Den Ordner {ziel} gibt es nicht.")
    f["hinweise"] = hinweise(f)
    ordner = ausgabe_ordner(ziel if a.ordner else None, a.ausgabe, f"{Path(f['ziel']).stem}-architekt")
    (ordner / "fakten.json").write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n", "utf-8")
    (ordner / "fakten.md").write_text(bericht(f), "utf-8")
    print("\n".join(f"- {h}" for h in f["hinweise"]) or "Keine Anhaltspunkte.")
    print(f"Fakten: {ordner / 'fakten.md'}")


if __name__ == "__main__":
    main()

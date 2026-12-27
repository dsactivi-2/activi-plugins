#!/usr/bin/env python3
"""Baut aus der gemeinsamen Quelle je Programm fertige, eigenständige Plugins nach pakete/<programm>/<plugin>/.

Aufruf: uv run bauen.py              baut alles neu
        uv run bauen.py --pruefen    meldet nur, ob etwas veraltet oder fehlerhaft ist
        uv run bauen.py claude       baut nur dieses Programm (auch mehrere)

Je Programm unter programme/<programm>/:
  <plugin>/...    eigene Dateien, landen unverändert im Paket. In Textdateien fügt eine Zeile
                  [[einfuegen:wissen/voice/alle/regeln.md]] die gemeinsame Datei ein.
  kopien.json     {"<plugin>": {"Ziel im Paket": "Datei"}}
                  Mehrere Dateien als Liste werden zu einer zusammengefügt.
                  Datei: unter gemeinsam/<plugin>/ oder unter wissen/, dort nur aus dem Bereich des Plugins (plugins.json: "wissen")
  paket.py        dateien(quelle, plugin, paket) -> {Pfad im Paket: Text}   Manifeste je Plugin, läuft nach dem Kopieren
                  wurzel(quelle) -> {Pfad im Repo: Text}                    Katalogdateien, die ganz oben liegen müssen
"""

import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

HIER = Path(__file__).resolve().parent
PROGRAMME = ("claude", "codex", "hermes", "opencode")
MUELL = {".DS_Store", "__pycache__", ".ruff_cache", ".pytest_cache", "node_modules"}
EINFUEGEN = re.compile(r"^\[\[einfuegen:([^\]\n]+)\]\]$", re.M)
TEXT = {".md", ".json", ".yaml", ".yml", ".js", ".txt"}


class Baufehler(Exception):
    pass


def schreibe(ziel: Path, inhalt: str | bytes, rechte: int = 0o644) -> None:
    if ziel.exists():
        raise Baufehler(f"Zwei Quellen für dieselbe Datei: {ziel.name} ({ziel})")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_bytes(inhalt.encode() if isinstance(inhalt, str) else inhalt)
    ziel.chmod(rechte)


def innerhalb(wurzel: Path, teil: str) -> Path:
    ziel = (wurzel / teil).resolve()
    if not ziel.is_relative_to(wurzel.resolve()):
        raise Baufehler(f"Pfad führt aus dem Ordner heraus: {teil}")
    return ziel


def finde_quelle(plugin: dict, teil: str) -> Path:
    """Gemeinsame Datei eines Plugins. Wissen gibt es nur aus dem eigenen Bereich, damit kein Agent lädt, was er nicht braucht."""
    if not teil.startswith("wissen/"):
        return innerhalb(HIER / "gemeinsam" / plugin["name"], teil)
    if teil in ("wissen/merken.py", "wissen/neues-vorschlagen.md"):
        return HIER / teil
    bereich = f"wissen/{plugin['wissen']}/"
    if not teil.startswith(bereich):
        raise Baufehler(f"{plugin['name']} darf nur Wissen aus „{plugin['wissen']}“ mitbringen: {teil}")
    return innerhalb(HIER / bereich, teil.removeprefix(bereich))


def kopiere(quelle: Path, ziel: Path, plugin: dict) -> None:
    if quelle.is_symlink() or not quelle.is_file():
        raise Baufehler(f"Fehlt oder ist nur ein Verweis: {quelle.relative_to(HIER)}")
    rechte = 0o755 if quelle.stat().st_mode & 0o100 else 0o644
    if quelle.suffix not in TEXT:
        return schreibe(ziel, quelle.read_bytes(), rechte)
    text = EINFUEGEN.sub(lambda m: finde_quelle(plugin, m[1]).read_text("utf-8").rstrip("\n"), quelle.read_text("utf-8"))
    return schreibe(ziel, text, rechte)


def pruefe_paket(paket: Path) -> None:
    for datei in paket.rglob("*"):
        if datei.is_symlink():
            raise Baufehler(f"Symlink im Paket: {datei}")
        if datei.is_file() and datei.suffix in TEXT:
            text = datei.read_bytes()
            if text.startswith(b"\xef\xbb\xbf") or b"\r" in text:
                raise Baufehler(f"BOM oder Windows-Zeilenenden: {datei}")
            if b"[[einfuegen:" in text:
                raise Baufehler(f"Nicht ersetzt: [[einfuegen:…]] muss allein in der Zeile stehen: {datei}")
    skills = sorted(paket.glob("skills/*"))
    if not skills:
        raise Baufehler(f"Keine Skills: {paket}")
    for skill in skills:
        kopf(skill / "SKILL.md")


def kopf(datei: Path) -> dict:
    """Liest den Kopf einer SKILL.md streng, damit ein Schreibfehler hier auffällt und nicht beim Nutzer."""
    if not datei.is_file():
        raise Baufehler(f"Fehlt: {datei}")
    teile = re.match(r"---\n(.*?)\n---\n", datei.read_text("utf-8"), re.S)
    try:
        felder = yaml.safe_load(teile[1]) if teile else None
    except yaml.YAMLError as e:
        raise Baufehler(f"Kopf nicht lesbar: {datei}: {e}") from e
    if not isinstance(felder, dict) or felder.get("name") != datei.parent.name:
        raise Baufehler(f"name muss wie der Ordner heißen: {datei}")
    if not isinstance(felder.get("description"), str) or not 10 <= len(felder["description"]) <= 1024:
        raise Baufehler(f"description fehlt oder hat nicht 10 bis 1024 Zeichen: {datei}")
    return felder


def modul(programm: str):
    datei = HIER / "programme" / programm / "paket.py"
    plan = importlib.util.spec_from_file_location(f"paket_{programm}", datei)
    fertig = importlib.util.module_from_spec(plan)
    sys.dont_write_bytecode = True
    plan.loader.exec_module(fertig)
    return fertig


def baue(programm: str, ziel: Path) -> None:
    """Baut ein Programm nach ziel/pakete/<programm> und seine Katalogdateien nach ziel/."""
    quelle = json.loads((HIER / "plugins.json").read_text("utf-8"))
    ordner, eigenes = HIER / "programme" / programm, modul(programm)
    kopien = json.loads((ordner / "kopien.json").read_text("utf-8"))
    for plugin in quelle["plugins"]:
        name = plugin["name"]
        paket = ziel / "pakete" / programm / name
        for datei in sorted((ordner / name).rglob("*")):
            if datei.is_dir() or MUELL & set(datei.parts):
                continue
            kopiere(datei, paket / datei.relative_to(ordner / name), plugin)
        for wohin, woher in kopien.get(name, {}).items():
            if isinstance(woher, str):
                kopiere(finde_quelle(plugin, woher), innerhalb(paket, wohin), plugin)
            else:
                texte = [finde_quelle(plugin, w).read_text("utf-8").strip("\n") for w in woher]
                schreibe(innerhalb(paket, wohin), "\n\n".join(texte) + "\n")
        for wohin, text in eigenes.dateien(quelle, plugin, paket).items():
            schreibe(innerhalb(paket, wohin), text)
        pruefe_paket(paket)
    for wohin, text in getattr(eigenes, "wurzel", lambda _: {})(quelle).items():
        schreibe(innerhalb(ziel, wohin), text)


def stand(wurzel: Path, programm: str, dazu: list[str]) -> dict[str, tuple[bytes, bool]]:
    paket = wurzel / "pakete" / programm
    dateien = [d for d in paket.rglob("*") if d.is_file() and not MUELL & set(d.parts)] + [wurzel / d for d in dazu]
    return {str(d.relative_to(wurzel)): (d.read_bytes(), bool(d.stat().st_mode & 0o100)) for d in dateien if d.is_file()}


def main(angaben: list[str]) -> int:
    nur_pruefen = "--pruefen" in angaben
    gewaehlt = [a for a in angaben if a != "--pruefen"] or list(PROGRAMME)
    if fremd := set(gewaehlt) - set(PROGRAMME):
        sys.exit(f"Unbekannt: {', '.join(fremd)}. Möglich: {', '.join(PROGRAMME)}")
    quelle, veraltet = json.loads((HIER / "plugins.json").read_text("utf-8")), []
    for programm in gewaehlt:
        with tempfile.TemporaryDirectory() as tmp:
            neu = Path(tmp).resolve()
            baue(programm, neu)
            dazu = list(getattr(modul(programm), "wurzel", lambda _: {})(quelle))
            if stand(neu, programm, dazu) == stand(HIER, programm, dazu):
                continue
            veraltet.append(programm)
            if nur_pruefen:
                continue
            shutil.rmtree(HIER / "pakete" / programm, ignore_errors=True)
            shutil.copytree(neu / "pakete" / programm, HIER / "pakete" / programm)
            for datei in dazu:
                (HIER / datei).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(neu / datei, HIER / datei)
            print("Gebaut:", programm)
    if nur_pruefen and veraltet:
        print("Veraltet, bitte „uv run bauen.py“ starten:", ", ".join(veraltet), file=sys.stderr)
        return 1
    print("Alles aktuell." if not veraltet else f"Fertig, Version {quelle['version']}.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Baufehler as fehler:
        sys.exit(f"Fehler: {fehler}")

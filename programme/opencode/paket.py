"""Erzeugt für OpenCode package.json, inhalt.json und LIESMICH.md und legt die Startdatei opencode.js dazu."""

import hashlib
import json
from pathlib import Path

import yaml

HIER = Path(__file__).resolve().parent


def als_json(inhalt) -> str:
    return json.dumps(inhalt, ensure_ascii=False, indent=2) + "\n"


def lies_skills(paket: Path) -> list[dict]:
    skills = []
    for datei in sorted(paket.glob("skills/*/SKILL.md")):
        text = datei.read_text("utf-8")
        skills.append(
            {
                "id": datei.parent.name,
                "beschreibung": yaml.safe_load(text.split("---\n")[1])["description"],
                "datei": f"./{datei.relative_to(paket)}",
                "sha256": hashlib.sha256(text.encode()).hexdigest(),
            }
        )
    return skills


def liesmich(plugin: dict, version: str, befehle: list[dict]) -> str:
    zeilen = "\n".join(f"| `/{b['name']}` | {b['beschreibung'].split(': ', 1)[1]} |" for b in befehle)
    saetze = "\n".join(f"- „{s}“" for s in plugin["startsaetze"])
    return f"""# {plugin["anzeigename"]} für OpenCode

{plugin["beschreibung"]}

Version {version}.

## Benutzen

Einfach sagen, was du möchtest, zum Beispiel:

{saetze}

Oder im Eingabefeld `/` tippen und auswählen:

| Befehl | Was er tut |
|---|---|
{zeilen}

Was du fragst und was der Agent dafür liest, geht an das Modell, das du in OpenCode gewählt hast. Bei Modellen in der Cloud verlässt es also
deinen Mac.

## Erneuern und entfernen

Doppelklick auf `einrichten.command` in Activi-Plugins oder auf dem Stick, zum Entfernen auf `entfernen.command`.
Bitte hier nichts von Hand ändern: Beim nächsten Einrichten wird der Ordner ersetzt.
"""


def kennung(plugin: dict, version: str, paket: Path, texte: dict[str, str]) -> str:
    """Ändert sich, sobald sich irgendeine Datei im Paket ändert, auch nur die Startdatei oder ein Startrecht."""
    summe = hashlib.sha256(json.dumps(texte, sort_keys=True).encode())
    for datei in sorted(d for d in paket.rglob("*") if d.is_file()):
        summe.update(f"{datei.relative_to(paket)} {bool(datei.stat().st_mode & 0o100)} ".encode() + hashlib.sha256(datei.read_bytes()).digest())
    return f"{plugin['name']} {version} {summe.hexdigest()[:12]}"


def dateien(quelle: dict, plugin: dict, paket: Path) -> dict[str, str]:
    befehle = json.loads((HIER / "befehle.json").read_text("utf-8"))[plugin["name"]]
    skills = lies_skills(paket)
    if fehlt := {b["skill"] for b in befehle} - {s["id"] for s in skills}:
        raise ValueError(f"befehle.json nennt unbekannte Skills: {', '.join(sorted(fehlt))}")
    inhalt = {
        "id": plugin["name"],
        "version": quelle["version"],
        "skills": skills,
        "befehle": befehle,
        "mcp": [{"name": name, "datei": f"./{datei}"} for name, datei in plugin.get("mcp", {}).items()],
    }
    paketdatei = {
        "name": plugin["name"],
        "version": quelle["version"],
        "description": plugin["beschreibung"],
        "private": True,
        "type": "module",
        "exports": {".": "./opencode.js"},
    }
    texte = {
        "package.json": als_json(paketdatei),
        "inhalt.json": als_json(inhalt),
        "opencode.js": (HIER / "opencode.js").read_text("utf-8"),
        "LIESMICH.md": liesmich(plugin, quelle["version"], befehle),
    }
    texte["inhalt.json"] = als_json({"kennung": kennung(plugin, quelle["version"], paket, texte)} | inhalt)
    return texte

#!/usr/bin/env python3
"""Schreibt aus einer Quelle (plugins.json) die Beschreibungsdateien für Claude, Hermes und OpenCode.

Aufruf: python3 manifest.py            schreibt
        python3 manifest.py --pruefen  meldet nur, ob etwas veraltet ist
"""

import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
AUTOR = {"name": "Activi"}


def dateien() -> dict[Path, str]:
    quelle = json.loads((HIER / "plugins.json").read_text("utf-8"))
    aus = {}

    def lege(pfad: str, inhalt: dict) -> None:
        aus[HIER / pfad] = json.dumps(inhalt, indent=2, ensure_ascii=False) + "\n"

    for p in quelle["plugins"]:
        ordner = f"plugins/{p['name']}"
        kopf = {"name": p["name"], "version": quelle["version"], "description": p["beschreibung"], "author": AUTOR, "keywords": p["worte"]}
        lege(f"{ordner}/.claude-plugin/plugin.json", kopf)
        lege(f"{ordner}/plugin.json", {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", **kopf})
        lege(
            f"{ordner}/package.json",
            {
                "name": p["name"],
                "version": quelle["version"],
                "description": p["beschreibung"],
                "private": True,
                "type": "module",
                "exports": {".": "./opencode.js"},
            },
        )
        aus[HIER / ordner / "opencode.js"] = (HIER / "opencode-vorlage.js").read_text("utf-8")
        if mcp := p.get("mcp"):
            claude = {n: {"command": f"${{CLAUDE_PLUGIN_ROOT}}/{s}", "args": []} for n, s in mcp.items()}
            lege(f"{ordner}/.mcp.json", {"mcpServers": claude})
            hermes = {n: {"type": "stdio", "command": f"./{s}", "args": []} for n, s in mcp.items()}
            lege(f"{ordner}/mcp.json", {"$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json", "mcpServers": hermes})
    lege(
        ".claude-plugin/marketplace.json",
        {
            "name": "activi-plugins",
            "owner": AUTOR,
            "metadata": {"description": "Voice-Agenten bauen und Skripte in Ordnung halten"},
            "plugins": [{"name": p["name"], "source": f"./plugins/{p['name']}", "description": p["beschreibung"]} for p in quelle["plugins"]],
        },
    )
    return aus


if __name__ == "__main__":
    veraltet = [p for p, text in dateien().items() if not p.exists() or p.read_text("utf-8") != text]
    if "--pruefen" in sys.argv:
        sys.exit("Veraltet, bitte manifest.py starten: " + ", ".join(str(p.relative_to(HIER)) for p in veraltet) if veraltet else 0)
    for pfad in veraltet:
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(dateien()[pfad], "utf-8")
        print("Geschrieben:", pfad.relative_to(HIER))

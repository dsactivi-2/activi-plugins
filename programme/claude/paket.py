"""Manifeste, Katalog und Auslöse-Tests für Claude Code."""

import json
from pathlib import Path


def als_json(daten: dict) -> str:
    return json.dumps(daten, ensure_ascii=False, indent=2) + "\n"


def dateien(quelle: dict, plugin: dict, paket: Path) -> dict[str, str]:
    name = plugin["name"]
    fertig = {
        ".claude-plugin/plugin.json": als_json(
            {
                "name": name,
                "displayName": plugin["anzeigename"],
                "version": quelle["version"],
                "description": plugin["beschreibung"],
                "author": quelle["autor"],
                "repository": quelle["repo"],
                "license": "UNLICENSED",
                "keywords": plugin["worte"],
            }
        )
    }
    if server := plugin.get("mcp"):
        eintraege = {n: {"command": "${CLAUDE_PLUGIN_ROOT}/" + pfad, "args": []} for n, pfad in server.items()}
        fertig[".mcp.json"] = als_json({"mcpServers": eintraege})
    return fertig | auswertungen(name, {d.name for d in paket.glob("skills/*")})


def auswertungen(plugin: str, skills: set[str]) -> dict[str, str]:
    """Macht aus testsaetze.json Fälle für „claude plugin eval“. Sätze für das andere Plugin fehlen hier: Ein Lauf lädt nur eines."""
    fertig = {}
    for nr, fall in enumerate(json.loads(Path(__file__).with_name("testsaetze.json").read_text("utf-8")), 1):
        if fall["skill"] and fall["skill"] not in skills:
            continue
        ort = f"evals/{nr:02d}-{fall['skill'] or 'keiner'}"
        fertig[f"{ort}/prompt.md"] = f"---\nallowed_tools: [Skill, Read, Glob, Grep]\n---\n{fall['satz']}\n"
        erwartet = f'input_match: "{plugin}:{fall["skill"]}\\""' if fall["skill"] else f'input_match: "{plugin}:"\nmin: 0\nmax: 0'
        fertig[f"{ort}/graders/skill.md"] = f"---\ntype: tool_used\ntool: Skill\n{erwartet}\n---\n"
    return fertig


def wurzel(quelle: dict) -> dict[str, str]:
    plugins = [{"name": p["name"], "source": f"./pakete/claude/{p['name']}", "description": p["beschreibung"]} for p in quelle["plugins"]]
    katalog = {"name": quelle["marktplatz"], "owner": quelle["autor"], "metadata": {"description": quelle["beschreibung"]}, "plugins": plugins}
    return {".claude-plugin/marketplace.json": als_json(katalog)}

"""Manifeste für Codex: plugin.json und mcp.json je Plugin, dazu der Katalog .agents/plugins/marketplace.json.

Format: https://developers.openai.com/codex/plugins/build und https://developers.openai.com/plugins/deploy/submission
"""

import json

SCHEMA = "https://agent-plugins.org/schemas/1.0.0/"
KATEGORIE = "Developer Tools"
# Einrichtung nach der Installation. Nur Activi Voice hat etwas einzurichten.
ERSTER_SKILL = {"activi-voice": "voice-projekte-start-check-und-regeln"}


def als_json(daten: dict) -> str:
    return json.dumps(daten, ensure_ascii=False, indent=2) + "\n"


def dateien(quelle: dict, plugin: dict, paket) -> dict[str, str]:
    name = plugin["name"]
    openai = {
        "interface": {
            "displayName": plugin["anzeigename"],
            "shortDescription": plugin["kurz"],
            "longDescription": plugin["beschreibung"],
            "developerName": quelle["autor"]["name"],
            "category": KATEGORIE,
            "capabilities": ["Read", "Write"],
            "defaultPrompt": plugin["startsaetze"],
            "brandColor": plugin["farbe"],
            "composerIcon": "./assets/logo.png",
            "composerIconDark": "./assets/logo-dark.png",
            "logo": "./assets/logo.png",
            "logoDark": "./assets/logo-dark.png",
        },
    }
    if name in ERSTER_SKILL:
        openai["onboardingSkill"] = f"./skills/{ERSTER_SKILL[name]}/SKILL.md"
    if "mcp" not in plugin:
        openai["requires_local_executor"] = True  # laut Doku nur für Plugins ohne MCP-Server
    fertig = {
        "plugin.json": als_json(
            {
                "$schema": SCHEMA + "plugin.schema.json",
                "name": name,
                "version": quelle["version"],
                "description": plugin["beschreibung"],
                "author": quelle["autor"],
                "keywords": plugin["worte"],
                "extensions": {"com.openai": openai},
            }
        )
    }
    if "mcp" in plugin:
        server = {k: {"type": "stdio", "command": f"./{skript}"} for k, skript in plugin["mcp"].items()}
        fertig["mcp.json"] = als_json({"$schema": SCHEMA + "mcp.schema.json", "mcpServers": server})
    return fertig


def wurzel(quelle: dict) -> dict[str, str]:
    eintraege = [
        {
            "name": plugin["name"],
            "source": {"source": "local", "path": f"./pakete/codex/{plugin['name']}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": KATEGORIE,
        }
        for plugin in quelle["plugins"]
    ]
    return {
        ".agents/plugins/marketplace.json": als_json({"name": quelle["marktplatz"], "interface": {"displayName": "Activi"}, "plugins": eintraege})
    }

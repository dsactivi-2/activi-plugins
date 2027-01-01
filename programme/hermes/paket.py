"""Beschreibungsdateien für Hermes: portables Paket nach Agent Plugins v1, ohne Python-Code im Hermes-Prozess."""

import json

SCHEMA = "https://agent-plugins.org/schemas/1.0.0/{}.schema.json"


def dateien(quelle, plugin, paket):
    aus = {
        "plugin.json": {
            "$schema": SCHEMA.format("plugin"),
            "name": plugin["name"],
            "version": quelle["version"],
            "description": plugin["beschreibung"],
            "author": quelle["autor"],
            "repository": quelle["repo"],
            "keywords": plugin["worte"],
        }
    }
    if server := plugin.get("mcp"):
        aus["mcp.json"] = {
            "$schema": SCHEMA.format("mcp"),
            "mcpServers": {name: {"type": "stdio", "command": f"./{skript}", "args": []} for name, skript in server.items()},
        }
    return {name: json.dumps(inhalt, indent=2, ensure_ascii=False) + "\n" for name, inhalt in aus.items()}

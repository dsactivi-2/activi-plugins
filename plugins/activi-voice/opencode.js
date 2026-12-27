// OpenCode-Teil: meldet die Skills aus skills/ an, dazu die MCP-Server aus mcp.json. Ohne Zusatzpakete.
// Wird von manifest.py in jedes Plugin kopiert. Änderungen nur in opencode-vorlage.js.
import { existsSync, readdirSync, readFileSync } from "node:fs"
import { dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"

const wurzel = dirname(fileURLToPath(import.meta.url))
const { name } = JSON.parse(readFileSync(join(wurzel, "package.json"), "utf8"))

function skills() {
  const ordner = join(wurzel, "skills")
  return readdirSync(ordner).flatMap((id) => {
    const path = join(ordner, id, "SKILL.md")
    if (!existsSync(path)) return []
    const teile = readFileSync(path, "utf8").match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
    const description = teile?.[1].match(/^description: (.+)$/m)?.[1]
    return description ? [{ id, name: id, description, path, content: teile[2].trim() }] : []
  })
}

function server() {
  const datei = join(wurzel, "mcp.json")
  if (!existsSync(datei)) return []
  return Object.entries(JSON.parse(readFileSync(datei, "utf8")).mcpServers).map(([id, s]) => [
    id,
    { type: "local", command: [resolve(wurzel, s.command), ...s.args] },
  ])
}

export default {
  id: name,
  async setup(ctx) {
    await ctx.skill.transform((editor) => {
      for (const skill of skills()) editor.add(skill)
    })
    await ctx.mcp.transform((editor) => {
      for (const [id, eintrag] of server()) if (!editor.get(id)) editor.set(id, eintrag)
    })
  },
}

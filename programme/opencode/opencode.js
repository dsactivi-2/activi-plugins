// @ts-check
// Meldet Skills, Befehle und MCP-Server aus inhalt.json bei OpenCode an.
// Der Dateiname darf sich nie ändern: Ein laufendes OpenCode merkt ihn sich und fände das Plugin sonst erst nach einem Neustart wieder.
import { readFileSync } from "node:fs"
import { fileURLToPath } from "node:url"
import { Plugin } from "@opencode/plugin"
// Als Import, damit OpenCode die Datei beobachtet. Die Kennung darin ändert sich mit jeder Datei im Paket, und dann lädt es das Plugin neu.
import inhalt from "./inhalt.json" with { type: "json" }

/** @param {string} datei */
const pfad = (datei) => fileURLToPath(new URL(datei, import.meta.url))

/**
 * OpenCode kennzeichnet Skill-IDs mit einem eigenen Typ. Zur Laufzeit ist es gewöhnlicher Text.
 * @param {string} id
 * @returns {any}
 */
const skillID = (id) => id

function ladeSkills() {
  return inhalt.skills.flatMap(({ id, beschreibung, datei }) => {
    // Ein Fehler darf nur diesen Skill kosten. Käme er erst in transform, schaltet OpenCode das ganze Plugin ab.
    try {
      const text = readFileSync(pfad(datei), "utf8")
      const ende = text.indexOf("\n---\n")
      if (ende < 0) throw new Error("Kopf fehlt")
      // An der Kennung erkennt der Einrichter, welcher Stand wirklich geladen ist.
      const content = `${text.slice(ende + 5).trim()}\n\n<!-- ${inhalt.kennung} -->`
      return [{ id: skillID(id), name: skillID(id), description: beschreibung, path: skillID(pfad(datei)), content }]
    } catch (fehler) {
      console.warn(`${inhalt.id}: Skill ${id} ausgelassen. ${fehler}`)
      return []
    }
  })
}

export default Plugin.define({
  id: inhalt.id,
  async setup(ctx) {
    const skills = ladeSkills()
    const vorhanden = new Set(skills.map((skill) => skill.id))

    await ctx.skill.transform((editor) => {
      for (const skill of skills) editor.add(skill)
    })

    await ctx.command.transform((editor) => {
      for (const { name, beschreibung, skill, text } of inhalt.befehle) {
        if (!vorhanden.has(skill)) continue
        editor.add({
          name,
          description: beschreibung,
          execute: async ({ sessionID, prompt, delivery }) => {
            await ctx.session.prompt({
              ...prompt,
              sessionID,
              delivery,
              text: `${text}\n\n${prompt.text}`.trim(),
              skills: [...(prompt.skills ?? []), { id: skillID(skill) }],
            })
          },
        })
      }
    })

    await ctx.mcp.transform((editor) => {
      for (const { name, datei } of inhalt.mcp) {
        // Ein eigener Eintrag des Nutzers mit demselben Namen gewinnt.
        if (!editor.get(name)) editor.set(name, { type: "local", command: [pfad(datei)], protocol: "legacy" })
      }
    })
  },
})

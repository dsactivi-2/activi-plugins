// Vergleicht, was der laufende OpenCode-Dienst meldet, mit den eingerichteten Plugins. Liest nur Dateien, die einrichten.sh übergibt.
// Aufruf: osascript -l JavaScript nachsehen.js ORDNER-MIT-ANTWORTEN PLUGIN-ORDNER…
// Ausgabe, je eine Zeile:
//   aktiv NAME           genau dieser Stand ist geladen
//   wartet NAME          noch nicht geladen oder noch der alte Stand
//   fehler NAME: GRUND   OpenCode kann das Plugin nicht laden
//   verdeckt PFAD        dieser Skill des Nutzers gewinnt gegen unseren
//   suche-aus            der MCP-Server „skripte“ ist ausgefallen
ObjC.import("Foundation")

function lies(datei) {
  return JSON.parse(ObjC.unwrap($.NSString.stringWithContentsOfFileEncodingError(datei, $.NSUTF8StringEncoding, null)))
}

function run([antworten, ...ordner]) {
  const [skills, plugins, mcp] = ["skill", "plugin", "mcp"].map((was) => lies(`${antworten}/${was}`).data)
  const zeilen = ordner.flatMap((ort) => {
    const name = ort.split("/").pop()
    const eintraege = plugins.filter((p) => p.source.path?.endsWith(`/opencode/plugins/${name}`))
    // Scheitert eine neue Version, läuft die alte weiter und steht als zweiter Eintrag daneben.
    const kaputt = eintraege.find((p) => p.state.status === "failed")
    if (kaputt) return `fehler ${name}: ${kaputt.state.error}`
    const { kennung, skills: erwartet } = lies(`${ort}/inhalt.json`)
    const geladen = erwartet.map(({ id }) => skills.find((s) => s.id === id))
    const unsere = geladen.filter((s) => s?.path.includes(`/opencode/plugins/${name}/`))
    const aktuell = eintraege.length && unsere.length && !geladen.includes(undefined) && unsere.every((s) => s.content.endsWith(`<!-- ${kennung} -->`))
    const verdeckt = geladen.filter((s) => s && !unsere.includes(s)).map((s) => `verdeckt ${s.path}`)
    return [`${aktuell ? "aktiv" : "wartet"} ${name}`, ...verdeckt]
  })
  if (mcp.some((m) => m.name === "skripte" && m.status.status === "failed")) zeilen.push("suche-aus")
  return zeilen.join("\n")
}

"""Prüft das OpenCode-Paket und den Einrichter in Wegwerf-Ordnern.

Der Testserver ist ein eigener OpenCode-Prozess mit eigenem HOME, Port und Passwort. Er wird nur abgefragt. Befehle und Prompts werden
nie ausgeführt: OpenCode ruft sonst auch ohne eingerichtetes Konto ein kostenloses Modell in der Cloud auf.
"""

import hashlib
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request
from base64 import b64encode
from io import BytesIO
from pathlib import Path

import pytest

HIER = Path(__file__).resolve().parent
WURZEL = HIER.parents[1]
PAKETE = WURZEL / "pakete/opencode"
PLUGINS = ("activi-voice", "skript-werkstatt")
SKILLS = sorted(PAKETE.glob("*/skills/*/SKILL.md"))
BEFEHLE = {"voice-start", "voice-neu", "voice-fehler", "skript-suchen", "skript-neu", "skripte-pruefen", "automatisieren"}
ALT = "205fdc9"  # Version 1.0.1, so ist sie beim Nutzer eingerichtet
PASSWORT = "nur-im-test"
GELADEN = "Das laufende OpenCode benutzt diese Version: activi-voice skript-werkstatt"
SDK = "2.6.7"
OPENCODE = shutil.which("opencode")

FALSCHE_BIBLIOTHEK = f"""#!{sys.executable}
import json, sys
for zeile in sys.stdin:
    frage = json.loads(zeile)
    if "id" not in frage:
        continue
    version = frage.get("params", {{}}).get("protocolVersion")
    start = {{"protocolVersion": version, "capabilities": {{"tools": {{}}}}, "serverInfo": {{"name": "skripte", "version": "0"}}}}
    antwort = {{"initialize": start, "tools/list": {{"tools": []}}}}.get(frage["method"], {{}})
    print(json.dumps({{"jsonrpc": "2.0", "id": frage["id"], "result": antwort}}), flush=True)
"""


def inhalt(plugin, ort=PAKETE):
    return json.loads((ort / plugin / "inhalt.json").read_text("utf-8"))


# --- Paket


def test_inhalt_passt_zu_den_skills():
    assert [len(inhalt(p)["skills"]) for p in PLUGINS] == [7, 4]
    assert {b["name"] for p in PLUGINS for b in inhalt(p)["befehle"]} == BEFEHLE
    for plugin in PLUGINS:
        for skill in inhalt(plugin)["skills"]:
            assert hashlib.sha256((PAKETE / plugin / skill["datei"]).read_bytes()).hexdigest() == skill["sha256"]
        # Ein anderer Dateiname oder Export wird von einem laufenden OpenCode nicht gefunden.
        assert json.loads((PAKETE / plugin / "package.json").read_text())["exports"] == {".": "./opencode.js"}


@pytest.mark.parametrize("datei", SKILLS, ids=lambda d: d.parent.name)
def test_skill_verweist_nur_auf_vorhandenes(datei):
    text = datei.read_text("utf-8")
    pfade = set(re.findall(r"(?:\.\./activi-voice/)?(?:references|scripts|assets)/[\w.-]+\.\w+", text))
    assert pfade and all((datei.parent / p).is_file() for p in pfade)
    dateien = {d.relative_to(datei.parent).as_posix() for d in datei.parent.glob("references/*")}
    assert dateien <= pfade, "Nachschlagedatei wird im Skill nicht genannt"
    assert not re.search(r"CLAUDE_|HERMES_|mcp__|AskUserQuestion|uebung\.py|--verlauf", text)
    fliesstext = " ".join(text.split())
    assert re.search(r"nach (dem|einem) Ja des Nutzers|nach seinem Ja im Gespräch", fliesstext) and "gerade selbst verlangt" in fliesstext


def test_voice_skripte_haben_ihre_nachbarn():
    da = {d.name for d in (PAKETE / "activi-voice/skills/activi-voice/scripts").iterdir()}
    assert da == {"start-check.sh", "code-holen.sh", "pruefen.sh", "orte.sh", "probe-agent.py", "merken.py", "angaben-beispiel.json"}


def test_nichts_von_anderen_programmen_im_paket():
    namen = {d.name for d in PAKETE.rglob("*")}
    assert not namen & {".claude-plugin", ".codex-plugin", ".mcp.json", "mcp.json", "plugin.json", "plugin.yaml", "uebung.py"}


def test_testsaetze():
    saetze = json.loads((HIER / "testsaetze.json").read_text("utf-8"))
    assert len(saetze) >= 12 and any(s["skill"] is None for s in saetze)
    assert {s["skill"] for s in saetze if s["skill"]} == {d.parent.name for d in SKILLS}


def test_typen(tmp_path):
    werkzeug = Path(os.environ.get("OPENCODE_TYPEN", Path.home() / ".cache/activi-plugins/opencode-typen")) / "node_modules"
    sdk, tsc = werkzeug / "@opencode/plugin/package.json", werkzeug / "typescript/bin/tsc"
    if not (sdk.is_file() and tsc.is_file() and shutil.which("node")):
        pytest.skip(f"Typprüfung braucht einen Ordner mit typescript, @types/node und @opencode/plugin@{SDK}, genannt in OPENCODE_TYPEN")
    if (version := json.loads(sdk.read_text())["version"]) != SDK:
        pytest.skip(f"@opencode/plugin ist {version}, geprüft wird gegen {SDK}")
    (tmp_path / "node_modules").symlink_to(werkzeug.resolve())
    for plugin in PLUGINS:
        shutil.copytree(PAKETE / plugin, tmp_path / plugin)
        angaben = "--noEmit --allowJs --checkJs --strict --skipLibCheck --module nodenext --target esnext --resolveJsonModule --types node"
        befehl = ["node", str(tsc), *angaben.split(), str(tmp_path / plugin / "opencode.js")]
        fertig = subprocess.run(befehl, cwd=tmp_path, capture_output=True, text=True, timeout=60)
        assert fertig.returncode == 0, fertig.stdout


# --- Einrichter


class Mac:
    """Ein Wegwerf-Benutzer mit eigenem HOME und einem Stand, aus dem eingerichtet wird."""

    def __init__(self, ort: Path):
        self.ort = ort.resolve()
        self.home, self.stand = self.ort / "home", self.ort / "stand"
        self.konfig = self.home / ".config/opencode"
        self.plugins = self.konfig / "plugins"
        (self.home / ".local/bin").mkdir(parents=True)
        self.programm("opencode", "#!/bin/bash\nexit 1\n")  # Der Einrichter sucht es nur, er startet es nie.
        shutil.copytree(PAKETE, self.stand / "pakete/opencode")
        shutil.copytree(HIER, self.stand / "programme/opencode")
        self.umgebung = {
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.home / ".config"),
            "XDG_STATE_HOME": str(self.home / ".local/state"),
            "XDG_DATA_HOME": str(self.home / ".local/share"),
            "XDG_CACHE_HOME": str(self.home / ".cache"),
            "TMPDIR": str(self.ort),
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
            "STAND": str(self.stand),
        }

    def programm(self, name, text):
        (self.home / ".local/bin" / name).write_text(text)
        (self.home / ".local/bin" / name).chmod(0o755)

    def sicher(self):
        """Kein Aufruf darf den echten Benutzer treffen."""
        assert all(Path(self.umgebung[k]).is_relative_to(self.ort) for k in self.umgebung if k == "HOME" or k.startswith("XDG_"))
        return self.umgebung

    def __call__(self, was):
        skript = self.stand / "programme/opencode/einrichten.sh"
        return subprocess.run(["/bin/bash", skript, was], env=self.sicher(), capture_output=True, text=True, timeout=60)

    def version(self, plugin):
        return json.loads((self.plugins / plugin / "package.json").read_text())["version"]

    def alte_version(self):
        archiv = subprocess.run(["git", "-C", WURZEL, "archive", ALT, "plugins"], capture_output=True)
        if archiv.returncode:
            pytest.skip(f"Der alte Stand {ALT} fehlt in diesem Repo")
        with tarfile.open(fileobj=BytesIO(archiv.stdout)) as tar:
            tar.extractall(self.ort / "alt", filter="data")
        for plugin in PLUGINS:
            shutil.copytree(self.ort / "alt/plugins" / plugin, self.plugins / plugin)
            (self.plugins / plugin / ".aus-activi-plugins").touch()

    def baue(self, version):
        """Wie bauen.py: erzeugt die Dateien im Stand neu, mit echter Kennung."""
        angaben = importlib.util.spec_from_file_location("paket_im_test", self.stand / "programme/opencode/paket.py")
        paket = importlib.util.module_from_spec(angaben)
        angaben.loader.exec_module(paket)
        quelle = json.loads((WURZEL / "plugins.json").read_text("utf-8")) | {"version": version}
        for plugin in quelle["plugins"]:
            ort = self.stand / "pakete/opencode" / plugin["name"]
            for name in ("package.json", "inhalt.json", "opencode.js", "LIESMICH.md"):
                (ort / name).unlink()
            for name, text in paket.dateien(quelle, plugin, ort).items():
                (ort / name).write_text(text, "utf-8")

    def einstellungen(self, daten):
        self.konfig.mkdir(parents=True, exist_ok=True)
        (self.konfig / "opencode.json").write_text(json.dumps(daten, indent=2))


@pytest.fixture
def mac(tmp_path):
    return Mac(tmp_path)


def soll():
    return json.loads((WURZEL / "plugins.json").read_text())["version"]


def test_neu_einrichten_pruefen_entfernen(mac):
    assert mac("pruefen").returncode == 1
    fertig = mac("installieren")
    assert fertig.returncode == 0, fertig.stdout + fertig.stderr
    assert "noch nicht geprüft" in fertig.stdout and "benutzt diese Version" not in fertig.stdout
    assert {mac.version(p) for p in PLUGINS} == {soll()}
    assert mac("installieren").returncode == 0 and mac("pruefen").returncode == 0
    assert sorted(d.name for d in mac.konfig.iterdir()) == ["plugins"]
    assert mac("entfernen").returncode == 0
    assert not list(mac.plugins.iterdir()) and len(list((mac.home / ".Trash").iterdir())) == 2
    assert mac("entfernen").returncode == 0


def test_umstieg_und_update_ohne_laufendes_opencode(mac):
    mac.alte_version()
    assert "Veraltet" in mac("pruefen").stdout
    assert mac("installieren").returncode == 0
    assert not (mac.plugins / "skript-werkstatt/mcp.json").exists(), "Reste der alten Version"
    mac.baue("9.0.0")
    assert mac("pruefen").returncode == 1
    assert mac("installieren").returncode == 0 and {mac.version(p) for p in PLUGINS} == {"9.0.0"}


def test_fremder_ordner_bleibt(mac):
    (mac.plugins / "skript-werkstatt").mkdir(parents=True)
    (mac.plugins / "skript-werkstatt/eigenes.js").write_text("x")
    fertig = mac("installieren")
    assert fertig.returncode == 1 and "stammt nicht von hier" in fertig.stdout
    assert not (mac.plugins / "activi-voice").exists()
    assert mac("entfernen").returncode == 0 and (mac.plugins / "skript-werkstatt/eigenes.js").exists()


def test_abbruch_beim_tausch_stellt_den_alten_stand_her(mac):
    """Der zweite Austausch scheitert. Dann muss auch das erste Plugin wieder alt sein."""
    mac.alte_version()
    mac.programm("mv", '#!/bin/bash\n[[ "$1" != */neu/skript-werkstatt ]] || exit 1\nexec /bin/mv "$@"\n')
    fertig = mac("installieren")
    assert fertig.returncode == 1 and "wieder da" in fertig.stdout
    assert {mac.version(p) for p in PLUGINS} == {"1.0.1"}
    assert sorted(d.name for d in mac.konfig.iterdir()) == ["plugins"]


def test_gleichnamiges_wird_nur_gemeldet(mac):
    fremde = [".claude/skills/avi/SKILL.md", ".config/opencode/skills/voice-v3.md", ".config/opencode/skills/tief/voice-ausbau/SKILL.md"]
    fremde.append(".config/opencode/commands/voice-neu.md")
    alter_skill = ".agents/skills/skript-bibliothek/SKILL.md"  # Den räumt einrichten.command selbst weg.
    for name in [*fremde, alter_skill, ".claude/skills/harmlos/SKILL.md", ".claude/skills/harmlos/avi.md"]:
        (mac.home / name).parent.mkdir(parents=True, exist_ok=True)
        (mac.home / name).write_text("x")
    (mac.home / alter_skill).with_name(".aus-skript-bibliothek").touch()
    mac.einstellungen({"commands": {"skript-neu": {"template": "x"}}, "mcp": {"servers": {"skripte": {"type": "local", "command": ["x"]}}}})
    fertig = mac("installieren")
    hinweise = [z for z in fertig.stdout.splitlines() if z.startswith("Hinweis")]
    assert fertig.returncode == 0 and len(hinweise) == 6, fertig.stdout
    assert all(any(name in h for h in hinweise) for name in [*fremde, "„skript-neu“", "„skripte“"])
    assert all((mac.home / name).read_text() == "x" for name in fremde)


def test_ohne_schreibrecht(mac):
    mac.alte_version()
    for ort, was in ((mac.konfig, "installieren"), (mac.plugins, "installieren"), (mac.plugins, "entfernen")):
        ort.chmod(0o555)
        try:
            fertig = mac(was)
        finally:
            ort.chmod(0o755)
        assert fertig.returncode == 1 and "Schreibrecht" in fertig.stdout, fertig.stdout
        assert not fertig.stderr and {mac.version(p) for p in PLUGINS} == {"1.0.1"}


def test_fehlendes_startrecht_wird_repariert(mac):
    skript = mac.plugins / "skript-werkstatt/scripts/skripte-mcp.sh"
    assert mac("installieren").returncode == 0
    skript.chmod(0o644)
    assert mac("pruefen").returncode == 1
    assert mac("installieren").returncode == 0 and os.access(skript, os.X_OK)


def test_passwort_steht_nie_in_der_befehlszeile(mac):
    anmeldung = mac.home / ".local/state/opencode/service.json"
    anmeldung.parent.mkdir(parents=True)
    anmeldung.write_text(json.dumps({"url": "http://127.0.0.1:9", "password": PASSWORT}))
    mac.programm("curl", '#!/bin/bash\necho "$@" >> "$HOME/angaben"\ncat >> "$HOME/eingabe"\nexit 7\n')
    assert "noch nicht geprüft" in mac("installieren").stdout
    assert "/api/debug/location" in (mac.home / "angaben").read_text() and PASSWORT not in (mac.home / "angaben").read_text()
    assert f'user = "opencode:{PASSWORT}"' in (mac.home / "eingabe").read_text()


def test_ohne_opencode(mac):
    (mac.home / ".local/bin/opencode").unlink()
    skript = mac.stand / "programme/opencode/einrichten.sh"
    text = skript.read_text("utf-8")
    skript.write_text(text.replace("/opt/homebrew/bin:/usr/local/bin:", "").replace("-d /Applications", "-d /gibt-es-nicht"), "utf-8")
    assert mac("installieren").returncode == 2 and mac("entfernen").returncode == 2
    shutil.copytree(PAKETE / "activi-voice", mac.plugins / "activi-voice")
    (mac.plugins / "activi-voice/.aus-activi-plugins").touch()
    assert mac("entfernen").returncode == 0 and not (mac.plugins / "activi-voice").exists()


def test_nachsehen_unterscheidet_die_antworten(tmp_path):
    ort = tmp_path / "opencode/plugins/activi-voice"
    shutil.copytree(PAKETE / "activi-voice", ort)
    daten = inhalt("activi-voice")
    skills = [{"id": s["id"], "path": str(ort / s["datei"]), "content": f"Text\n\n<!-- {daten['kennung']} -->"} for s in daten["skills"]]
    alt = [s | {"content": "Text\n\n<!-- activi-voice 2.0.0 alt -->"} for s in skills]
    eintrag = {"source": {"type": "local", "path": str(ort)}, "state": {"status": "active"}}
    kaputt = eintrag | {"state": {"status": "failed", "error": "Grund"}}

    def sieh(plugins, skills, mcp="connected"):
        antworten = {"plugin": plugins, "skill": skills, "mcp": [{"name": "skripte", "status": {"status": mcp}}]}
        for name, antwort in antworten.items():
            (tmp_path / name).write_text(json.dumps({"data": antwort}, ensure_ascii=False), "utf-8")
        befehl = ["osascript", "-l", "JavaScript", HIER / "nachsehen.js", tmp_path, ort]
        return subprocess.run(befehl, capture_output=True, text=True, timeout=30).stdout.splitlines()

    assert sieh([eintrag], skills) == ["aktiv activi-voice"]
    assert sieh([eintrag], skills, "failed") == ["aktiv activi-voice", "suche-aus"]
    assert sieh([], []) == sieh([eintrag], alt) == sieh([eintrag], skills[1:]) == ["wartet activi-voice"]
    fremd = skills[0] | {"path": "/woanders/SKILL.md", "content": "x"}
    assert sieh([eintrag], [fremd, *skills[1:]]) == ["aktiv activi-voice", "verdeckt /woanders/SKILL.md"]
    assert sieh([kaputt, eintrag], alt) == ["fehler activi-voice: Grund"]


# --- Startdatei mit nachgestelltem OpenCode

NACHGESTELLT = """
import plugin from "./opencode.js"
const skills = [], befehle = [], mcp = new Map(JSON.parse(process.argv[2])), gesendet = []
await plugin.setup({
  skill: { transform: async (f) => f({ add: (s) => skills.push(s) }) },
  command: { transform: async (f) => f({ add: (b) => befehle.push(b) }) },
  mcp: { transform: async (f) => f({ get: (n) => mcp.get(n), set: (n, w) => mcp.set(n, w) }) },
  session: { prompt: async (p) => gesendet.push(p) },
})
const prompt = { text: "Obsthof Müller", files: ["bild"], skills: [{ id: "vom-nutzer" }] }
for (const b of befehle) await b.execute({ sessionID: "s1", prompt, delivery: "queue" })
console.log(JSON.stringify({ skills, befehle: befehle.map((b) => b.name), mcp: Object.fromEntries(mcp), gesendet }))
"""


@pytest.mark.parametrize("plugin", PLUGINS)
def test_startdatei(plugin, tmp_path):
    if not (node := shutil.which("node")):
        pytest.skip("node ist nicht installiert")
    ort = tmp_path.resolve() / plugin
    shutil.copytree(PAKETE / plugin, ort)
    sdk = ort / "node_modules/@opencode/plugin"
    sdk.mkdir(parents=True)
    (sdk / "package.json").write_text('{"type": "module", "exports": "./index.js"}')
    (sdk / "index.js").write_text("export const Plugin = { define: (plugin) => plugin }\n")
    (ort / "nachgestellt.mjs").write_text(NACHGESTELLT, "utf-8")

    def starte(mcp):
        fertig = subprocess.run([node, ort / "nachgestellt.mjs", json.dumps(mcp)], capture_output=True, text=True, timeout=30)
        assert fertig.returncode == 0, fertig.stderr
        return json.loads(fertig.stdout)

    daten, ergebnis = inhalt(plugin), starte([])
    assert [s["id"] for s in ergebnis["skills"]] == [s["id"] for s in daten["skills"]]
    assert all(s["content"].endswith(f"<!-- {daten['kennung']} -->") for s in ergebnis["skills"])
    assert ergebnis["befehle"] == [b["name"] for b in daten["befehle"]]
    for befehl, prompt in zip(daten["befehle"], ergebnis["gesendet"], strict=True):
        assert prompt == {
            "sessionID": "s1",
            "delivery": "queue",
            "files": ["bild"],
            "text": f"{befehl['text']}\n\nObsthof Müller",
            "skills": [{"id": "vom-nutzer"}, {"id": befehl["skill"]}],
        }
    eigener = {"type": "remote", "url": "https://beispiel.invalid"}
    assert starte([["skripte", eigener]])["mcp"] == {"skripte": eigener}
    if plugin == "skript-werkstatt":
        start = {"type": "local", "command": [str(ort / "scripts/skripte-mcp.sh")], "protocol": "legacy"}
        assert ergebnis["mcp"] == {"skripte": start} and os.access(start["command"][0], os.X_OK)


# --- Echter Server, nur abgefragt


class Server:
    def __init__(self, mac):
        self.mac = mac
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.url = f"http://127.0.0.1:{self.port}"
        sperre = {n: "1" for n in ("OPENCODE_DISABLE_FREE_MODELS", "OPENCODE_DISABLE_MODELS_FETCH", "OPENCODE_DISABLE_AUTOUPDATE")}
        kein_internet = {"HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9", "NO_PROXY": "127.0.0.1"}
        umgebung = mac.sicher() | sperre | kein_internet | {"OPENCODE_PASSWORD": PASSWORT}
        with (mac.ort / "server.log").open("w") as protokoll:
            befehl = [OPENCODE, "serve", "--hostname", "127.0.0.1", "--port", str(self.port), "--print-logs"]
            self.prozess = subprocess.Popen(befehl, env=umgebung, cwd=mac.home, stdout=protokoll, stderr=protokoll)
        # So meldet sich sonst der Hintergrunddienst an. Damit findet der Einrichter diesen Server und nie den des Nutzers.
        anmeldung = mac.home / ".local/state/opencode/service.json"
        anmeldung.parent.mkdir(parents=True, exist_ok=True)
        anmeldung.write_text(json.dumps({"id": "test", "url": self.url, "pid": self.prozess.pid, "password": PASSWORT}))

    def offene_orte(self):
        return self.hole("debug/location")

    def frage(self, was):
        return self.hole(f"{was}?" + urllib.parse.urlencode({"location[directory]": self.mac.konfig}))["data"]

    def hole(self, pfad):
        kopf = {"Authorization": "Basic " + b64encode(f"opencode:{PASSWORT}".encode()).decode()}
        with urllib.request.urlopen(urllib.request.Request(f"{self.url}/api/{pfad}", headers=kopf), timeout=10) as antwort:
            return json.load(antwort)

    def warte(self, was, bedingung, sekunden=20):
        ende, antwort = time.monotonic() + sekunden, None
        while time.monotonic() < ende:
            try:
                antwort = self.frage(was)
                if bedingung(antwort):
                    return antwort
            except OSError:
                pass
            time.sleep(0.5)
        raise AssertionError(f"{was}: {str(antwort)[:1500]}")

    def skills(self):
        return {s["id"]: s for s in self.frage("skill") if "/plugins/" in s["path"]}


@pytest.fixture
def leerer_server(mac):
    """Läuft, hat aber noch keinen Arbeitsort offen."""
    if not OPENCODE:
        pytest.skip("OpenCode ist nicht installiert")
    mac.alte_version()
    mac.programm("skripte", FALSCHE_BIBLIOTHEK)
    laeuft = Server(mac)
    try:
        ende = time.monotonic() + 20
        while True:
            try:
                laeuft.offene_orte()
                break
            except OSError:
                assert time.monotonic() < ende, (mac.ort / "server.log").read_text()[-1500:]
                time.sleep(0.2)
        yield laeuft
    finally:
        laeuft.prozess.terminate()
        laeuft.prozess.wait(10)


@pytest.fixture
def server(leerer_server):
    leerer_server.warte("skill", lambda d: sum("/plugins/" in s["path"] for s in d) == 11)
    return leerer_server


def mcp(erwartet):
    return lambda d: [(m["name"], m["status"]["status"]) for m in d] == [("skripte", erwartet)]


def test_nachpruefung_oeffnet_keinen_arbeitsort(mac, leerer_server):
    assert leerer_server.offene_orte() == []
    fertig = mac("installieren")
    assert fertig.returncode == 0 and "noch nicht geprüft" in fertig.stdout
    assert leerer_server.offene_orte() == []


def test_umstieg_im_laufenden_opencode(mac, server):
    assert not BEFEHLE & {b["name"] for b in server.frage("command")}
    fertig = mac("installieren")
    assert fertig.returncode == 0 and GELADEN in fertig.stdout, fertig.stdout + fertig.stderr
    assert set(server.skills()) == {d.parent.name for d in SKILLS}
    assert BEFEHLE <= {b["name"] for b in server.frage("command")}
    server.warte("mcp", mcp("connected"))
    fertig = mac("pruefen")
    assert GELADEN in fertig.stdout and "Hinweis" not in fertig.stdout

    # Nur die Startdatei ist neu, kein Skill-Text. Auch dann muss der neue Stand geladen sein, bevor er gemeldet wird.
    start = mac.stand / "programme/opencode/opencode.js"
    start.write_text(start.read_text("utf-8").replace("description: beschreibung,\n", 'description: "Neu: " + beschreibung,\n'), "utf-8")
    mac.baue("9.0.0")
    assert GELADEN in mac("installieren").stdout
    assert all(b["description"].startswith("Neu: ") for b in server.frage("command") if b["name"] in BEFEHLE)

    assert mac("entfernen").returncode == 0
    server.warte("skill", lambda d: not any("/plugins/" in s["path"] for s in d))
    assert not BEFEHLE & {b["name"] for b in server.frage("command")} and not server.frage("mcp")

    # Fehlt die Skript-Bibliothek, scheitert nur die Suche. Die Skills sind trotzdem da.
    mac.programm("skripte", "#!/bin/bash\nexit 1\n")
    assert GELADEN in mac("installieren").stdout
    server.warte("mcp", mcp("failed"))
    assert len(server.skills()) == 11 and "Die Skript-Suche läuft nicht" in mac("pruefen").stdout


@pytest.mark.parametrize("kaputt", ["export default {\n", 'export default { id: "skript-werkstatt", setup() { throw new Error("kaputt") } }\n'])
def test_kaputte_startdatei_wird_zurueckgenommen(mac, server, kaputt):
    """Nur opencode.js ist kaputt. Die Version davor ist die eigene, nicht 1.0.1, damit sich die Skill-Texte nicht unterscheiden."""
    assert GELADEN in mac("installieren").stdout
    (mac.stand / "programme/opencode/opencode.js").write_text(kaputt)
    mac.baue("9.0.0")
    fertig = mac("installieren")
    assert fertig.returncode == 1 and "nicht laden kann" in fertig.stdout and "wieder da" in fertig.stdout, fertig.stdout
    assert {mac.version(p) for p in PLUGINS} == {soll()}
    server.warte("plugin", lambda d: [p["state"]["status"] for p in d if p["source"].get("type") == "local"] == ["active"] * 2)
    server.warte("skill", lambda d: sum("/plugins/" in s["path"] for s in d) == 11)


def test_unlesbarer_skill_faellt_einzeln_aus(mac, server):
    assert GELADEN in mac("installieren").stdout
    ort = mac.plugins / "skript-werkstatt"
    (ort / "skills/skripte-bauen/SKILL.md").chmod(0)
    (ort / "inhalt.json").write_text(json.dumps(inhalt("skript-werkstatt")))  # Stößt das Neuladen an.
    server.warte("skill", lambda d: sum("/plugins/" in s["path"] for s in d) == 10)
    assert BEFEHLE - {b["name"] for b in server.frage("command")} == {"skript-neu"}


def test_ausgeschaltet_bleibt_aus(mac, server):
    mac.einstellungen({"plugins": ["-skript-werkstatt"]})
    server.warte("skill", lambda d: sum("/plugins/" in s["path"] for s in d) == 7)
    beginn = time.monotonic()
    fertig = mac("installieren")
    assert fertig.returncode == 0 and "skript-werkstatt ist da, aber von dir ausgeschaltet. Das bleibt so." in fertig.stdout, fertig.stdout
    assert "benutzt diese Version: activi-voice\n" in fertig.stdout and "neu starten" not in fertig.stdout
    assert time.monotonic() - beginn < 15
    assert not any("skript-werkstatt" in s["path"] for s in server.skills().values())

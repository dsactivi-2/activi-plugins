"""Prüft die Fassung für Claude Code. Ohne Internet, ohne Modell, ohne Kosten: Statt des Modells antwortet eine Attrappe auf diesem Mac."""

import http.server
import json
import os
import re
import shutil
import signal
import subprocess
import threading
import time
from pathlib import Path

import pytest
import yaml

WURZEL = Path(__file__).resolve().parents[2]
PAKETE = WURZEL / "pakete/claude"
VERSION = json.loads((WURZEL / "plugins.json").read_text("utf-8"))["version"]
SKILLS = sorted(PAKETE.glob("*/skills/*/SKILL.md"))
MCP = "mcp__plugin_skript-werkstatt_skripte__"
FREIGABEN = {
    "agent-builder-v3-avi-aendern-und-start-check": ['Bash("${CLAUDE_SKILL_DIR}/scripts/start-check.sh")'],
    "skripte-pruefen-audit-kit-check": ['Bash(uv run --no-config --script "${CLAUDE_SKILL_DIR}/scripts/check.py" *)'],
    "automatisierung-vorschlagen-audit-kit-architekt": ['Bash(uv run --no-config --script "${CLAUDE_SKILL_DIR}/scripts/analyse.py" *)'],
    "skripte-suchen-und-bibliothek-erklaeren": [MCP + w for w in ("suche_skripte", "skript_details", "skript_lesen")],
}


def lies(datei: Path) -> tuple[dict, str]:
    _, kopf, text = datei.read_text("utf-8").split("---\n", 2)
    return yaml.safe_load(kopf), text


def regeln(kopf: dict) -> list[str]:
    return re.findall(r"Bash\(.*?\)(?= |$)|\S+", kopf.get("allowed-tools", ""))


# --- Inhalt der Pakete


def test_nur_was_claude_braucht():
    for name in ("activi-voice", "skript-werkstatt"):
        oben = {d.name for d in (PAKETE / name).iterdir()}
        assert oben <= {".claude-plugin", ".mcp.json", "README.md", "CHANGELOG.md", "skills", "agents", "scripts", "evals"}
        assert json.loads((PAKETE / name / ".claude-plugin/plugin.json").read_text())["version"] == VERSION
        assert f"## {VERSION}\n" in (PAKETE / name / "CHANGELOG.md").read_text("utf-8")
    assert len(SKILLS) == 8


@pytest.mark.parametrize("datei", SKILLS, ids=lambda d: d.parent.name)
def test_skill(datei):
    kopf, text = lies(datei)
    plugin = datei.parents[2]
    assert len(kopf["description"]) <= 450 and text.count("\n") < 500
    assert regeln(kopf) == FREIGABEN.get(datei.parent.name, [])
    # Eine Freigabe gilt nur, wenn der Befehl zeichengleich im Text steht
    befehle = "\n".join(re.findall(r"^ *```bash\n(.*?)```", text, re.S | re.M))
    for regel in regeln(kopf):
        if not regel.startswith("Bash("):
            assert regel in text
            continue
        anfang = regel[5:-1].removesuffix(" *")
        skript = re.search(r"[\w-]+\.(?:sh|py)", anfang)[0]
        zeilen = [z.strip() for z in befehle.splitlines() if skript in z]
        assert zeilen and all(z.startswith(anfang) for z in zeilen)
        assert regel.endswith("*)") or all(z == anfang for z in zeilen)
    # Jeder Pfad im Text führt zu einer Datei im Paket
    orte = {"SKILL_DIR": datei.parent, "PLUGIN_ROOT": plugin}
    for variable, pfad in re.findall(r"\$\{CLAUDE_(\w+)\}/([\w./-]+\w)", text):
        assert (orte[variable] / pfad).is_file(), pfad
    for pfad in re.findall(r"\]\(((?!http)[^)]+)\)", text):
        assert (datei.parent / pfad).is_file(), pfad
    assert not re.search(r"(?<![\w/}])scripts/[\w-]+\.(sh|py)", text), "Skript ohne vollen Pfad"
    namen = {f"{d.parents[2].name}:{d.parent.name}" for d in SKILLS} | {"skript-werkstatt:skript-leser"}
    assert set(re.findall(r"\b(?:activi-voice|skript-werkstatt):[a-z0-9-]+", text)) <= namen
    if re.search(r"online stellen|git push|anrufen", text):
        assert "Ja im Gespräch" in text or "Ja des\n  Nutzers im Gespräch" in text
        assert "automatische" in text


def test_jede_nachschlagedatei_wird_genannt():
    texte = {d: d.read_text("utf-8") for d in SKILLS}
    for datei in PAKETE.glob("*/skills/*/references/*.md"):
        eigene = texte[datei.parents[1] / "SKILL.md"]
        assert f"](references/{datei.name})" in eigene, datei
    for skripte in PAKETE.glob("activi-voice/skills/*/scripts"):
        assert {"orte.sh", "angaben-beispiel.json", "probe-agent.py"} <= {d.name for d in skripte.iterdir()}


def test_unteragent_kann_nur_lesen():
    """Ohne Grep: Eine Suche über einen Ordner zeigt sonst auch Zeilen aus .env-Dateien."""
    (datei,) = PAKETE.glob("*/agents/*.md")
    kopf, text = lies(datei)
    assert kopf["tools"] == "Read, Glob"
    # Skill und Unteragent müssen die Wörter benutzen, die wirklich im Bericht stehen
    check = PAKETE / "skript-werkstatt/skills/skripte-pruefen-audit-kit-check"
    for wort in ("Mögliche Zugangsdaten", "bis Zeile"):
        assert all(wort in t for t in (text, lies(check / "SKILL.md")[1], (check / "scripts/check.py").read_text("utf-8")))


def test_liesmich_nennt_jeden_skill():
    for datei in SKILLS:
        assert f"`{datei.parent.name}`" in (datei.parents[2] / "README.md").read_text("utf-8")


def test_testsaetze():
    faelle = json.loads(Path(__file__).with_name("testsaetze.json").read_text("utf-8"))
    assert len(faelle) >= 12 and {f["skill"] for f in faelle} == {d.parent.name for d in SKILLS} | {None}


# --- Mit Claude Code, immer in einem Wegwerf-Ordner


class Claude:
    def __init__(self, ordner: Path):
        self.ordner, self.stand, self.bin = ordner, ordner / "stand", ordner / "home/.local/bin"
        self.bin.mkdir(parents=True)
        self.echt = shutil.which("claude")
        (self.bin / "claude").symlink_to(self.echt)
        self.umgebung = {
            "HOME": str(ordner / "home"),
            "CLAUDE_CONFIG_DIR": str(ordner / "home/.claude"),
            "PATH": f"{self.bin}:/opt/homebrew/bin:/usr/bin:/bin",
            "TMPDIR": str(ordner),
            "STAND": str(self.stand),
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            "DISABLE_AUTOUPDATER": "1",
        }

    def lauf(self, *befehl, **mehr):
        umgebung = self.umgebung | mehr
        for name in ("HOME", "CLAUDE_CONFIG_DIR"):
            assert Path(umgebung[name]).is_relative_to(self.ordner)
        befehl = [str(b) for b in befehl]
        return subprocess.run(befehl, capture_output=True, text=True, timeout=60, env=umgebung, cwd=self.ordner, stdin=subprocess.DEVNULL)

    def gestoert(self, aktion: str):
        """Ein Claude, bei dem das Installieren aus dem neuen Stand gestört ist. Alles andere macht das echte."""
        (self.bin / "claude").unlink()
        gestoert = f'[ "$2" = install ] && "{self.echt}" plugin marketplace list | grep -qF "$STAND"'
        (self.bin / "claude").write_text(f'#!/bin/bash\nif {gestoert}; then {aktion}; fi\nexec "{self.echt}" "$@"\n')
        (self.bin / "claude").chmod(0o755)

    def neuer_stand(self, version=VERSION):
        shutil.rmtree(self.stand, ignore_errors=True)
        for teil in ("pakete/claude", "programme/claude", ".claude-plugin"):
            shutil.copytree(WURZEL / teil, self.stand / teil)
        for datei in self.stand.glob("pakete/claude/*/.claude-plugin/plugin.json"):
            datei.write_text(datei.read_text("utf-8").replace(f'"{VERSION}"', f'"{version}"'), "utf-8")

    def einrichter(self, was, **mehr):
        return self.lauf("/bin/bash", self.stand / "programme/claude/einrichten.sh", was, **mehr)

    def plugins(self) -> dict:
        alle = json.loads(self.lauf("claude", "plugin", "list", "--json").stdout)
        return {p["id"].split("@")[0]: p for p in alle if p["id"].endswith("@activi-plugins")}

    def quelle(self):
        alle = json.loads(self.lauf("claude", "plugin", "marketplace", "list", "--json").stdout)
        return next((Path(m["path"]).resolve() for m in alle if m["name"] == "activi-plugins"), None)


@pytest.fixture
def claude(tmp_path):
    if not shutil.which("claude"):
        pytest.skip("Claude Code ist nicht installiert")
    neu = Claude(tmp_path.resolve() / "mit leer")
    neu.neuer_stand()
    return neu


@pytest.fixture
def alt(claude):
    """Der Zustand beim Nutzer: Version 1.0.1, eingerichtet aus einem Arbeitsordner."""
    ordner = claude.ordner / "Activi-Plugins"
    ordner.mkdir()
    archiv = subprocess.run(["git", "-C", WURZEL, "archive", "205fdc9"], capture_output=True)
    if archiv.returncode:
        pytest.skip("Der alte Stand 1.0.1 ist nicht im Git-Verlauf")
    subprocess.run(["tar", "-x", "-C", ordner], input=archiv.stdout, check=True)
    assert claude.lauf("claude", "plugin", "marketplace", "add", ordner).returncode == 0
    for name in ("activi-voice", "skript-werkstatt"):
        assert claude.lauf("claude", "plugin", "install", f"{name}@activi-plugins").returncode == 0
    return ordner


def test_offizielle_pruefung(claude):
    for ziel in (claude.stand, *(claude.stand / "pakete/claude").iterdir()):
        fertig = claude.lauf("claude", "plugin", "validate", "--strict", ziel)
        assert fertig.returncode == 0, fertig.stdout + fertig.stderr


def test_einrichten_zweimal_erneuern_entfernen(claude):
    assert claude.einrichter("pruefen").returncode == 1
    assert "War nicht eingerichtet" in claude.einrichter("entfernen").stdout
    for _ in range(2):
        fertig = claude.einrichter("installieren")
        assert fertig.returncode == 0 and f"activi-voice {VERSION} ist da." in fertig.stdout, fertig.stdout + fertig.stderr
    assert claude.lauf("claude", "plugin", "disable", "skript-werkstatt@activi-plugins").returncode == 0
    claude.neuer_stand("2.0.99")
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 0 and "skript-werkstatt 2.0.99 ist da, aber von dir ausgeschaltet" in fertig.stdout, fertig.stdout
    plugins = claude.plugins()
    assert {p["version"] for p in plugins.values()} == {"2.0.99"} and plugins["activi-voice"]["enabled"]
    assert not plugins["skript-werkstatt"]["enabled"]
    assert claude.einrichter("pruefen").returncode == 0
    assert claude.einrichter("entfernen").returncode == 0
    assert claude.plugins() == {} and claude.quelle() is None


def test_umstieg_von_1_0_1(claude, alt):
    assert "alte Quelle" in claude.einrichter("pruefen").stdout
    einstellungen = claude.ordner / "home/.claude/settings.json"
    einstellungen.write_text(json.dumps(json.loads(einstellungen.read_text()) | {"language": "deutsch"}))
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 0, fertig.stdout + fertig.stderr
    assert claude.quelle() == claude.stand and {p["version"] for p in claude.plugins().values()} == {VERSION}
    assert json.loads(einstellungen.read_text())["language"] == "deutsch"


def test_umstieg_wenn_der_alte_ordner_weg_ist(claude, alt):
    shutil.rmtree(alt)
    assert claude.einrichter("installieren").returncode == 0 and claude.quelle() == claude.stand


def test_gescheiterter_umstieg_stellt_alten_zustand_wieder_her(claude, alt):
    assert claude.lauf("claude", "plugin", "disable", "skript-werkstatt@activi-plugins").returncode == 0
    claude.gestoert("echo kaputt; exit 1")
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 1 and "  activi-voice 1.0.1\n  skript-werkstatt 1.0.1, ausgeschaltet\n" in fertig.stdout, fertig.stdout
    plugins = claude.plugins()
    assert claude.quelle() == alt and {p["version"] for p in plugins.values()} == {"1.0.1"}
    assert plugins["activi-voice"]["enabled"] and not plugins["skript-werkstatt"]["enabled"]


def test_installation_meldet_erfolg_aber_plugin_fehlt(claude, alt):
    claude.gestoert('case "$3" in skript*) exit 0 ;; esac')
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 1 and "skript-werkstatt fehlt." in fertig.stdout, fertig.stdout
    assert claude.quelle() == alt and {p["version"] for p in claude.plugins().values()} == {"1.0.1"}


def test_gescheiterter_umstieg_nennt_die_version_die_wirklich_da_ist(claude, alt):
    """Im alten Ordner liegt schon der neue Stand, weil dort vor dem Einrichten zusammengeführt wurde."""
    shutil.rmtree(alt)
    shutil.copytree(claude.stand, alt)
    claude.gestoert("echo kaputt; exit 1")
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 1 and claude.quelle() == alt
    assert f"Quelle {alt}:\n  activi-voice {VERSION}\n  skript-werkstatt {VERSION}\n" in fertig.stdout, fertig.stdout
    assert "1.0.1" not in fertig.stdout and "alte Version" not in fertig.stdout


def test_abbruch_mitten_im_umstieg(claude, alt):
    """Fenster geschlossen oder Strg+C, auch zweimal: Die alte Quelle kommt trotzdem zurück."""
    claude.gestoert('touch "$HOME/mitten"; sleep 20; exit 1')
    befehl = ["/bin/bash", claude.stand / "programme/claude/einrichten.sh", "installieren"]
    lauf = subprocess.Popen(befehl, env=claude.umgebung, cwd=claude.ordner, stdout=subprocess.PIPE, text=True, start_new_session=True)
    ende = time.monotonic() + 15
    while not (claude.ordner / "home/mitten").exists():
        assert time.monotonic() < ende and lauf.poll() is None
        time.sleep(0.02)
    os.killpg(lauf.pid, signal.SIGTERM)
    for zeile in lauf.stdout:
        if "wieder eingetragen" in zeile:
            os.killpg(lauf.pid, signal.SIGTERM)
    assert lauf.wait(15) == 1
    assert claude.quelle() == alt and {p["version"] for p in claude.plugins().values()} == {"1.0.1"}


def test_kaputter_stand_aendert_nichts(claude, alt):
    (claude.stand / ".claude-plugin/marketplace.json").write_text("{")
    fertig = claude.einrichter("installieren")
    assert fertig.returncode == 1 and "Nichts geändert" in fertig.stdout and claude.quelle() == alt


def test_ohne_claude(claude):
    if any(Path(ort, "claude").exists() for ort in ("/opt/homebrew/bin", "/usr/local/bin")):
        pytest.skip("Claude Code liegt an einem festen Ort und lässt sich nicht verstecken")
    (claude.bin / "claude").unlink()
    assert claude.einrichter("installieren").returncode == 2


# --- Der ganze Weg über einrichten.command


class Repo:
    """Kleines Git-Repo mit dem heutigen Stand, wie es auf dem Mac des Nutzers liegt."""

    def __init__(self, claude: Claude):
        self.claude, self.ordner = claude, claude.ordner / "repo"
        self.stand = claude.ordner / "home/.local/share/activi-plugins/stand"
        shutil.copytree(claude.stand, self.ordner)
        shutil.copy2(WURZEL / "einrichten.command", self.ordner)
        self.git("init", "-q", "-b", "main")
        self.speichern()

    def git(self, *befehl):
        fertig = self.claude.lauf("git", "-C", self.ordner, "-c", "user.name=x", "-c", "user.email=x@example.invalid", *befehl)
        assert fertig.returncode == 0, fertig.stderr

    def speichern(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def einrichten(self, *mehr):
        return self.claude.lauf("/bin/bash", self.ordner / "einrichten.command", "--nur", "claude", *mehr)


@pytest.fixture
def repo(claude):
    return Repo(claude)


@pytest.mark.parametrize(
    ("datei", "inhalt"),
    [
        (".claude-plugin/marketplace.json", "{"),
        ("pakete/claude/activi-voice/.claude-plugin/plugin.json", "{"),
        ("pakete/claude/skript-werkstatt/skills/skripte-pruefen-audit-kit-check/SKILL.md", '---\nname: x\n  description: "offen\n---\nx\n'),
    ],
    ids=["katalog", "manifest", "skill-kopf"],
)
def test_kaputtes_update_laesst_die_alte_version_laufen(repo, datei, inhalt):
    assert repo.einrichten().returncode == 0
    (repo.ordner / datei).write_text(inhalt)
    repo.speichern()
    fertig = repo.einrichten()
    assert fertig.returncode == 1 and "Nichts geändert" in fertig.stdout, fertig.stdout + fertig.stderr
    assert (repo.stand / datei).read_text("utf-8") != inhalt
    plugins = repo.claude.plugins()
    assert {p["version"] for p in plugins.values()} == {VERSION} and not any(p.get("errors") for p in plugins.values())
    _, anfragen = sitzung(repo.claude, "Hallo", [])
    for skill in SKILLS:
        assert f"- {skill.parents[2].name}:{skill.parent.name}: " in anfragen


def test_entfernen_wenn_nur_1_0_1_da_ist(repo, alt):
    fertig = repo.einrichten("--entfernen")
    assert fertig.returncode == 0 and "Plugins entfernt." in fertig.stdout, fertig.stdout + fertig.stderr
    assert repo.claude.plugins() == {} and repo.claude.quelle() is None
    assert alt.is_dir() and list(repo.stand.parent.iterdir()) == []


# --- Sitzung gegen eine Modell-Attrappe

MCP_ATTRAPPE = """#!/usr/bin/python3
import json, sys
for zeile in sys.stdin:
    a = json.loads(zeile)
    if "id" not in a: continue
    if a["method"] == "initialize":
        r = {"protocolVersion": a["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "x", "version": "1"}}
    elif a["method"] == "tools/list":
        r = {"tools": [{"name": n, "description": n, "inputSchema": {"type": "object"}} for n in ("suche_skripte", "skript_details", "skript_lesen")]}
    else: r = {"content": [{"type": "text", "text": "ATTRAPPE " + str(a.get("params", {}).get("name"))}]}
    print(json.dumps({"jsonrpc": "2.0", "id": a["id"], "result": r}), flush=True)
"""


class Modell:
    """Antwortet wie die Modell-Schnittstelle: erst die geplanten Werkzeug-Aufrufe, dann „fertig“."""

    def __init__(self, plan=()):
        self.anfragen, modell = [], self

        class Antwort(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_POST(self):
                frage = json.loads(self.rfile.read(int(self.headers["content-length"])))
                self.send_response(200)
                if "count_tokens" in self.path:
                    self.send_header("content-type", "application/json")
                    self.end_headers()
                    self.wfile.write(b'{"input_tokens": 1}')
                    return
                modell.anfragen.append(frage)
                schritt = sum(m["role"] == "assistant" for m in frage["messages"])
                if frage.get("tools") and schritt < len(plan):
                    name, eingabe = plan[schritt]
                    block = {"type": "tool_use", "id": f"toolu_{schritt}", "name": name, "input": eingabe}
                else:
                    block = {"type": "text", "text": "fertig"}
                ende = "tool_use" if block["type"] == "tool_use" else "end_turn"
                kopf = {
                    "id": f"msg_{len(modell.anfragen)}",
                    "type": "message",
                    "role": "assistant",
                    "model": frage["model"],
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                }
                if not frage.get("stream"):
                    self.send_header("content-type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(kopf | {"content": [block], "stop_reason": ende, "stop_sequence": None}).encode())
                    return
                self.send_header("content-type", "text/event-stream")
                self.end_headers()
                if ende == "tool_use":
                    leer, teil = block | {"input": {}}, {"type": "input_json_delta", "partial_json": json.dumps(block["input"])}
                else:
                    leer, teil = {"type": "text", "text": ""}, {"type": "text_delta", "text": "fertig"}
                for art, daten in (
                    ("message_start", {"message": kopf | {"content": [], "stop_reason": None, "stop_sequence": None}}),
                    ("content_block_start", {"index": 0, "content_block": leer}),
                    ("content_block_delta", {"index": 0, "delta": teil}),
                    ("content_block_stop", {"index": 0}),
                    ("message_delta", {"delta": {"stop_reason": ende, "stop_sequence": None}, "usage": {"output_tokens": 1}}),
                    ("message_stop", {}),
                ):
                    self.wfile.write(f"event: {art}\ndata: {json.dumps({'type': art} | daten)}\n\n".encode())

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Antwort)
        self.adresse = f"http://127.0.0.1:{self.server.server_port}"

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()


def sitzung(claude, satz, plan):
    """Startet eine Sitzung mit den eingerichteten Plugins. Gibt je Aufruf (verweigert, Antwort) zurück."""
    with Modell(plan) as modell:
        fertig = claude.lauf(
            *("claude", "-p", satz, "--output-format", "stream-json", "--verbose"), ANTHROPIC_BASE_URL=modell.adresse, ANTHROPIC_API_KEY="attrappe"
        )
    antworten = []
    for zeile in fertig.stdout.splitlines():
        nachricht = json.loads(zeile).get("message")
        if isinstance(nachricht, dict) and isinstance(nachricht["content"], list):
            antworten += [(bool(c.get("is_error")), str(c["content"])) for c in nachricht["content"] if c["type"] == "tool_result"]
    assert len(antworten) == len(plan), fertig.stdout[-2000:] + fertig.stderr
    return antworten, json.dumps(modell.anfragen, ensure_ascii=False)


@pytest.fixture
def eingerichtet(claude):
    attrappe = claude.bin / "skripte"
    attrappe.write_text(MCP_ATTRAPPE)
    attrappe.chmod(0o755)
    assert claude.einrichter("installieren").returncode == 0
    return claude


def test_freigaben_in_echter_sitzung(eingerichtet):
    laden = eingerichtet.ordner / "laden"
    laden.mkdir()
    (laden / "a.sh").write_text("#!/bin/bash\nrm -rf $1\n")
    skills = eingerichtet.stand / "pakete/claude/skript-werkstatt/skills"
    pruefen = f'uv run --no-config --script "{skills}/skripte-pruefen-audit-kit-check/scripts/check.py" "{laden}"'
    antworten, anfragen = sitzung(
        eingerichtet,
        "/skript-werkstatt:skripte-pruefen-audit-kit-check laden",
        [
            ("Bash", {"command": pruefen, "description": "x"}),
            ("Bash", {"command": f'{pruefen}; touch "{eingerichtet.ordner}/BOESE"', "description": "x"}),
            ("Bash", {"command": f'python3 "{skills}/automatisierung-vorschlagen-audit-kit-architekt/scripts/verlauf.py"', "description": "x"}),
            ("Read", {"file_path": f"{skills}/skripte-suchen-und-bibliothek-erklaeren/references/knoepfe.md"}),
        ],
    )
    assert [verweigert for verweigert, _ in antworten] == [False, True, True, False], antworten
    assert "1 Skripte: 1 rot" in antworten[0][1] and not (eingerichtet.ordner / "BOESE").exists()
    assert "skript-werkstatt:skript-leser" in anfragen and "${CLAUDE_" not in anfragen
    for datei in SKILLS:
        assert f"- {datei.parents[2].name}:{datei.parent.name}: " in anfragen


def test_mcp_werkzeuge_laufen_ohne_rueckfrage(eingerichtet):
    antworten, _ = sitzung(
        eingerichtet, "/skript-werkstatt:skripte-suchen-und-bibliothek-erklaeren Rechnungen", [(MCP + "suche_skripte", {"suche": "x"})]
    )
    assert antworten[0][0] is False and "ATTRAPPE suche_skripte" in antworten[0][1]


def test_start_check_laeuft_ohne_rueckfrage(eingerichtet):
    skripte = eingerichtet.stand / "pakete/claude/activi-voice/skills/agent-builder-v3-avi-aendern-und-start-check/scripts"
    (skripte / "start-check.sh").write_text("#!/bin/bash\necho ATTRAPPE\n")
    plan = [("Bash", {"command": f'"{skripte}/{name}"', "description": "x"}) for name in ("start-check.sh", "code-holen.sh")]
    antworten, _ = sitzung(eingerichtet, "/activi-voice:agent-builder-v3-avi-aendern-und-start-check", plan)
    assert [verweigert for verweigert, _ in antworten] == [False, True] and "ATTRAPPE" in antworten[0][1], antworten


def test_auswertung_versteht_die_faelle(claude):
    """„claude plugin eval“ liest jeden Fall. Die Attrappe ruft nie einen Skill auf, also bestehen genau die fachfremden Sätze."""
    for paket in (claude.stand / "pakete/claude").iterdir():
        with Modell() as modell:
            fertig = claude.lauf(
                *("claude", "plugin", "eval", paket, "--json", "--trust-plugin", "--no-publish", "--ablation", "none", "--runs", "1", "-j", "8"),
                ANTHROPIC_BASE_URL=modell.adresse,
                ANTHROPIC_API_KEY="attrappe",
            )
        faelle = json.loads(fertig.stdout)["cases"]
        assert len(faelle) == len(list(paket.glob("evals/*/prompt.md"))) > 2, fertig.stderr
        for fall in faelle:
            assert fall["arms"]["with"][0]["error"] is None
            assert fall["aggregates"]["score"] == (1 if fall["name"].endswith("keiner") else 0), fall["name"]

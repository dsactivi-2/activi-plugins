"""Prüft die Codex-Fassung ohne Internet, ohne Anmeldung und ohne Modell. Codex läuft nur mit eigenem HOME in Wegwerf-Ordnern."""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

WURZEL = Path(__file__).resolve().parents[2]
HIER = WURZEL / "programme/codex"
PAKETE = WURZEL / "pakete/codex"
QUELLE = json.loads((WURZEL / "plugins.json").read_text("utf-8"))
PLUGINS = [p["name"] for p in QUELLE["plugins"]]
SKILLS = {f"{d.parents[2].name}:{d.parent.name}": d for d in sorted(PAKETE.glob("*/skills/*/SKILL.md"))}
APP = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"
CODEX = shutil.which("codex") or (APP if Path(APP).exists() else None)
mit_codex = pytest.mark.skipif(not CODEX, reason="Codex ist nicht installiert")
mit_sandbox = pytest.mark.skipif(
    not CODEX or sys.platform != "darwin" or "CODEX_SANDBOX" in os.environ, reason="Sandbox von Codex hier nicht startbar"
)


# --- Paket ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("plugin", QUELLE["plugins"], ids=PLUGINS)
def test_manifest(plugin):
    paket = PAKETE / plugin["name"]
    daten = json.loads((paket / "plugin.json").read_text("utf-8"))
    assert daten["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert (daten["name"], daten["version"]) == (plugin["name"], QUELLE["version"])
    assert set(daten) <= {"$schema", "name", "version", "description", "author", "homepage", "repository", "license", "keywords", "extensions"}
    openai = daten["extensions"]["com.openai"]
    ui = openai["interface"]
    assert len(ui["displayName"]) <= 30 and len(ui["shortDescription"]) <= 30
    assert 1 <= len(ui["defaultPrompt"]) <= 3 and all(len(s) <= 128 for s in ui["defaultPrompt"])
    assert re.fullmatch(r"#[0-9A-F]{6}", ui["brandColor"])
    for feld in ("logo", "logoDark", "composerIcon", "composerIconDark"):
        kopf = (paket / ui[feld]).read_bytes()[:24]
        breite, hoehe = struct.unpack(">II", kopf[16:24])
        assert kopf.startswith(b"\x89PNG") and breite == hoehe and 48 <= breite <= 4096
    if "onboardingSkill" in openai:
        assert (paket / openai["onboardingSkill"]).is_file()
    assert "hooks" not in openai


def test_mcp_und_katalog():
    daten = json.loads((PAKETE / "skript-werkstatt/mcp.json").read_text("utf-8"))
    assert daten["mcpServers"] == {"skripte": {"type": "stdio", "command": "./scripts/skripte-mcp.sh"}}
    assert os.access(PAKETE / "skript-werkstatt/scripts/skripte-mcp.sh", os.X_OK)
    katalog = json.loads((WURZEL / ".agents/plugins/marketplace.json").read_text("utf-8"))
    assert katalog["name"] == QUELLE["marktplatz"] and [p["name"] for p in katalog["plugins"]] == PLUGINS
    for eintrag in katalog["plugins"]:
        assert (WURZEL / eintrag["source"]["path"] / "plugin.json").is_file()
        assert set(eintrag["policy"]) == {"installation", "authentication"} and eintrag["category"]


def test_nur_erwartete_dateien():
    erlaubt = {"plugin.json", "mcp.json", "README.md", "assets", "scripts", "shared", "skills"}
    for name in PLUGINS:
        assert {d.name for d in (PAKETE / name).iterdir()} <= erlaubt


@pytest.mark.parametrize("skill", SKILLS)
def test_skill(skill):
    datei, name = SKILLS[skill], skill.split(":")[1]
    text = datei.read_text("utf-8")
    assert len(name) <= 64  # längere Namen lässt Codex ohne Meldung weg
    assert len(text.splitlines()) < 80
    ui = yaml.safe_load((datei.parent / "agents/openai.yaml").read_text("utf-8"))["interface"]
    assert 25 <= len(ui["short_description"]) <= 64
    assert f"${skill}" in ui["default_prompt"]
    if name != "skripte-pruefen-audit-kit-check":  # prüft nur, führt nirgends nach außen
        einzeilig = " ".join(text.split())
        assert "`git push` nur nach seinem Ja hier im Chat" in einzeilig and "nicht noch einmal fragen" in einzeilig
    if skill.startswith("activi-voice:"):
        assert "../../shared/grundlagen.md" in text


def test_verweise_fuehren_zu_dateien():
    muster = re.compile(r"(?:\.\./)+[\w./-]+|(?<![\w/.~-])(?:references|scripts|assets|shared)/[\w./-]+\.\w+")
    gefunden = 0
    for datei in [*SKILLS.values(), *PAKETE.glob("*/shared/grundlagen.md"), *PAKETE.glob("*/shared/in-codex.md")]:
        text = datei.read_text("utf-8")
        for pfad in muster.findall(text):
            if pfad == "../voice-agent-bauen/":  # Aufbau eines anderen Projekts
                continue
            assert (datei.parent / pfad.rstrip(".")).exists(), f"{datei.name}: {pfad}"
            gefunden += 1
        for skill in re.findall(r"\$([a-z-]+:[a-z0-9-]+)", text):
            assert skill in SKILLS, f"{datei}: {skill}"
    assert gefunden > 40


def test_nichts_fremdes():
    alles = {d: d.read_text("utf-8") for d in PAKETE.rglob("*") if d.suffix in {".md", ".yaml", ".json", ".sh", ".py"}}
    for datei, text in alles.items():
        for wort in ("CLAUDE_PLUGIN_ROOT", "uebung.py", "--verlauf", "HERMES_HOME", "AskUserQuestion", "danger-full-access"):
            assert wort not in text, f"{datei}: {wort}"


def test_testsaetze():
    saetze = json.loads((HIER / "testsaetze.json").read_text("utf-8"))
    assert len(saetze) >= 12 and {s["skill"] for s in saetze} == {*SKILLS, None}


# --- Einrichten ----------------------------------------------------------------------------------------------------


@pytest.fixture
def mac(tmp_path):
    """Ein leerer Benutzerordner und ein eigener Stand. Nichts davon zeigt auf den echten Mac."""
    ort = tmp_path.resolve()
    (ort / "home").mkdir()
    (ort / "arbeit").mkdir()
    for teil in ("pakete/codex", ".agents"):
        shutil.copytree(WURZEL / teil, ort / "stand" / teil)
    return ort


def umgebung(mac, **mehr):
    werte = {"HOME": str(mac / "home"), "PATH": "/usr/bin:/bin", "TMPDIR": str(mac / "arbeit"), "STAND": str(mac / "stand"), "LANG": "de_DE.UTF-8"}
    if CODEX:
        orte = [Path(p).parent for p in (CODEX, shutil.which("node")) if p]  # ältere Codex-Versionen starten über node
        werte["PATH"] = ":".join([str(mac / "home/.local/bin"), *map(str, orte), werte["PATH"]])
    return werte | mehr


def codex(mac, *angaben, **mehr):
    return subprocess.run([CODEX, *angaben], capture_output=True, text=True, timeout=60, env=umgebung(mac), cwd=mac / "arbeit", **mehr)


def einrichten(mac, was, skript=HIER / "einrichten.sh", **mehr):
    return subprocess.run(["/bin/bash", skript, was], capture_output=True, text=True, timeout=60, env=umgebung(mac, **mehr), stdin=subprocess.DEVNULL)


def versionen(mac):
    fertig = codex(mac, "plugin", "list", "--marketplace", "activi-plugins", "--json")
    return {p["name"]: p["version"] for p in json.loads(fertig.stdout)["installed"]}


def markt(ort: Path, name="activi-plugins"):
    """So sah Version 1.0.1 aus: nur der Katalog für Claude, Plugins unter plugins/."""
    for plugin in PLUGINS:
        skill = ort / "plugins" / plugin / "skills/alt/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: alt\ndescription: Alter Skill aus Version 1.0.1\n---\nAlt\n", "utf-8")
        manifest = json.loads((PAKETE / plugin / "plugin.json").read_text("utf-8")) | {"version": "1.0.1", "extensions": {}}
        (ort / "plugins" / plugin / "plugin.json").write_text(json.dumps(manifest), "utf-8")
    katalog = {"name": name, "owner": {"name": "Activi"}, "plugins": [{"name": p, "source": f"./plugins/{p}"} for p in PLUGINS]}
    (ort / ".claude-plugin").mkdir()
    (ort / ".claude-plugin/marketplace.json").write_text(json.dumps(katalog), "utf-8")
    return ort


def installiere_alt(mac):
    codex(mac, "plugin", "marketplace", "add", str(markt(mac / "alt")))
    for plugin in PLUGINS:
        codex(mac, "plugin", "add", f"{plugin}@activi-plugins")
    assert versionen(mac) == dict.fromkeys(PLUGINS, "1.0.1")


def neue_version(mac, version):
    for plugin in PLUGINS:
        datei = mac / "stand/pakete/codex" / plugin / "plugin.json"
        datei.write_text(json.dumps(json.loads(datei.read_text("utf-8")) | {"version": version}), "utf-8")


@mit_codex
def test_umstieg_update_pruefen_entfernen(mac):
    installiere_alt(mac)
    einstellungen = mac / "home/.codex/config.toml"
    eigenes = '\n[plugins."skript-werkstatt@activi-plugins".mcp_servers.skripte]\ndefault_tools_approval_mode = "prompt"\n'
    einstellungen.write_text(einstellungen.read_text("utf-8") + eigenes, "utf-8")
    assert einrichten(mac, "pruefen").returncode == 1

    for _ in range(2):
        fertig = einrichten(mac, "installieren")
        assert fertig.returncode == 0, fertig.stdout + fertig.stderr
        assert versionen(mac) == dict.fromkeys(PLUGINS, QUELLE["version"])
    assert 'default_tools_approval_mode = "prompt"' in einstellungen.read_text("utf-8")
    assert str(mac / "alt") not in einstellungen.read_text("utf-8")
    assert einrichten(mac, "pruefen").returncode == 0

    neue_version(mac, "9.0.0")
    assert einrichten(mac, "pruefen").returncode == 1
    assert einrichten(mac, "installieren").returncode == 0
    assert versionen(mac) == dict.fromkeys(PLUGINS, "9.0.0")

    kopie = next((mac / "home/.codex/plugins/cache/activi-plugins/activi-voice").rglob("grundlagen.md"))
    kopie.write_text("kaputt", "utf-8")
    fertig = einrichten(mac, "pruefen")
    assert fertig.returncode == 1 and "beschädigt" in fertig.stdout
    assert einrichten(mac, "installieren").returncode == 0

    for _ in range(2):
        assert einrichten(mac, "entfernen").returncode == 0
        assert versionen(mac) == {}
    assert "marketplaces.activi-plugins" not in einstellungen.read_text("utf-8")
    assert (mac / "stand/pakete").is_dir() and (mac / "alt/plugins").is_dir()


def schalte_aus(mac, plugin="activi-voice"):
    datei = mac / "home/.codex/config.toml"
    alt, zeile = datei.read_text("utf-8"), f'[plugins."{plugin}@activi-plugins"]\nenabled = '
    assert zeile + "true" in alt
    datei.write_text(alt.replace(zeile + "true", zeile + "false"), "utf-8")


def zustand(mac):
    fertig = codex(mac, "plugin", "list", "--marketplace", "activi-plugins", "--json")
    return {p["name"]: (p["version"], p["enabled"]) for p in json.loads(fertig.stdout)["installed"]}


def reste(mac):
    """Prozesse, die aus dem Wegwerf-Ordner noch laufen."""
    return subprocess.run(["/usr/bin/pgrep", "-f", str(mac)], capture_output=True, text=True).stdout


@mit_codex
@pytest.mark.parametrize("alter_ordner", ["da", "verschwunden"])
def test_ausgeschaltet_bleibt_aus(mac, alter_ordner):
    installiere_alt(mac)
    schalte_aus(mac)
    if alter_ordner == "verschwunden":
        shutil.move(mac / "alt", mac / "alt-weg")
    for version in (QUELLE["version"], "9.0.0"):  # Umstieg, dann Update
        neue_version(mac, version)
        fertig = einrichten(mac, "installieren")
        assert fertig.returncode == 0, fertig.stdout + fertig.stderr
        assert zustand(mac) == {"activi-voice": (version, False), "skript-werkstatt": (version, True)}
    fertig = einrichten(mac, "pruefen")
    assert fertig.returncode == 0 and "activi-voice 9.0.0 ist da, aber von dir ausgeschaltet. Das bleibt so." in fertig.stdout


@mit_codex
@pytest.mark.parametrize("app_server", ["exit 1", '/bin/sh "$0.warten" & wait'])
def test_ausschalten_scheitert_ehrlich(mac, app_server):
    installiere_alt(mac)
    schalte_aus(mac)
    skript, attrappe = mac / "einrichten.sh", mac / "bin/codex"
    skript.write_text((HIER / "einrichten.sh").read_text("utf-8").replace("signal.alarm(20)", "signal.alarm(2)"), "utf-8")
    attrappe.parent.mkdir()
    attrappe.write_text(f'#!/bin/sh\n[ "$1" != app-server ] || {{ {app_server}; exit 1; }}\nexec "{CODEX}" "$@"\n', "utf-8")
    attrappe.chmod(0o755)
    Path(f"{attrappe}.warten").write_text("sleep 30\nexit 0\n", "utf-8")  # ein Unterprozess, den pgrep am Pfad erkennt
    fertig = einrichten(mac, "installieren", skript, PATH=f"{attrappe.parent}:{umgebung(mac)['PATH']}")
    assert fertig.returncode == 1 and "activi-voice war ausgeschaltet und ist jetzt an" in fertig.stderr
    assert zustand(mac)["activi-voice"] == (QUELLE["version"], True)
    assert not reste(mac)


@mit_codex
@pytest.mark.parametrize("inhalt", ["{", "fremdes Format"])
def test_kaputtes_paket_aendert_nichts(mac, inhalt):
    installiere_alt(mac)
    schalte_aus(mac)
    vorher = (mac / "home/.codex/config.toml").read_text("utf-8")
    manifest = mac / "stand/pakete/codex/skript-werkstatt/plugin.json"
    # Das zweite ist lesbar, aber Codex erkennt es nicht und würde trotzdem installieren.
    neu = manifest.read_text("utf-8").replace("agent-plugins.org", "example.invalid") if inhalt == "fremdes Format" else inhalt
    manifest.write_text(neu, "utf-8")
    fertig = einrichten(mac, "installieren")
    assert fertig.returncode == 1 and "Nichts geändert" in fertig.stderr
    assert "activi-voice 1.0.1, ausgeschaltet" in fertig.stderr and "skript-werkstatt 1.0.1\n" in fertig.stderr
    assert (mac / "home/.codex/config.toml").read_text("utf-8") == vorher
    assert zustand(mac) == {"activi-voice": ("1.0.1", False), "skript-werkstatt": ("1.0.1", True)}


@mit_codex
@pytest.mark.parametrize("ort", ["config.toml", "plugins/cache/activi-plugins/skript-werkstatt"])
def test_ohne_schreibrecht(mac, ort):
    installiere_alt(mac)
    gesperrt = mac / "home/.codex" / ort
    rechte = gesperrt.stat().st_mode
    gesperrt.chmod(rechte & ~0o222)
    try:
        fertig = einrichten(mac, "installieren")
    finally:
        gesperrt.chmod(rechte)
    assert fertig.returncode == 1 and f"Kein Schreibrecht für {gesperrt}" in fertig.stderr
    assert versionen(mac) == dict.fromkeys(PLUGINS, "1.0.1")


@mit_codex
@pytest.mark.parametrize("vorher", ["1.0.1", QUELLE["version"]])
def test_abbruch_nennt_beide_versionen(mac, vorher):
    """Wie beim Nutzer: Der alte Ordner steht selbst schon auf dem neuen Stand. Das zweite Plugin scheitert mitten im Wechsel."""
    if vorher == "1.0.1":
        installiere_alt(mac)
        shutil.rmtree(mac / "alt")
        shutil.copytree(mac / "stand", mac / "alt")
    else:
        assert einrichten(mac, "installieren").returncode == 0
    schalte_aus(mac)
    neue_version(mac, "9.0.0")
    attrappe = mac / "bin/codex"
    attrappe.parent.mkdir()
    # Nur im echten Ordner scheitern, die Probe vorher muss bestehen
    bedingung = '[ "$2 $3" = "add skript-werkstatt@activi-plugins" ] && [ -z "${CODEX_HOME:-}" ]'
    attrappe.write_text(f'#!/bin/sh\nif {bedingung}; then echo gestört >&2; exit 1; fi\nexec "{CODEX}" "$@"\n', "utf-8")
    attrappe.chmod(0o755)
    fertig = einrichten(mac, "installieren", PATH=f"{attrappe.parent}:{umgebung(mac)['PATH']}")
    assert fertig.returncode == 1 and "gestört" in fertig.stderr
    assert "activi-voice 9.0.0, ausgeschaltet" in fertig.stderr and f"skript-werkstatt {vorher}\n" in fertig.stderr
    assert zustand(mac) == {"activi-voice": ("9.0.0", False), "skript-werkstatt": (vorher, True)}
    fertig = einrichten(mac, "installieren")  # der nächste Lauf bringt es in Ordnung
    assert fertig.returncode == 0, fertig.stdout + fertig.stderr
    assert zustand(mac) == {"activi-voice": ("9.0.0", False), "skript-werkstatt": ("9.0.0", True)}


@mit_codex
def test_pruefen_erkennt_andere_quelle(mac):
    shutil.copytree(mac / "stand", mac / "anderer")
    assert einrichten(mac, "installieren", STAND=str(mac / "anderer")).returncode == 0
    fertig = einrichten(mac, "pruefen")
    assert fertig.returncode == 1 and f"kommt noch aus einem anderen Ordner: {mac / 'anderer'}" in fertig.stdout


@mit_codex
def test_fremdes_bleibt_und_stoert_nicht(mac):
    codex(mac, "plugin", "marketplace", "add", str(markt(mac / "fremd", "fremd")))
    codex(mac, "plugin", "add", "activi-voice@fremd")
    installiere_alt(mac)
    shutil.move(mac / "fremd", mac / "weg")  # ein anderer Katalog ist kaputt
    shutil.move(mac / "alt", mac / "alt-weg")  # der alte Ordner ist verschwunden
    fertig = einrichten(mac, "installieren")
    assert fertig.returncode == 0, fertig.stdout + fertig.stderr
    assert einrichten(mac, "entfernen").returncode == 0
    einstellungen = (mac / "home/.codex/config.toml").read_text("utf-8")
    assert "[marketplaces.fremd]" in einstellungen and '"activi-voice@fremd"' in einstellungen


def test_ohne_codex_und_mit_altem_codex(mac):
    skript = mac / "einrichten.sh"
    skript.write_text((HIER / "einrichten.sh").read_text("utf-8").replace("/Applications/", f"{mac}/Programme/"), "utf-8")
    ohne = {"PATH": f"{mac}/bin:/usr/bin:/bin"}
    assert einrichten(mac, "installieren", skript, **ohne).returncode == 2
    (mac / "bin").mkdir()
    (mac / "bin/codex").write_text("#!/bin/sh\necho 'unbekannter Befehl' >&2\nexit 2\n", "utf-8")
    (mac / "bin/codex").chmod(0o755)
    fertig = einrichten(mac, "installieren", skript, **ohne)
    assert fertig.returncode == 1 and "zu alt" in fertig.stderr
    if CODEX:  # altes Programm im Terminal, neues in der App
        app = mac / "Programme/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"
        app.parent.mkdir(parents=True)
        app.write_text(f'#!/bin/sh\nPATH="{umgebung(mac)["PATH"]}" exec "{CODEX}" "$@"\n', "utf-8")
        app.chmod(0o755)
        fertig = einrichten(mac, "installieren", skript, **ohne)
        assert fertig.returncode == 0, fertig.stdout + fertig.stderr


# --- Was Codex daraus macht ----------------------------------------------------------------------------------------


@mit_codex
def test_codex_sieht_skills_oberflaeche_und_mcp(mac):
    assert einrichten(mac, "installieren").returncode == 0
    liste = codex(mac, "debug", "prompt-input", "x").stdout
    assert {s for s in SKILLS if f"- {s}:" in liste} == set(SKILLS)

    merker, skripte = mac / "arbeit/gestartet", mac / "home/.local/bin/skripte"
    skripte.parent.mkdir(parents=True)
    skripte.write_text(f'#!/bin/sh\necho "$1" > "{merker}"\n', "utf-8")
    skripte.chmod(0o755)
    katalog = str(mac / "stand/.agents/plugins/marketplace.json")
    anfragen = [("plugin/read", {"marketplacePath": katalog, "pluginName": p}) for p in PLUGINS]
    *gelesen, _ = app_server(mac, [*anfragen, ("mcpServerStatus/list", {})])
    for plugin, antwort in zip(QUELLE["plugins"], gelesen, strict=True):
        daten = antwort["plugin"]
        ui = daten["summary"]["interface"]
        assert (ui["displayName"], ui["shortDescription"], ui["defaultPrompt"]) == (plugin["anzeigename"], plugin["kurz"], plugin["startsaetze"])
        assert ui["logo"] and ui["composerIcon"]
        assert all(s["interface"]["displayName"] for s in daten["skills"])
        assert not daten.get("hooks")
    assert merker.read_text("utf-8").strip() == "mcp"


def app_server(mac, anfragen):
    prozess = subprocess.Popen(
        [CODEX, "app-server"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        env=umgebung(mac),
        cwd=mac / "arbeit",
    )

    def frage(nummer, methode, angaben):
        prozess.stdin.write(json.dumps({"id": nummer, "method": methode, "params": angaben}) + "\n")
        prozess.stdin.flush()
        for zeile in prozess.stdout:
            antwort = json.loads(zeile)
            if antwort.get("id") == nummer and "method" not in antwort:
                assert "result" in antwort, antwort
                return antwort["result"]
        raise AssertionError("Codex hat sich beendet")

    try:
        frage(0, "initialize", {"clientInfo": {"name": "test", "version": "1"}, "capabilities": {"experimentalApi": True}})
        prozess.stdin.write('{"method": "initialized"}\n')
        return [frage(n, methode, angaben) for n, (methode, angaben) in enumerate(anfragen, 1)]
    finally:
        prozess.kill()
        prozess.wait()


# --- Sandbox -------------------------------------------------------------------------------------------------------


def sandbox(mac, profil, *befehl):
    werte = umgebung(mac, UV_PYTHON=sys.executable)
    werte["PATH"] = os.pathsep.join([werte["PATH"], *(str(Path(p).parent) for p in [shutil.which("uv")] if p)])
    return subprocess.run(
        [CODEX, "sandbox", "-P", profil, "-C", mac / "arbeit", "--", *befehl],
        capture_output=True,
        text=True,
        timeout=60,
        env=werte,
        cwd=mac / "arbeit",
    )


@mit_sandbox
@pytest.mark.skipif(not shutil.which("uv"), reason="uv fehlt")
@pytest.mark.parametrize(
    "skill, skript, bericht",
    [
        ("skripte-pruefen-audit-kit-check", "check.py", "bericht.md"),
        ("automatisierung-vorschlagen-audit-kit-architekt", "analyse.py", "fakten.md"),
    ],
)
def test_audit_kit_in_der_sandbox(mac, skill, skript, bericht):
    datei = SKILLS[f"skript-werkstatt:{skill}"]
    vorne = f"uv run --no-config --no-cache --offline --script scripts/{skript}"
    assert vorne in datei.read_text("utf-8")  # geprüft wird genau der Befehl aus dem Skill
    befehl = [*vorne.split()[:-1], datei.parent / "scripts" / skript]
    ziel = mac / "projekt"
    ziel.mkdir()
    (ziel / "weg.sh").write_text('#!/bin/bash\nrm -rf "$1"/*\n', "utf-8")
    (mac / "home/.codex").mkdir()
    fertig = sandbox(mac, ":workspace", *befehl, ziel)
    assert fertig.returncode == 0, fertig.stdout + fertig.stderr
    assert "gesperrt" in fertig.stdout and len(list((mac / "arbeit").rglob(bericht))) == 1
    assert sandbox(mac, ":read-only", *befehl, ziel).returncode != 0
    assert [d.name for d in ziel.iterdir()] == ["weg.sh"]


@mit_sandbox
def test_voice_skripte_melden_sandbox_ehrlich(mac):
    (mac / "home/.codex").mkdir()
    skripte = PAKETE / "activi-voice/scripts"
    for angaben in (["start-check.sh"], ["code-holen.sh", "alle"], ["pruefen.sh", "builder"]):
        fertig = sandbox(mac, ":workspace", "/bin/bash", skripte / angaben[0], *angaben[1:])
        assert fertig.returncode == 3 and "NICHT PRÜFBAR" in fertig.stderr, fertig.stdout + fertig.stderr
    assert sandbox(mac, ":workspace", "/bin/bash", skripte / "code-holen.sh", "--nur-zeigen").returncode == 0

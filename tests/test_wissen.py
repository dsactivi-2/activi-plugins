"""Prüft das gemeinsame Wissen: Aufbau, Eingang und Pflege. Alles läuft in einem Wegwerf-HOME."""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parents[1]
WISSEN = WURZEL / "wissen"
GUT = (
    "voice/avi",
    "Kalender braucht die Zeitzone",
    "--was",
    "Ohne Zeitzone bucht er falsch",
    "--warum",
    "Google nimmt sonst UTC",
    "--quelle",
    "Test",
)


def lauf(home, skript, *angaben, python=sys.executable):
    umgebung = {"HOME": str(home), "PATH": "/usr/bin:/bin"}
    return subprocess.run([python, WISSEN / skript, *angaben], capture_output=True, text=True, timeout=60, env=umgebung)


def eingang(home):
    return sorted(d.relative_to(home / ".local/share/activi-plugins/eingang").as_posix() for d in home.rglob("*.md"))


def test_jedes_projekt_hat_einen_ordner_und_steht_in_der_uebersicht():
    sys.path.insert(0, str(WISSEN))
    from merken import PROJEKTE

    assert {d.parent.relative_to(WISSEN).as_posix() for d in WISSEN.glob("**/*.md")} == {*PROJEKTE, "."}
    uebersicht = (WISSEN / "README.md").read_text("utf-8")
    assert all(f"`{p.split('/')[-1]}`" in uebersicht or f"`{p}/`" in uebersicht for p in PROJEKTE)


def test_jede_datei_kommt_in_alle_vier_pakete_und_nur_ins_eigene_plugin():
    plugins = {p["wissen"]: p["name"] for p in json.loads((WURZEL / "plugins.json").read_text())["plugins"]}
    for programm in ("claude", "codex", "hermes", "opencode"):
        pakete = {d: "\n".join(f.read_text("utf-8") for f in (WURZEL / "pakete" / programm / d).rglob("*.md")) for d in plugins.values()}
        for datei in WISSEN.glob("*/*/*.md"):
            text, bereich = datei.read_text("utf-8").strip(), datei.relative_to(WISSEN).parts[0]
            for name, inhalt in pakete.items():
                assert (text in inhalt) == (name == plugins[bereich]), (programm, name, datei.name)


def test_jedes_plugin_kann_vorschlagen(tmp_path):
    for skript in WURZEL.glob("pakete/*/*/**/merken.py"):
        programm, plugin = skript.relative_to(WURZEL / "pakete").parts[:2]
        texte = "\n".join(d.read_text("utf-8") for d in (WURZEL / "pakete" / programm / plugin).rglob("*.md"))
        ziel = re.search(r"python3 \S*merken\.py\S* (\S+) ", texte)[1]
        fertig = subprocess.run(["/usr/bin/python3", skript, ziel, *GUT[1:]], capture_output=True, text=True, env={"HOME": str(tmp_path / programm)})
        assert fertig.returncode == 0, fertig.stderr
    assert len(eingang(tmp_path / "claude")) == 2 and len(list(tmp_path.iterdir())) == 4


def test_entscheidungen_haben_datum_grund_und_quelle():
    for datei in WISSEN.rglob("entscheidungen.md"):
        zeilen = [z for z in datei.read_text("utf-8").splitlines() if z.startswith("| ")][1:]
        assert zeilen, datei
        for zeile in zeilen:
            felder = [f.strip() for f in zeile.strip("|").split("|")]
            assert len(felder) == 4 and all(felder) and felder[0].count(".") == 2, (datei, zeile)


@pytest.mark.parametrize("python", [sys.executable, "/usr/bin/python3"])
def test_vorschlag_landet_nur_im_eingang(tmp_path, python):
    fertig = lauf(tmp_path, "merken.py", *GUT, python=python)
    assert fertig.returncode == 0 and "gilt erst" in fertig.stdout, fertig.stderr
    assert eingang(tmp_path) == ["voice/avi/kalender-braucht-die-zeitzone.md"]
    doppelt = lauf(tmp_path, "merken.py", *GUT)
    assert doppelt.returncode == 1 and "schon vorgeschlagen" in doppelt.stderr
    assert "1 offene" in lauf(tmp_path, "merken.py", "--offen").stdout


@pytest.mark.parametrize(
    "was",
    ["", "x" * 601, "Der Key ist sk-" + "a1B2" * 6, "passwort: " + "geheim1234", "Anruf an +49 170 0000000", "Frag max@example.invalid"],
    ids=["leer", "zu-lang", "key", "passwort", "telefon", "mail"],
)
def test_muell_und_geheimes_kommt_nicht_hinein(tmp_path, was):
    fertig = lauf(tmp_path, "merken.py", "voice/avi", "Titel", "--was", was, "--warum", "w", "--quelle", "q")
    assert fertig.returncode == 1 and "Fehler" in fertig.stderr and not eingang(tmp_path)
    assert not was or was not in fertig.stderr


def test_unbekanntes_projekt_wird_abgelehnt(tmp_path):
    assert lauf(tmp_path, "merken.py", "../../x", *GUT[1:]).returncode == 2
    assert not eingang(tmp_path)


def test_gesperrter_ordner_heisst_nicht_pruefbar(tmp_path):
    tmp_path.chmod(0o500)
    try:
        assert lauf(tmp_path, "merken.py", *GUT).returncode == 3
    finally:
        tmp_path.chmod(0o700)


def test_pflege_zeigt_aehnliches_und_legt_erledigtes_weg(tmp_path):
    lauf(
        tmp_path,
        "merken.py",
        "voice/avi",
        "Kalender ist Google statt Cal.com",
        "--was",
        "Google Kalender nehmen",
        "--warum",
        "Nutzer",
        "--quelle",
        "Nutzer",
    )
    fertig = lauf(tmp_path, "pflegen.py")
    assert "Offene Vorschläge: 1" in fertig.stdout and "voice/avi/entscheidungen.md:" in fertig.stdout, fertig.stdout
    assert lauf(tmp_path, "pflegen.py", "--erledigt", "../stand/x.md").returncode == 1
    assert lauf(tmp_path, "pflegen.py", "--erledigt", "voice/avi/kalender-ist-google-statt-cal-com.md").returncode == 0
    assert list((tmp_path / ".Trash").iterdir()) and "Offene Vorschläge: 0" in lauf(tmp_path, "pflegen.py").stdout


def test_plugins_bekommen_nur_ihren_bereich():
    sys.path.insert(0, str(WURZEL))
    import bauen

    voice = {"name": "activi-voice", "wissen": "voice"}
    assert bauen.finde_quelle(voice, "wissen/voice/avi/entscheidungen.md").is_file()
    for falsch in ("wissen/skripte/audit-kit/entscheidungen.md", "wissen/plugins/entscheidungen.md", "wissen/voice/../skripte/x.md", "../x"):
        with pytest.raises(bauen.Baufehler):
            bauen.finde_quelle(voice, falsch)

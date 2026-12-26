"""
tests/test_texture_control.py
-----------------------------
Step 223 (S-223-Req-1): the page's Textures field chooses a build's Texture_Mode.

- ``generators.textures.factory.texture_mode`` draws a build's textures as the chosen mode;
  ``EQ_S3D_TEXTURE_PROVIDER``, when set, still wins.
- ``/api/generate`` takes ``textures`` (recipe | library), builds with it, saves it in the
  request, and a rooms reroll keeps it; any other value is a 400.
- ``web/src/address.ts`` reads and writes the ``textures`` key (run under node, as
  ``test_web_panel`` does).

Step 229 (S-229-Req-1): the choice from either mode and the CLI, and named back.

- A described zone takes ``textures`` too; the answer and the versions listing name the
  choice (a reroll its parent's); ``main.py generate --textures`` draws with it.
- The Describe link carries the ``textures`` key.

Step 238 (S-238-Req-1): what drew it.

- Under ``EQ_S3D_TEXTURE_PROVIDER`` the answer, the saved request and the versions listing
  name the override that drew the build (``texture_override``) beside the choice; a CLI
  build saves its request (``<name>.request.json``) beside its sidecar, the same way.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
import server.app as app_mod
from tests.pbt_helpers import save_as_described
from generators.textures.factory import get_provider, texture_mode

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")


# ---- The factory ----

def test_a_build_choice_draws_its_mode_and_ends_with_the_with(no_api_keys, monkeypatch):
    monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER", raising=False)
    # S-501: the default draws a dungeon's rooms from the painted pack.
    assert get_provider(surface_class="floor", name="dungeon_floor").name == "pack"
    with texture_mode("procedural"):
        assert get_provider(surface_class="floor", name="dungeon_floor").name == "procedural"
        # Recipe paints the open ground too (the old layered noise there).
        assert get_provider(surface_class="ground", name="wild_plains").name == "procedural"
    with texture_mode("library"):
        assert get_provider(surface_class="floor", name="dungeon_floor").name == "library"
    with texture_mode(""):
        assert get_provider(surface_class="ground", name="wild_plains").name == "library"
    assert get_provider(surface_class="floor", name="dungeon_floor").name == "pack"


def test_the_env_override_wins_over_a_build_choice(no_api_keys, monkeypatch):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    with texture_mode("library"):
        assert get_provider(surface_class="floor", name="dungeon_floor").name == "placeholder"


def test_an_unknown_mode_is_refused():
    with pytest.raises(ValueError):
        with texture_mode("shiny"):
            pass


# ---- The server ----

@pytest.fixture
def client(tmp_path, monkeypatch, no_api_keys):
    out = tmp_path / "web_out"
    out.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", out)
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER", raising=False)
    return TestClient(app_mod.app), out


def _modes(out: Path, zone: str, version: int) -> dict[str, str]:
    d = out / zone / f"v{version}"
    side = json.loads((d / f"{zone}.zone.json").read_text(encoding="utf-8"))
    return {e["material"]: e["texture_mode"] for e in side["textures"]}


def _generate(c, zone_type: str, textures=None):
    body = {"mode": "controls", "controls": {"zone_type": zone_type, "room_count": 3}, "seed": 7}
    if textures is not None:
        body["textures"] = textures
    r = c.post("/api/generate", json=body)
    assert r.status_code == 200, r.text
    return r.json()["id"]


@pytest.mark.parametrize("zone_type", ["dungeon", "city"])
def test_library_draws_the_rooms_and_a_reroll_keeps_it(client, zone_type):
    c, out = client
    zone = _generate(c, zone_type, "library")
    modes = _modes(out, zone, 1)
    # Every floor and wall (a dungeon's rock look is ``dungeon_rock_wall``); a city's sky
    # keeps its recipe (step 219 decision 2).
    walls = [m for m in modes if m.endswith(("_floor", "_wall"))]
    assert len(walls) >= 2 and all(modes[m] == "library" for m in walls), modes
    saved = json.loads((out / zone / "v1" / f"{zone}.request.json").read_text(encoding="utf-8"))
    assert saved["textures"] == "library"
    r = c.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": 12345})
    assert r.status_code == 200, r.text
    v2 = _modes(out, zone, 2)
    assert all(v2[m] == "library" for m in v2 if m.endswith(("_floor", "_wall"))), v2


def test_recipe_paints_the_rooms_and_default_draws_the_painted_pictures(client):
    c, out = client
    zone = _generate(c, "dungeon", "recipe")
    assert set(_modes(out, zone, 1).values()) == {"procedural"}
    # S-501: Default is the painted pack on every surface it has a picture for, which in a
    # dungeon of no theme is every one.
    for textures in (None, ""):
        zone = _generate(c, "dungeon", textures)
        assert set(_modes(out, zone, 1).values()) == {"pack"}, textures


def test_the_env_override_wins_on_the_server(client, monkeypatch):
    c, out = client
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    r = c.post("/api/generate", json={"mode": "controls", "seed": 7, "textures": "library",
                                      "controls": {"zone_type": "dungeon", "room_count": 3}})
    assert r.status_code == 200, r.text
    zone = r.json()["id"]
    assert set(_modes(out, zone, 1).values()) == {"procedural"}
    # S-238-Req-1: the answer, the saved request and the listing name what drew it.
    assert r.json()["textures"] == "library" and r.json()["texture_override"] == "procedural"
    saved = json.loads((out / zone / "v1" / f"{zone}.request.json").read_text(encoding="utf-8"))
    assert saved["textures"] == "library" and saved["texture_override"] == "procedural"
    listing = c.get(f"/api/zones/{zone}/versions").json()["versions"]
    assert [(v["textures"], v["texture_override"]) for v in listing] == [("library", "procedural")]
    # A rebuild with the override gone is drawn by its choice again, and says so.
    monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER")
    r = c.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": 12345})
    assert r.status_code == 200, r.text
    assert r.json()["textures"] == "library" and r.json()["texture_override"] == ""


def test_a_described_version_keeps_library_and_every_answer_names_it(client):
    c, out = client
    r = c.post("/api/generate", json={"controls": {"zone_type": "dungeon", "room_count": 3, "size": "small",
                                                   "dungeon_theme": "tomb"}, "seed": 7, "textures": "library"})
    assert r.status_code == 200, r.text
    first = r.json()
    zone = first["id"]
    assert first["textures"] == "library"
    modes = _modes(out, zone, 1)
    walls = [m for m in modes if m.endswith(("_floor", "_wall")) and not m.startswith("doorway_")]
    assert len(walls) >= 2 and all(modes[m] == "library" for m in walls), modes
    # A stone frame is cut from its wall (S-500-Req-4): the library has no blocks, so they are ours.
    assert modes["doorway_tomb_wall"] == "procedural", modes
    assert save_as_described(out / zone / "v1", "a small crypt with three rooms")["textures"] == "library"
    r = c.post("/api/rebuild", json={"zone": zone, "version": 1, "rooms_seed": 12345})
    assert r.status_code == 200, r.text
    assert r.json()["textures"] == "library"
    listing = c.get(f"/api/zones/{zone}/versions").json()["versions"]
    assert [v["textures"] for v in listing] == ["library", "library"]


def test_a_default_build_names_default(client):
    c, _ = client
    r = c.post("/api/generate", json={"mode": "controls", "controls": {"zone_type": "dungeon",
                                                                       "room_count": 3}, "seed": 7})
    assert r.status_code == 200, r.text
    assert r.json()["textures"] == "" and r.json()["texture_override"] == ""
    listing = c.get(f"/api/zones/{r.json()['id']}/versions").json()["versions"]
    assert listing[0]["textures"] == "" and listing[0]["texture_override"] == ""


@pytest.mark.parametrize("bad", ["shiny", "procedural", "Library", 3])
def test_another_value_is_a_400(client, bad):
    c, _ = client
    r = c.post("/api/generate", json={"mode": "controls", "controls": {"zone_type": "dungeon"},
                                      "textures": bad})
    assert r.status_code == 400, r.text


# ---- The CLI ----

def _cli_modes(out: Path) -> dict[str, str]:
    (side,) = out.glob("*/v1/*.zone.json")
    return {e["material"]: e["texture_mode"] for e in json.loads(side.read_text(encoding="utf-8"))["textures"]}


def _cli_request(out: Path) -> dict:
    (saved,) = out.glob("*/v1/tx.request.json")
    return json.loads(saved.read_text(encoding="utf-8"))


def test_the_cli_flag_draws_library(tmp_path, no_api_keys, monkeypatch):
    monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER", raising=False)
    main.main(["generate", "tx", "--rooms", "3", "--seed", "7", "--textures", "library",
               "--output", str(tmp_path)])
    modes = _cli_modes(tmp_path)
    walls = [m for m in modes if m.endswith(("_floor", "_wall"))]
    assert len(walls) >= 2 and all(modes[m] == "library" for m in walls), modes
    # S-238-Req-1: its request beside the sidecar names the choice and the seed it built.
    saved = _cli_request(tmp_path)
    assert saved["textures"] == "library" and "texture_override" not in saved
    assert saved["source"] == "cli" and saved["seed"] == 7


def test_the_env_override_wins_on_the_cli(tmp_path, no_api_keys, monkeypatch):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    main.main(["generate", "tx", "--rooms", "3", "--seed", "7", "--textures", "library",
               "--output", str(tmp_path)])
    assert set(_cli_modes(tmp_path).values()) == {"procedural"}
    saved = _cli_request(tmp_path)
    assert saved["textures"] == "library" and saved["texture_override"] == "procedural"


def test_a_bad_cli_value_exits_2(tmp_path):
    with pytest.raises(SystemExit) as exc:
        main.main(["generate", "tx", "--textures", "procedural", "--output", str(tmp_path)])
    assert exc.value.code == 2


# ---- The page's address ----

FAKE_PAGE = """
const els = {};
class El {
  constructor(id) { this.id = id; this.value = ""; this.checked = false; this.min = ""; this.max = "";
                    this.options = []; }
  dispatchEvent() {}
}
globalThis.document = { getElementById: (id) => (els[id] ??= new El(id)) };
globalThis.location = { pathname: "/" };
const tx = document.getElementById("textures");
tx.options = ["", "recipe", "library"].map((value) => ({ value, disabled: false }));
const input = () => ({ value: "", dispatchEvent() {} });
"""


@pytest.mark.skipif(shutil.which("node") is None or not ESBUILD.exists(),
                    reason="node or the frontend's esbuild is not installed")
def test_the_textures_key_round_trips(tmp_path):
    bundle = tmp_path / "address.mjs"
    subprocess.run([str(ESBUILD), str(WEB / "src" / "address.ts"), "--bundle", "--format=esm",
                    "--platform=node", "--log-level=error", f"--outfile={bundle}"],
                   cwd=WEB, check=True)
    run = tmp_path / "run.mjs"
    run.write_text(FAKE_PAGE + f"const m = await import({json.dumps(bundle.as_uri())});\n" + """
const a = m.applyAddress("?mode=controls&textures=library&generate=1", input());
const set = tx.value;
const link = m.rebuildQuery(() => true).get("textures");
tx.value = "";
const back = m.rebuildQuery(() => true).get("textures");
const bad = m.applyAddress("?textures=shiny", input());
console.log(JSON.stringify({ notes: a.notes, set, link, back, bad: bad.notes, after: tx.value }));
""", encoding="utf-8")
    got = json.loads(subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8",
                                    check=True).stdout)
    assert got["notes"] == [] and got["set"] == "library" and got["link"] == "library"
    assert got["back"] is None
    assert len(got["bad"]) == 1 and "textures" in got["bad"][0] and got["after"] == ""

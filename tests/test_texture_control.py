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
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from generators.textures.factory import get_provider, texture_mode

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
ESBUILD = WEB / "node_modules" / ".bin" / ("esbuild.cmd" if shutil.which("cmd") else "esbuild")


# ---- The factory ----

def test_a_build_choice_draws_its_mode_and_ends_with_the_with(no_api_keys, monkeypatch):
    monkeypatch.delenv("EQ_S3D_TEXTURE_PROVIDER", raising=False)
    assert get_provider(surface_class="floor", name="dungeon_floor").name == "procedural"
    with texture_mode("library"):
        assert get_provider(surface_class="floor", name="dungeon_floor").name == "library"
    with texture_mode("procedural"):
        # Recipe paints the open ground too (the old layered noise there).
        assert get_provider(surface_class="ground", name="wild_plains").name == "procedural"
    with texture_mode(""):
        assert get_provider(surface_class="ground", name="wild_plains").name == "library"
    assert get_provider(surface_class="floor", name="dungeon_floor").name == "procedural"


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


def test_recipe_and_default_paint_the_rooms(client):
    c, out = client
    for textures in (None, "", "recipe"):
        zone = _generate(c, "dungeon", textures)
        assert set(_modes(out, zone, 1).values()) == {"procedural"}, textures


def test_the_env_override_wins_on_the_server(client, monkeypatch):
    c, out = client
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    zone = _generate(c, "dungeon", "library")
    assert set(_modes(out, zone, 1).values()) == {"procedural"}


@pytest.mark.parametrize("bad", ["shiny", "procedural", "Library", 3])
def test_another_value_is_a_400(client, bad):
    c, _ = client
    r = c.post("/api/generate", json={"mode": "controls", "controls": {"zone_type": "dungeon"},
                                      "textures": bad})
    assert r.status_code == 400, r.text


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
const a = m.applyAddress("?mode=controls&textures=library&generate=1", input(), input());
const set = tx.value;
const link = m.rebuildQuery("controls", "", () => true).get("textures");
tx.value = "";
const back = m.rebuildQuery("controls", "", () => true).get("textures");
const bad = m.applyAddress("?textures=shiny", input(), input());
console.log(JSON.stringify({ notes: a.notes, set, link, back, bad: bad.notes, after: tx.value }));
""", encoding="utf-8")
    got = json.loads(subprocess.run(["node", str(run)], capture_output=True, encoding="utf-8",
                                    check=True).stdout)
    assert got["notes"] == [] and got["set"] == "library" and got["link"] == "library"
    assert got["back"] is None
    assert len(got["bad"]) == 1 and "textures" in got["bad"][0] and got["after"] == ""

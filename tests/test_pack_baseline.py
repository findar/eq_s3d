"""
tests/test_pack_baseline.py
---------------------------
S-483-Req-6 (S-483 task 5): for one zone of every dungeon theme, at a pinned seed, the
generator says which of the zone's surface materials an asked pack draws
(``generators.pack_baseline``, ``GET /api/pack_baseline``).

* the route lists the theme files' names, and a row's two lists share no name and together
  are the materials of the zone's mesh;
* a pack that is not offered or a theme that is not one is a 400;
* a theme file added through ``EQ_S3D_THEMES`` gets a row at the common seed, with no edit
  (a fresh process, as ``tests/test_theme_list.py``: modules take the list when they load);
* slow: each theme's pinned zone, built through ``/api/generate`` with the pack, passes both
  gates at its pinned seed (the page's link would answer 503 otherwise), and the row's names
  are the build's own Texture_Manifest.

The slow test builds one zone a theme with the pack asked. No shared build fits: every
shared build is unasked, and a build with a pack draws other pictures. Each zone is built
once, by its own case, so ``-k <theme>`` builds that theme's alone.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import server.app as app_mod
from ai import themes as T
from ai.expand import plan_to_spec
from generators import pack_baseline as B
from generators.textures.recipes import plain_rock
from tests.test_pack_setting import PACK, _plain

ROOT = Path(__file__).resolve().parent.parent          # this checkout, a worktree's own
FIXTURE = ROOT / "tests" / "fixtures" / "themes" / "made_up.toml"
THEMES = [t.name for t in T.themes()]
#: The Texture_Manifest's modes that are no surface of the zone: the trees', the
#: Structures', the Props' and the ladders' own materials.
NOT_SURFACE = ("vegetation", "sites", "decor", "ladder")


@pytest.fixture
def client(monkeypatch):
    _plain(monkeypatch)
    return TestClient(app_mod.app)


# ---- The route ----

def test_the_route_lists_the_theme_files(client):
    got = client.get("/api/pack_baseline", params={"pack": PACK}).json()
    assert got == {"pack": PACK, "rooms": B.pinned()["rooms"], "themes": THEMES}
    assert len(got["themes"]) == len(T.themes()) >= 12


def test_a_rows_lists_are_the_zones_materials(client):
    """One theme's row (a row costs a plan and a mesh): its two lists share no name and
    together are the materials of the zone's mesh, which hold every material of the spec
    made inside the pack; the pack draws some of them, the same ones unasked (S-501)."""
    theme = THEMES[0]
    r = client.get("/api/pack_baseline", params={"pack": PACK, "theme": theme})
    assert r.status_code == 200, r.text
    row = r.json()
    doc = B.pinned()
    assert row["theme"] == theme and row["pack"] == PACK and row["seed"] == B.seed_of(theme)
    assert row["controls"] == {"zone_type": "dungeon", "dungeon_theme": theme,
                               "room_count": doc["rooms"]}
    painted, rest = row["painted"], row["not_painted"]
    assert painted and not set(painted) & set(rest)
    assert painted == sorted(painted) and rest == sorted(rest)
    from generators import builder
    with builder.asked_pack(PACK):
        spec = plan_to_spec(B.plan(theme), seed=row["seed"])
        named = set(spec.materials)
        assert sorted(painted + rest) == B.mesh_materials(spec)
    # A rock only a passage's dark copy is drawn from is named, though no face wears it (S-502).
    assert named and named <= set(painted + rest) | {plain_rock(n) for n in painted + rest}
    # With no pack asked the default one draws them: the same question, outside the ``with``.
    assert B.drawn(plan_to_spec(B.plan(theme), seed=row["seed"]))[0] == painted


def test_a_themes_own_seed_wins_over_the_common_one(client, monkeypatch, tmp_path):
    theme = THEMES[-1]
    file = tmp_path / "pack_baseline.json"
    file.write_text(json.dumps({"rooms": 9, "seed": 4, "seeds": {theme: 11}}), encoding="utf-8")
    monkeypatch.setattr(B, "BASELINE_FILE", file)
    assert [B.seed_of(t) for t in THEMES] == [4] * (len(THEMES) - 1) + [11]
    assert B.controls(theme)["room_count"] == 9
    assert client.get("/api/pack_baseline", params={"pack": PACK}).json()["rooms"] == 9


@pytest.mark.parametrize("params", [
    {}, {"pack": ""}, {"pack": "nope"}, {"pack": "fixture"}, {"pack": "nope", "theme": THEMES[0]},
    {"pack": PACK, "theme": "no_such_theme"}, {"pack": PACK, "theme": ""},
    {"pack": PACK, "theme": THEMES[0] + "\n"},
])
def test_an_unknown_pack_or_theme_is_a_400(client, params):
    r = client.get("/api/pack_baseline", params=params)
    assert r.status_code == 400, r.text
    assert (THEMES[0] if params.get("pack") == PACK else PACK) in r.text


# ---- A theme added by a file (a fresh process) ----

#: Run with ``-c`` from the repository root: argv is the theme's name. It patches nothing.
DRIVER = r'''
import json, sys
from fastapi.testclient import TestClient
import server.app as app
from generators import pack_baseline as B
theme, pack = sys.argv[1], sys.argv[2]
client = TestClient(app.app)
listing = client.get("/api/pack_baseline", params={"pack": pack}).json()
r = client.get("/api/pack_baseline", params={"pack": pack, "theme": theme})
print("RESULT " + json.dumps({"themes": listing["themes"], "status": r.status_code,
                              "row": r.json(), "common": B.pinned()["seed"]}))
'''


def test_a_theme_added_by_a_file_gets_a_row_at_the_common_seed(tmp_path):
    themes = tmp_path / "themes"
    themes.mkdir()
    shutil.copy(FIXTURE, themes / FIXTURE.name)
    name = FIXTURE.stem
    assert name not in THEMES
    env = {k: v for k, v in os.environ.items()
           if k not in ("EQ_S3D_PACKS", "EQ_S3D_TEXTURE_PROVIDER", T.THEMES_SETTING)}
    env[T.THEMES_SETTING] = str(themes)
    run = subprocess.run([sys.executable, "-c", DRIVER, name, PACK], cwd=ROOT, env=env,
                         capture_output=True, text=True)
    assert run.returncode == 0, f"the child stopped:\n{run.stdout}\n{run.stderr}"
    got = json.loads(run.stdout.strip().splitlines()[-1].removeprefix("RESULT "))
    assert got["themes"] == THEMES + [name]
    assert got["status"] == 200, got["row"]
    row = got["row"]
    assert row["theme"] == name and row["controls"]["dungeon_theme"] == name
    assert row["seed"] == got["common"] == B.pinned()["seed"]
    assert row["painted"] or row["not_painted"]
    assert not set(row["painted"]) & set(row["not_painted"])


# ---- The pinned zones, built (slow) ----

@pytest.mark.slow
@pytest.mark.parametrize("theme", THEMES)
def test_the_pinned_zone_builds_and_the_row_is_its_manifest(theme, tmp_path, monkeypatch):
    _plain(monkeypatch)
    out = tmp_path / "web"
    out.mkdir()
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", out)
    monkeypatch.setattr(app_mod, "FAILURE_LOG", tmp_path / "failures.jsonl")
    client = TestClient(app_mod.app)
    row = client.get("/api/pack_baseline", params={"pack": PACK, "theme": theme}).json()

    # The request the page's link sends: the row's controls, its seed, the pack.
    r = client.post("/api/generate", json={"mode": "controls", "seed": row["seed"],
                                           "pack": PACK, "controls": row["controls"]})
    assert r.status_code == 200, f"{theme} at seed {row['seed']}: {r.text}"
    answer = r.json()
    assert answer["seed"] == row["seed"] and answer["pack"] == PACK
    assert answer["validated"] is True and answer["format_passed"] is True, answer["warnings"]

    zone = answer["id"]
    side = json.loads((out / zone / "v1" / f"{zone}.zone.json").read_text(encoding="utf-8"))
    surfaces = [e for e in side["textures"] if e["texture_mode"] not in NOT_SURFACE]
    assert row["painted"] == sorted(
        e["material"] for e in surfaces if e["texture_mode"] == "pack")
    assert row["not_painted"] == sorted(
        e["material"] for e in surfaces if e["texture_mode"] != "pack")
    assert {e["pack"] for e in surfaces if e["texture_mode"] == "pack"} == {PACK}

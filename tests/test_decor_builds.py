"""
tests/test_decor_builds.py
--------------------------
Decor in builds (room-decor spec task 9; Reqs 6.4, 9, 10.3, 10.5, 10.6, 12.2, 12.3).

- Decor ``none`` builds step 10's bytes: the ``tests/test_layout_engine.py`` goldens, for
  every zone type (P6). Props come from the packs (S-465), so no build needs an install.
- Dungeon, city and outdoor-dungeon builds place Props, pack each model in use
  once with one ZON object per Prop, keep the TER unchanged, write the sidecar's
  ``props``/``dressing``/``decor_drops`` and the GLB ``decor`` mesh, give the same
  ``.eqg`` for the same inputs, and pass the gate, where decor's own room check
  agrees with it (P13).
- P9: one ZON light per light-bearing Prop, and every room's own light stays.

Built ``.eqg`` files live in ``tmp_path`` only.
"""

from __future__ import annotations

import hashlib
import json
import math

import numpy as np
import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from core.zon import ZonFile
from generators.builder import ZoneBuilder
from tests.test_file_light import scene_lamps
from tests.test_layout_engine import GOLDENS


#: Decorated builds: zone type -> (ZonePlan fields, seed). Pinned seeds whose
#: Normal build passes the gate first time (see the commit body for the rate).
DECORATED = {
    "dungeon": (dict(zone_type="dungeon"), 4),
    "city": (dict(zone_type="city"), 5),
    # seed 2: task 14's retune left seed 1 with no banner for the banner test to look at;
    # seed 4: random placement task 11 (room sizes vary) left seeds 1-3 with none
    # seed 9: step 407's full-size dais stands in front of the west wall seed 4's room_4 hung
    # its banner on; seeds 5, 7 and 8 hang none, and seed 6 sinks a hay prop 0.012 u (S-407 archive)
    "outdoor_dungeon": (dict(zone_type="outdoor_dungeon", room_count=5), 9),
}


#: A decorated Theme Tomb build's ``.eqg`` hash (decor-rules task 3), captured before the
#: tomb's decor moved into ``rules/decor/layers/tomb.toml``: the move keeps its bytes.
#: Recaptured by winding-routes task 5: two floor POIs keep a body's radius off the outline
#: walls, and their Dressing follows them. Recaptured by random placement task 12: a shaped
#: room's Spine runs from each door to its Core's edge, so Features leave that way clear.
#: Recaptured by vertical travel task 2: corr_1's 102 u climb rests at landings, 5 flights
#: of 20.4 u where it was 2 of 51 u.
#: Recaptured by step 106 task 1: models draw at stock's median scale, no longer held to 0.5-2
#: (the room, walls and lights unchanged; its Props' sizes and the draws after them move).
#: Recaptured by step 116 task 1: a sunk room keeps its sink with elevation on, so the floors move.
#: Recaptured by step 140 task 1: corr_1's stair tower has a 5 u dividing wall between its lanes.
#: Recaptured by step 145 task 1: room_4's (vault) boss Flank, every ring spot on its walkway,
#: takes floor off it. Recaptured by step 148 task 1: a POI's Flank and Behind take their side
#: from the door nearest the POI, not the mean of the room's doors. Recaptured by step 151
#: task 1: a POI's way in is the door toward the entrance (room_2's altar).
# Every .eqg golden below recaptured once, deliberately, on 2026-11-28: the .zon is
# written as version 1 (core/zon.py), which the RoF2 client needs to show objects.
# TOMB recaptured by S-241 task 1 (room surfaces drawn from the texture library): its four room
# .dds entries alone; the TER, ZON and every model identical.
# TOMB recaptured by S-252 task 1 (a corridor's end floor stops at the room's wall plane): the
# TER alone; with the trim switched off the build is the old hash.
# Again by S-256 (door joins: corridor walls, ceilings and slopes end at the wall plane);
# with geometry.py, transitions.py and sqlexport.py as before step 256 the build is the old hash.
# TOMB recaptured by S-292 task 1 (a built room's floor UVs laid from its wall corner): the
# TER's floor UVs alone; with geometry's _lay_floor_grid switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# Recaptured again by S-311 task 1 (a built room sized in whole tiles of its floor): all five
# tomb rooms resized to 28.1 u tiles (room_4 156.0 -> 140.5 u square, room_0 65.8 x 80.6 ->
# 56.2 x 84.3 u), so the whole build moved with them.
# Recaptured again by S-328 task 2 (floor cuts): room_2, a ritual chamber, takes a sunken floor
# 7.38 u down with steps on its E side; with room_layouts._cut switched off the build is the old
# hash.
# Recaptured again by S-333 task 1 (cuts carved before the solids, on their own stream): room_1,
# a ritual chamber, now takes a sunken floor 6.6 u down (steps W), and room_2's is 6.04 u down
# (was 7.38).
# Recaptured at the merge of S-337 (floor variety seeded by the picture) over S-333 and S-336.
# Recaptured again by S-359 task 1 (a floor Prop sunk as deep as stock sinks it): room_1's
# BHROCK1 (z 3.32 -> 0.05) and room_4's BHROCK3 (101.05 -> 97.06) sit down in the floor; nothing
# else moved.
# Recaptured by S-363 task 1: the ZON gains the entryway's light (`entry_light`); with it and the
# fill lights switched off the build is the old hash.
# Recaptured by S-369 task 1: the entryway takes a new shape (its corridor, safe point and light
# alone move in the spec).
# Recaptured by S-377 task 1: decor alone moves (the room kinds' lights cut for webs, rocks and
# furniture; the corridors furnished and lit by their floor area); the geometry is unchanged.
# Recaptured by S-355 task 1 (every door meets its room's wall), at its merge over S-359: all five
# rooms' outlines move, and the features, POIs and prop hints that sit on them (room_1, room_2,
# room_4); nothing else in the Zone_Spec. Again at its merge over S-363, with S-355's per-line
# chance streams (each decor line rolls on a stream of its own), so the Props move too. Again at its
# merge over S-369 and S-377: S-355's outlines under the new entryway, S-377's decor with the
# per-line streams, and S-355's dungeon kind weights (decision 7: fewer tables, more debris).
# Recaptured by S-365 task 1 (a boss's throne stands behind or beside it, not in front): room_4's
# VELIUMTHRONE200 moves from (377.1, -14.1) out in front of the boss to (374.1, -17.3) beside it at
# its wall, and the BHROCK6 drawn after it from (351.5, 0.8) to (357.5, 8.8); nothing else.
# Recaptured by S-355's fix-forward: a collar cuts no Cells, and a facet room's corner cuts stop
# short of its doors' floor (the Outlines, and the decor on them).
# Recaptured by S-383 task 1: room_2, a grid room, keeps a corner notch by its door (its Outline,
# and the decor on it); corridors unchanged.
# Recaptured by S-387 task 1: room_0, a hewn room, cuts its corner by a door at 45 degrees (its
# Outline, and the decor on it); corridors unchanged.
# Recaptured by S-397 task 1 (each race's own room height: every room lower, its walls, ceiling
# and the decor on them; the Levels and stairs with them).
# Recaptured by S-412 task 1 (built rooms round toward their size class): room_0 56.2 x 84.3 ->
# 84.3 square, room_3 112.4 -> 84.3 square, room_4 (the great hall) 140.5 -> 156.0 square, and the
# decor on them; centres and the graph unchanged.
# Recaptured by S-426 task 1 (a dais room draws its dais first and takes the top of its race's
# bands): room_2 84.3 x 56.2 x 23.4 -> 112.4 x 84.3 x 46.8 with a 5.1 u stage wall to wall on its
# north side, steps south; the rooms beside it shift about 2 u, and the decor on them.
# Recaptured by S-428 task 1 (a frame stands only where a door is meant, in a doorway material):
# corr_1's frame (room_1 to room_2, no door) is a plain opening; corr_3's (into room_4, a vault,
# which keeps its Door_Spot) stands in doorway_floor_stone_sand_trimsheet_wall, not tomb_wall.
# Recaptured after S-435 (a wall's texture runs on round its rooms: wall UVs only) and S-433.
# Recaptured by S-436 task 1 (a room with a pillar stands a Size_Class step taller): room_0
# 18.9 -> 26.73 u tall, its ceiling and the decor on it; the spec differs in nothing else.
# Recaptured by S-436 task 2 (a dungeon's rooms share one look): the tomb's rooms' materials.
# Recaptured by step 439 (wings claim grown branches): the treasury wing claims none here (its
# 1-in-10 chance is drawn on the layout's rng, and five rooms grow no free branch), as it laid
# out no rooms of its own before; the draw moved the rng, so the sizes moved: room_0 84.3 x 84.3
# -> 84.3 x 140.5 (four pillars), room_1 56.2 x 112.4 -> 112.4 x 56.2, room_2 loses its dais to
# room_3, room_4 156 x 156 -> 156 x 140.5. The graph, the types and the materials are unchanged.
# Recaptured on the merge of step 439 with origin's plinth lift (5f48bd29) and ossuary textures
# (a5d7270c, b05b9c4c, 398fceaf): with 5f48bd29^'s semantics.py and 828dbd95's crafted painter
# and materials.toml on the merge, the hash is step 439's again; neither revert alone gets it.
# Recaptured after origin's ossuary footing (240f56f2, S-453): the ossuary gains its brick ledge;
# with 240f56f2^'s geometry, materials, zone_spec, materials.toml and recipes the hash is 7c028b5d.
# Recaptured after origin's 3562ae7b (S-453): the ledge gives way to brick, a moulding course and
# bones painted on one flat wall; with 3562ae7b^'s geometry, materials, zone_spec and materials.toml
# the hash is 7a1f22d7 again.
# Recaptured after origin's 992f28e1 (the ossuary wall stands on the dungeon's own wall, a brick
# shelf and a moulding under the ceiling), 46968036 (a bone cornice), and 4a8e2e29, 2e052e2c,
# d2400c7d and f2df3317 (doorway surrounds and frames). With a6210c0c (992f28e1^) the hash is ef98e53c.
# Recaptured after origin's 6446e2dd (laid walls frame their doors in their own courses): 6446e2dd
# alone builds this hash; master without it (d167552e) builds 417897ac.
# Recaptured by S-455 task 2 (the tomb grows its own grammar, rules/topology/tomb.toml): a
# new room graph, so the whole build moves. With themes.toml's tomb row back on classic_eq the
# build is the old hash, 240629da.
# Recaptured by S-455 task 4's room view fix (wall Props settle on the TER as written, float32,
# as the room view reads it): the .zon alone, one light's y by one float32 step (3.8e-6 u);
# every object, Prop and other entry identical. With builder.py before the fix it is 7204d648.
# Recaptured 2026-12-21, traced merge by merge since the last capture; what moved it, each on purpose:
# c7c8a063 and d41ac698 (doorway frames), S-459's halls by theme and kept links, 55e0df1e (a slanted
# wall's corner), 7e32331b (a frame's foot), 5a33a152 and 42e2e1ab (the wings; frames from the wall's
# picture), b50bc42f (the tomb floor in running bond).
# Recaptured by S-465 task 4: its Props are the fixture pack's (their models, textures, ZON
# objects and lights); with the stock catalogue and an install it is 3eba4f31.
# Recaptured by S-455 task 9 (51bd7ea1, the tomb goes down a Level at a time to its vault): a new
# room graph. With tomb.toml before it (1d614759) the build is the old hash, 74fd0583.
# Recaptured by S-482 task 2 (the tomb's ceiling of roof slabs, then its colour (72, 70, 68)): only
# the ceiling material. With the ceiling row before S-482 (herringbone, (128, 120, 108)) the build
# is the old hash, 542e8a30; with the slabs at their first colour (104, 98, 90) it was 20e8b16d.
# Recaptured by S-487 tasks 1 and 3 (the bone walls' pictures, then the ossuary's cap renamed
# craft_trim_skulls): bb902ef5 -> 2cb62a25 -> 3810ca41, each through those pictures alone.
# Recaptured by S-487 task 6 (the sill's long slabs, laid across two wall tiles): 9b1799e3, through
# that picture and its size alone; then 418ade82, through the sill's u alone (its joints mid-brick).
# Recaptured by S-483 task 11 (a doorway frame's two sides step alike, a wide stone's picture drawn
# across the whole stone): the frame round the ossuary's doorway.
# Recaptured by S-487 task 7 (skulls sized to the player): acd8b84b, through the bone walls' pictures
# alone.
# Recaptured by S-487 task 8 (the ossuary's stone band whole and level, and the lintels that break
# it): c4ac9648, through the bone room's walls and door frames alone.
# Recaptured by S-488 task 4 (a rough corridor's walls in 8 u pieces, not 16): the build has two rough
# corridors; the entry moves, its walls and its two rocks, and nothing else.
# Recaptured by S-493 tasks 1 and 5: rock walls bring their own roofs, laid floors and roofs lie
# flat, and the features that read a floor's rise follow.
# TOMB recaptured by S-501 task 1:
# a dungeon draws the painted pictures with no setting, and its carved bands and panels lie on
# their courses.
# And by S-502 task 1: its bare halls take pillars.
# And by S-500 task 14 (the pack's laid stone softer): the build's picture entries
# alone; the old pack rebuilds the old bytes.
# Re-pinned by S-494 tasks 3, 4 and 8: cut sides wear stone, panels sit in their wall's bond and show
# their whole carving; four floor props and one light of a low room take other places beside them.
# Recaptured by S-504 task 1: the .zon's lamps as the client reads them, and a dungeon's stored
# light (.lit); with both turned off the old pin is built.
# Re-pinned by step 497 task 11: the bridge's rails are low walls of the door frames' stone.
# Recorded with S-504/3 (dungeon lamps at half colour), S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors) and S-500/15, S-494/11 and S-502/9 (what stands in rooms): room_4 takes two more pillars.
# Recorded with step 497 task 20: frames along the long passages, the passage props beside them.
# Recorded with S-493/8 and S-494/13: a spiral stair's underside is eased.
# Recorded with step 497 tasks 14 and 15: a rim of cut stone round a drop, step fronts in whole stones.
# Re-pinned by step 497 task 21: a platform's and a block's cap stands upright over a short slant
# (a91ff7bc: more faces on the daises, and their corners in the stored light) and the small slips
# (bb1651f8: the stones' places on daises, their steps, the plinth and the pillars). The .zon, the
# spec and the light of every corner that stayed are the same.
# Re-pinned by step 497 task 22: the picture on the sides and ends of its two level bridge rails.
# S-426 task 5: a drawn stage is found past a wall's jog (room_2's runs wall to wall).
# S-506 task 3: one passage 8 u long, its two linings meet (terrain and light).
# Re-pinned on 2026-12-31: the tomb's carved panel is the one accepted anew (its .dds alone).
# Recaptured by S-494 task 14 (no strip of another stone across a doorway): its sills gone (TER and light).
# Recaptured by S-509 task 4: a build's Props are the accepted pieces' and the made ones' first.
# And recorded with S-509 tasks 1 and 2 (pictures and flames), merged from master.
TOMB = (dict(zone_type="dungeon", dungeon_theme="tomb"), 4,
        "f7e4c4543700c28c90b1b99b6b98f8dee62a6a02e9aa44edf849f33747c3825d")


def _spec(fields, seed, decor, name="dec"):
    spec = plan_to_spec(ZonePlan(name=name, **fields).validate(), seed=seed)
    spec.decor = decor
    return spec


def _eqg_hash(path) -> str:
    return hashlib.sha256(path.read_bytes()[:-4]).hexdigest()


def _zon(arc: PfsArchive) -> ZonFile:
    name = next(f for f in arc.list_files() if f.lower().endswith(".zon"))
    return ZonFile.from_bytes(arc.get(name))


# ---------------------------------------------------------------------------
# Decor none: step 10's bytes
# ---------------------------------------------------------------------------

@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(GOLDENS))
def test_decor_none_is_step_10_bytes(tmp_path, label):
    """Req 6.4 / 12.2 (P6): an explicit Decor ``none`` builds the golden bytes."""
    fields, seed, _spec_golden, eqg_golden = GOLDENS[label]
    spec = plan_to_spec(ZonePlan(name=f"g_{label}", **fields).validate(), seed=seed)
    spec.decor = "none"
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    assert _eqg_hash(result.eqg_path) == eqg_golden
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    assert "decor" not in side
    assert all("props" not in r for r in side["rooms"])


@pytest.mark.slow
@pytest.mark.parametrize("label", ["dungeon", "city", "outdoor_dungeon"])
def test_props_need_no_install(tmp_path, monkeypatch, label):
    """S-465-Req-5: Decor wanted with no install places the packs' Props, with no warning."""
    monkeypatch.setenv("EQ_PATH", str(tmp_path / "no_install_here"))
    fields, seed, _spec_golden, eqg_golden = GOLDENS[label]
    spec = plan_to_spec(ZonePlan(name=f"g_{label}", **fields).validate(), seed=seed)
    spec.decor = "normal"
    result = ZoneBuilder(spec).build(output_dir=tmp_path / "out", write_glb=False)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    assert side["decor"]["props"] > 0 and _eqg_hash(result.eqg_path) != eqg_golden
    assert not [w for w in result.warnings if w.startswith("decor_none")]


def test_decor_rides_in_the_spec_json():
    """The control and the decor seed round-trip, and are left out while unset."""
    from generators.zone_spec import ZoneSpec

    spec = ZoneSpec(name="x")
    assert "decor" not in spec.to_dict() and "decor_seed" not in spec.to_dict()
    spec.decor, spec.decor_seed = "dense", 42
    back = ZoneSpec.from_dict(spec.to_dict())
    assert (back.decor, back.decor_seed) == ("dense", 42)


def test_pipeline_resolves_an_unset_control_to_the_default():
    """An unset control takes the schema's default, none (decor-off step 34), not the rules'
    own default level; a chosen level is kept."""
    from ai.schema import DEFAULT_DECOR
    from generators.pipeline import _with_decor
    from generators.zone_spec import ZoneSpec

    assert DEFAULT_DECOR == "none"
    assert _with_decor(ZoneSpec(name="x")).decor == DEFAULT_DECOR
    for level in ("none", "sparse", "normal", "dense"):
        assert _with_decor(ZoneSpec(name="x", decor=level)).decor == level


# ---------------------------------------------------------------------------
# Decorated builds
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def decorated(tmp_path_factory):
    """Each zone type built with Decor ``none`` and ``normal`` (GLB on)."""
    out = {}
    for label, (fields, seed) in DECORATED.items():
        for decor in ("none", "normal"):
            spec = _spec(fields, seed, decor)
            root = tmp_path_factory.mktemp(f"{label}_{decor}")
            result = ZoneBuilder(spec).build(output_dir=root, write_glb=True)
            out[label, decor] = (spec, result)
    return out


def _rows(side, sites: bool = True) -> list:
    """Every Prop row of a sidecar in ZON order: rooms, then corridors (world-sockets task
    14), then Sites (task 20)."""
    return ([p for r in side["rooms"] for p in r.get("props", [])]
            + [p for c in side.get("corridors", []) for p in c.get("props", [])]
            + ([p for s in side.get("sites", {}).get("sites", []) for p in s.get("props", [])] if sites else []))


def _loaded(result):
    arc = PfsArchive.from_file(result.eqg_path)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    return arc, _zon(arc), side


@pytest.mark.slow
def test_a_decorated_dungeons_gltf_holds_its_props(decorated):
    """S-465: a build's Props come from the packs, so the glTF for game engines holds every one
    as a mesh where the ZON places it, and leaves nothing out."""
    from exporters import gltf
    from tests.test_gltf_export import Read

    _spec_, result = decorated["dungeon", "normal"]
    _arc, zon, side = _loaded(result)
    got = Read(gltf.glb(result.scene))
    assert got.doc["asset"]["extras"]["left_out"] == {"models": 0, "placements": 0}
    props = [got.doc["nodes"][k] for k in got.nodes["props"]["children"]]
    assert len(props) == side["decor"]["props"] > 0
    meshes = {got.doc["meshes"][n["mesh"]]["name"] for n in props}
    assert len(meshes) == side["decor"]["models"]
    assert all(m.startswith("prop_") for m in meshes)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_props_are_packed_once_and_placed_one_object_each(decorated, label):
    """Req 10.5: each model in use packed once, one ZON object per Prop; the
    TER is the same whatever the Props (Req 6.4)."""
    _spec_, plain = decorated[label, "none"]
    spec, result = decorated[label, "normal"]
    arc, zon, side = _loaded(result)
    props = _rows(side)
    assert props, "no Props placed"
    objs = [o for o in zon.objects if o.name.startswith("decor_")]
    assert len(objs) == len(props) == side["decor"]["props"]
    used = [zon.models[o.model_id] for o in objs]
    assert all(f.startswith("prop_") and f.endswith(".mod") for f in used)     # the packs' models
    assert len(zon.models) == len(set(zon.models))
    files = set(arc.list_files())
    assert set(used) <= files
    assert len(set(used)) == side["decor"]["models"]
    for o, p in zip(objs, props):
        assert (o.x, o.y, o.z) == pytest.approx((p["x"], p["y"], p["z"]), abs=1e-3)
        assert o.scale == pytest.approx(p["scale"], abs=1e-3)
    ter = f"ter_{spec.name}.ter"
    assert arc.get(ter) == PfsArchive.from_file(plain.eqg_path).get(ter)
    # Their textures are packed and in the manifest as ``decor``.
    decor_tex = [e for e in side["textures"] if e["texture_mode"] == "decor"]
    assert decor_tex and all(e["texture"] in files for e in decor_tex)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_sidecar_lists_props_dressing_and_drops(decorated, label):
    """Req 10.3: per room ``props``, ``dressing`` by POI and ``decor_drops``."""
    spec, result = decorated[label, "normal"]
    _arc, _zon_, side = _loaded(result)
    rooms = {r["id"]: r for r in side["rooms"]}
    assert set(rooms) == {r.id for r in spec.rooms}
    for room in spec.rooms:
        rec = rooms[room.id]
        assert {"props", "dressing", "decor_drops"} <= set(rec)
        for p in rec["props"]:
            assert {"key", "kind", "x", "y", "z", "yaw", "mount"} <= set(p)
        for d in rec["dressing"]:
            assert 0 <= d["poi"] < len(room.pois)
            assert d["purpose"] == room.pois[d["poi"]].purpose
        for d in rec["decor_drops"]:
            assert d["reason"]
    assert result.glb_path is not None and b'"decor"' in result.glb_path.read_bytes()


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_props_pass_the_gate_and_decor_agrees(decorated, label):
    """The gate on a decorated build (Req 2, 12.2), and decor's own room check
    agrees with it (P13): both find nothing."""
    from generators.pipeline import _traversal_report

    spec, result = decorated[label, "normal"]
    _arc, _zon_, side = _loaded(result)
    report = _traversal_report(result.scene, spec, None)
    failures = [o.reason for o in report.outlines if not o.ok]
    assert report.passed and report.corridors_passed and not failures, failures
    assert side["decor"]["check"] == []


@pytest.mark.slow
@pytest.mark.parametrize("label, seed", [("dungeon", 101), ("dungeon", 105), ("outdoor_dungeon", 119),
                                         ("outdoor_dungeon", 4)])
def test_decor_agrees_with_the_gate_where_it_once_didnt(tmp_path, label, seed):
    """P13: seeds where placement once kept Props the gate failed (a chest shutting a
    treasure POI in a corner, floor by a wall read as walkable, a 2.97 u chest on floor
    sloping away read as one step) now pass both."""
    from generators.pipeline import _traversal_report

    fields = dict(zone_type=label, **({"room_count": 5} if label == "outdoor_dungeon" else {}))
    spec = _spec(fields, seed, "normal")
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    assert side["decor"]["props"] > 0 and side["decor"]["check"] == []
    report = _traversal_report(result.scene, spec, None)
    failures = [o.reason for o in report.outlines if not o.ok]
    assert report.passed and not failures, failures


@pytest.mark.slow
def test_a_dais_tops_edge_is_no_way_through(tmp_path):
    """Cave graph dramatic 28 rooms, seed 1752055716 (winding-routes task 5): room_11's boss
    stands on a dais, and decor read a strip of the dais top 0.5 u from its edge as the one
    way from the steps past the boss's crystals; the gate's 2 u samples had none there, so
    it cut 748 u^2 of the top and the boss off. ``walk`` now keeps a half-width off a drop
    edge (``placement._near_drop``). Re-pinned by S-432 (the climax at the deep end: the boss
    moved off room_11): seed 1752055717's room_27, the first seed from 1752055716 whose boss
    stands in a dais room; again by S-432 task 8 (the climax at the far end as built: that
    boss moved to room_17, no dais): seed 1752055718's room_27, the first from 1752055717."""
    from generators.pipeline import _traversal_report, _with_decor

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": 28, "verticality": "dramatic",
                                   "layout": "graph", "dungeon_theme": "cave", "decor": "normal"}, [])
    plan.name = "dais"
    spec = _with_decor(plan_to_spec(plan, seed=1752055718, warnings=[]))
    room = next(r for r in spec.rooms if r.id == "room_27")
    assert any(f.kind == "dais" for f in room.features), "the layout moved: re-pin"
    assert any(p.purpose == "boss" for p in room.pois), "the layout moved: re-pin"
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = _traversal_report(result.scene, spec, None)
    failures = [o.reason for o in report.outlines if not o.ok]
    assert report.passed and not failures, failures


def _cave_graph(tmp_path, verticality, rooms, seed, room_id):
    """A cave graph build at Winding 2 (winding-control task 4) and the gate's verdict."""
    from generators.pipeline import _traversal_report, _with_decor

    plan = ZonePlan.from_controls({"zone_type": "dungeon", "room_count": rooms, "verticality": verticality,
                                   "layout": "graph", "dungeon_theme": "cave", "winding": 2,
                                   "decor": "normal"}, [])
    plan.name = "wind2"
    spec = _with_decor(plan_to_spec(plan, seed=seed, warnings=[]))
    room = next(r for r in spec.rooms if r.id == room_id)
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    report = _traversal_report(result.scene, spec, None)
    return room, report, [o.reason for o in report.outlines if not o.ok]


@pytest.mark.slow
def test_a_diagonal_lane_is_a_way_through(tmp_path, monkeypatch):
    """Cave graph flat 19 rooms, seed 2096692951, Winding 2: room_17's top floor joins its
    doors by a lane one cell wide running corner to corner between the dais and the wall. Decor
    read it shut (side-by-side steps only) and joined that floor round the dais's foot instead,
    so a gem dressing its POI shut the lane and cut 476 u^2 off on the gate. ``walk`` is now
    read corner to corner too (``Room._diag_joined``). Built unjittered (winding-control task 8 moved
    the cave's rooms off the lattice), so the room is the one the regression was found in.
    Re-pinned by random placement task 11 (room sizes vary; seed 2096692951 has no dais now)
    and again by task 12 (the Spine to the Core moved seed 42's room_1): seed 191's room_7
    has the same shape, floor joined to the doors only corner to corner (64 cells), 35 of them
    within 6 u of the dais. Of seeds 0-200 it has the most such cells beside a dais. Built with
    no floor feature pools (step 328), as the room was found: its crystal grotto's mirror pool
    takes the far end the dais stood on. Re-pinned by S-432 (the climax at the deep end, the
    way down on the main path; seed 191 has no dais in room_7 now): seed 6's room_6, the most
    such cells beside a dais of seeds 0-200 (69, all 69 joined only corner to corner within
    6 u of the dais). Seed 13's room_2 since step 439 (wings claim grown branches): seed 6's
    room_6 has no dais now; 13 is the first seed from 6 with a dais room holding at least the
    35 such cells within 6 u of its dais that seed 191's room_7 had (116, all within 6 u).
    Seed 692's room_6 since the wing layers went back on their themes and this week's layout
    changes (drop floors, the fortress courtyard, the crossing-split cap, Districts before
    placement): seed 13's room_2 has no dais now; 692 is the first seed from 13 with a dais
    room holding at least 35 such cells (58, 38 within 6 u; seeds 14-691 at most 32)."""
    monkeypatch.setattr("generators.layout.JITTER_PROFILES", frozenset())
    monkeypatch.setattr("generators.semantics.FLOOR_POOLS", {})
    room, report, failures = _cave_graph(tmp_path, "flat", 19, 692, "room_6")   # 13's room_2 until the wings
    assert any(f.kind == "dais" for f in room.features), "the layout moved: re-pin"
    assert report.passed and not failures, failures


@pytest.mark.slow
def test_a_hollow_prop_over_the_core_keeps_the_doors_wide(tmp_path):
    """Cave graph dramatic 26 rooms, seed 770923935, Winding 2: a rock over room_7's middle is
    hollow at head height, and the gate took a 10-sample hole in it for the core, which no door
    reaches. Decor's clear-width reading now counts cells deep inside a Prop's plan as maybe
    free (``Room._wide_doors``). Re-pinned by S-432 (its layouts moved; room_7 has no two
    throats now): seed 770923937's room_25, the first room from 770923935 with two throats
    where a Prop's plan holds wide cells nearer the middle than any free one (the case
    ``_wide_doors`` reads as maybe free). Re-pinned by S-438 (the climax laid out again where it
    had to move; room_25 has three throats now): seed 770923955's room_20, the first room from
    770923937 with two throats where ``_wide_doors``, checking a Prop, takes a cell inside a
    Prop's plan (by ``WIDE_RADIUS``) as maybe free nearer the middle than any wide cell the
    Props may leave free. (770923937's room_25 never reached that reading: its doors were only
    read with no Prop down.) Seed 770923958's room_19 since step 439 (wings claim grown
    branches): 770923955's room_20 still takes that reading but has no two throats now;
    770923958's room_19 is the first room from 770923955 with two throats that does."""
    room, report, failures = _cave_graph(tmp_path, "dramatic", 26, 770923958, "room_19")   # 770923955 room_20 until 439
    assert room.outline is not None and len(room.outline.throats) == 2, "the layout moved: re-pin"
    assert report.passed and not failures, failures


@pytest.mark.slow
def test_a_dais_over_the_middle_still_has_its_doors_checked_wide(tmp_path):
    """Cave graph dramatic 21 rooms, seed 644918873, Winding 2 (winding-control task 10): a
    dais over room_12's middle, its steps the gate's core (the nearest sample at the room's
    level). Decor aimed at the dais top and, with its half-cell slack, read the steps' foot shut,
    so no door had a wide way and no Prop was checked; a crystal and a stalactite shut both
    ways round the dais (throat_narrow, door S). ``_wide_doors`` now aims as the gate does and,
    when no door reads wide, reads the walls at the gate's own radius. Re-pinned by random
    placement task 11 (room sizes vary; seed 644918873 has no dais now) and again by task 12
    (seed 1's room_17 lost its dais): seed 2's room_4, a dais room where again no door reads
    wide at the half-cell slack (the fallback runs). Re-pinned by cave clumps task 3 (throats
    moved the cave's rooms; seed 2 has no dais now): seed 8's room_17, a dais room where the
    fallback runs. Re-pinned by S-355 task 1 (every door meets its room's wall; seed 8's dais
    moved to room_2, where the fallback doesn't run): seed 0's room_16, the first seed's dais room
    where it runs. Re-pinned by S-385 task 1 (a voronoi room's corner cut by its doors' floor; seed
    0's room_16 has no dais now): seed 0's room_13, the first seed's dais room where it runs.
    Re-pinned by S-397 task 1 (each race's own room height: lower rooms leave less headroom for a
    dais, and seed 0 has none now): seed 16's room_3, the first seed's dais room where it runs.
    Re-pinned by S-432 (the climax at the deep end; seed 16's room_3 has no dais now): seed 0's
    room_8, the first seed's dais room where it runs. Re-pinned by the wing layers (seed 0's
    room_8 has no dais now; seeds 0-2 have no dais room where it runs): seed 3's room_20."""
    room, report, failures = _cave_graph(tmp_path, "dramatic", 21, 3, "room_20")
    assert any(f.kind == "dais" for f in room.features), "the layout moved: re-pin"
    assert report.passed and not failures, failures


@pytest.mark.slow
def test_same_inputs_same_eqg(tmp_path):
    """Req 12.3: the same inputs and install give the same ``.eqg`` (footer aside)."""
    fields, seed = DECORATED["dungeon"]
    a = ZoneBuilder(_spec(fields, seed, "normal")).build(output_dir=tmp_path / "a", write_glb=False)
    b = ZoneBuilder(_spec(fields, seed, "normal")).build(output_dir=tmp_path / "b", write_glb=False)
    assert _eqg_hash(a.eqg_path) == _eqg_hash(b.eqg_path)


@pytest.mark.slow
def test_a_tomb_build_keeps_its_bytes(tmp_path):
    """The Theme Tomb golden: a decorated tomb build's ``.eqg`` (footer aside)."""
    fields, seed, golden = TOMB
    result = ZoneBuilder(_spec(fields, seed, "normal")).build(output_dir=tmp_path, write_glb=False)
    assert _eqg_hash(result.eqg_path) == golden


@pytest.mark.slow
def test_the_tomb_layer_darkens_a_temple(tmp_path):
    """The shipped tomb layer chosen on a Theme Temple build changes its Props (its own Weights
    reach every room, not only tomb-themed ones): fewer lights, the rooms the same. Before the
    fix it gave the temple's Props unchanged."""
    from generators.builder import with_decor_layers

    def props(layers):
        spec = with_decor_layers(_spec(dict(zone_type="dungeon", dungeon_theme="temple"), 4, "normal"), layers)
        result = ZoneBuilder(spec).build(output_dir=tmp_path / "+".join(layers or ("plain",)), write_glb=False)
        side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
        return side, [(p["kind"], p["category"]) for r in side["rooms"] for p in r["props"]]

    side, plain = props(())
    side_t, tomb = props(("tomb",))
    assert side_t["decor"]["layers"] == ["tomb"]
    assert tomb != plain
    lights = lambda ps: sum(c == "light" for _, c in ps)
    assert lights(tomb) < lights(plain), (lights(tomb), lights(plain))
    assert [r["center"] for r in side_t["rooms"]] == [r["center"] for r in side["rooms"]]


@pytest.mark.slow
def test_decor_seed_changes_only_props(tmp_path):
    """A decor seed rerolls Props and leaves the TER alone (Req 10.2, P10)."""
    fields, seed = DECORATED["dungeon"]
    spec_a = _spec(fields, seed, "normal")
    spec_b = _spec(fields, seed, "normal")
    spec_b.decor_seed = seed + 1
    a = ZoneBuilder(spec_a).build(output_dir=tmp_path / "a", write_glb=False)
    b = ZoneBuilder(spec_b).build(output_dir=tmp_path / "b", write_glb=False)
    arc_a, arc_b = PfsArchive.from_file(a.eqg_path), PfsArchive.from_file(b.eqg_path)
    ter = f"ter_{spec_a.name}.ter"
    assert arc_a.get(ter) == arc_b.get(ter)
    side_a = json.loads(a.sidecar_path.read_text(encoding="utf-8"))
    side_b = json.loads(b.sidecar_path.read_text(encoding="utf-8"))
    assert [r.get("props") for r in side_a["rooms"]] != [r.get("props") for r in side_b["rooms"]]


def _own_lights(spec) -> list:
    """The ZON's lights before any Prop's: the rooms' own, then the entryway's (step 363)."""
    from generators.layout import entryway_of
    return [l.id for l in spec.lights] + (["entry_light"] if entryway_of(spec) else [])


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_light_one_zon_light_per_light_bearing_prop(decorated, label):
    """P9 (Req 9.1): one ZON point light per light-bearing Prop, near it, and
    every room's own light stays."""
    spec, result = decorated[label, "normal"]
    _arc, zon, side = _loaded(result)
    lit = [p for p in _rows(side) if p["category"] == "light"]
    assert lit, "no light-bearing Prop placed"
    lamps = scene_lamps(zon)
    names = [l.name for l in lamps]
    assert [n for n in names if not n.startswith("decor_")] == _own_lights(spec)
    extra = [l for l in lamps if l.name.startswith("decor_light_")]
    assert len(extra) == len(lit) == side["decor"]["lights"]
    for light, p in zip(extra, lit):
        # (a model may be drawn wholly over its origin: GENTORCH700 from 12 to 17.4 u up)
        reach = max(p["w"], p["d"], abs(p["h"]), abs(p["below"])) * 1.5 + 1.0
        assert math.dist(light.position, (p["x"], p["y"], p["z"])) <= reach


# ---------------------------------------------------------------------------
# Task 13: the first look's findings, on the built zone itself
# ---------------------------------------------------------------------------

def _placed(result):
    """(sidecar row, world vertices (V, 3), the terrain's triangles (T, 3, 3) and their
    declared normals (T, 3)) for every Prop of a built zone, read from the ``.eqg``."""
    import numpy as np
    from core.ter import TerFile

    arc, zon, side = _loaded(result)
    ter = TerFile.from_bytes(arc.get(next(f for f in arc.list_files() if f.startswith("ter_") and f.endswith(".ter"))))
    v = np.array([(p.x, p.y, p.z) for p in ter.vertices])
    vn = np.array([(p.nx, p.ny, p.nz) for p in ter.vertices])
    idx = np.array([(p.v1, p.v2, p.v3) for p in ter.polygons])
    rows = _rows(side)
    objs = [o for o in zon.objects if o.name.startswith("decor_")]
    models = {}
    out = []
    for o, p in zip(objs, rows):
        f = zon.models[o.model_id]
        if f not in models:
            m = TerFile.from_bytes(arc.get(f))
            models[f] = np.array([(q.x, q.y, q.z) for q in m.vertices])
        c, s = math.cos(o.yaw), math.sin(o.yaw)
        rot = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        out.append((p, models[f] @ rot.T * o.scale + (o.x, o.y, o.z)))
    return out, v[idx], vn[idx].mean(axis=1)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_floor_props_stand_on_the_floor_under_them(decorated, label):
    """Task 13 finding 3 (a box below the world): every floor and raised Prop's model, as
    the ``.eqg`` places it, has its bottom no lower than the lowest floor of the built mesh
    under its plan, less as deep as stock sinks it (S-359-Req-1: a floor stalagmite or rock
    stands sunk its ``observed.foot``), and its top over the highest."""
    import numpy as np
    from generators.builder import shelf
    from generators.decor.placement import _foot_sink, rescaled, size_of
    from generators.room_context import _sample

    cat = shelf().catalogue

    _spec_, result = decorated[label, "normal"]
    props, tri, normal = _placed(result)
    up = tri[normal[:, 2] > 0.5]
    n = 0
    for p, w in props:
        if p["mount"] not in ("floor", "raised"):
            continue
        lo, hi = w.min(axis=0), w.max(axis=0)
        # Floors that reach into the prop's height band: a triangle may rise past the top
        # elsewhere (a 40 u terrain cell on a slope) and still be the ground under the prop,
        # so it's the sampled heights over the top that are dropped, not the triangle.
        near = up[(up[:, :, 2].min(axis=1) <= hi[2]) & (up[:, :, 2].max(axis=1) >= lo[2] - 20.0)]
        xs, ys = np.arange(lo[0], hi[0] + 0.01, 0.5), np.arange(lo[1], hi[1] + 0.01, 0.5)
        floor = np.full((len(xs), len(ys)), np.nan)
        for t in near:
            z = _sample(t[None], xs, ys, "max")
            z[z > hi[2]] = np.nan
            floor = np.fmax(floor, z)
        # the points under its plan (the model's own extent, turned with it)
        gx, gy = np.meshgrid(xs, ys, indexing="ij")
        c, s = math.cos(p["yaw"]), math.sin(p["yaw"])
        mid = (lo + hi) / 2
        lx = c * (gx - mid[0]) + s * (gy - mid[1])
        ly = -s * (gx - mid[0]) + c * (gy - mid[1])
        inside = (np.abs(lx) <= p["w"] / 2) & (np.abs(ly) <= p["d"] / 2) & ~np.isnan(floor)
        if not inside.any():
            continue
        n += 1
        under = floor[inside]
        sz = size_of(cat.models[p["key"]])
        sink = _foot_sink(rescaled(sz, p["scale"])) if p["mount"] == "floor" else 0.0
        assert lo[2] >= under.min() - sink - 0.01, (p["key"], lo[2], under.min(), sink)
        assert hi[2] > under.max(), (p["key"], hi[2], under.max())
    assert n > 3


def _wall_samples(tri, normal, w):
    """The level-facing triangles within 2 u of the vertices ``w``, sampled every ~0.25 u,
    with each sample's triangle's declared normal (into the room)."""
    import numpy as np

    walls = np.abs(normal[:, 2]) < 0.2
    tri, normal = tri[walls], normal[walls]
    lo, hi = w.min(axis=0) - 2.0, w.max(axis=0) + 2.0
    near = np.all((tri.max(axis=1) >= lo) & (tri.min(axis=1) <= hi), axis=1)
    pts, nrm = [np.zeros((0, 3))], [np.zeros((0, 3))]
    for t, nv in zip(tri[near], normal[near]):
        k = max(1, int(math.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0])) / 0.25)))
        a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij")
        keep = a + b <= k
        a, b = a[keep] / k, b[keep] / k
        pts.append(t[0] + a[:, None] * (t[1] - t[0]) + b[:, None] * (t[2] - t[0]))
        nrm.append(np.repeat(nv[None], len(a), axis=0))
    return np.vstack(pts), np.vstack(nrm)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_wall_props_are_flush_with_the_wall_mesh(decorated, label):
    """Task 13 finding 2: every wall Prop's back is within 1 u of the built wall mesh (on a
    rough wall too), and the model stands in front of the wall, not in it."""
    import numpy as np
    from scipy.spatial import cKDTree

    _spec_, result = decorated[label, "normal"]
    props, tri, normal = _placed(result)
    n = 0
    for p, w in props:
        if p["mount"] != "wall":
            continue
        n += 1
        pts, nrm = _wall_samples(tri, normal, w)
        assert len(pts), p
        d, i = cKDTree(pts).query(w)
        assert d.min() <= 1.0, (p["key"], float(d.min()))
        # in front of the wall: its middle on the room's side of the wall nearest it
        mid = w.mean(axis=0)
        _d, j = cKDTree(pts).query(mid)
        assert float((mid - pts[j])[:2] @ nrm[j][:2]) > 0.0, p["key"]
    assert n > 0


@pytest.mark.slow
def test_banners_show_in_the_glb_in_front_of_their_wall(decorated):
    """Task 13 finding 1: banners were placed (the sidecar had them) but hung behind the
    wall face (MISTBANNER's cloth is 0.9 u behind its origin, which stood 0.14 u off the
    wall). The build's banners are in the GLB ``decor`` mesh with drawn colour and their
    cloth on the room's side of the wall."""
    from scipy.spatial import cKDTree

    _spec_, result = decorated["outdoor_dungeon", "normal"]
    props, tri, normal = _placed(result)
    banners = [(p, w) for p, w in props if p["kind"] == "banner"]
    assert banners, "the pinned build places no banner"
    for p, w in banners:
        pts, nrm = _wall_samples(tri, normal, w)
        _d, j = cKDTree(pts).query(w)
        ahead = np.einsum("ij,ij->i", (w - pts[j])[:, :2], nrm[j][:, :2])
        assert ahead.min() > -0.05, (p["key"], float(ahead.min()))     # none of it in the wall
    doc, parts = _decor_parts(result.glb_path)
    verts = np.concatenate([p["position"] for p in parts])
    faces = np.concatenate([p["triangles"] + at for p, at in zip(parts, np.cumsum(
        [0, *(len(p["position"]) for p in parts)]))])
    pictured = np.concatenate([np.full(len(p["position"]), p["image"] is not None) for p in parts])
    for p, w in banners:
        # each of the banner's vertices is a GLB decor vertex (same place), in its picture
        d = np.linalg.norm(verts[None, :, :] - w[:, None, :].astype(np.float32), axis=2)
        assert d.min(axis=1).max() < 1e-3, p["key"]
        hit = np.nonzero(d.min(axis=0) < 1e-3)[0]
        assert pictured[hit].any(), p["key"]
        assert np.isin(faces, hit).all(axis=1).any(), p["key"]


def _decor_parts(glb_path):
    """The parts of the GLB's ``decor`` mesh: each one's points, triangles, UVs, material and
    picture (its name), and the file's document."""
    from tests.test_glb_textures import accessor, read_glb

    doc, blob = read_glb(glb_path.read_bytes())
    node = next(n for n in doc["nodes"] if n.get("name") == "decor")
    parts = []
    for prim in doc["meshes"][node["mesh"]]["primitives"]:
        have = prim["attributes"]
        material = doc["materials"][prim["material"]] if "material" in prim else {}
        ref = material.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        parts.append({
            "position": accessor(doc, blob, have["POSITION"]),
            "uv": accessor(doc, blob, have["TEXCOORD_0"]) if "TEXCOORD_0" in have else None,
            "triangles": accessor(doc, blob, prim["indices"]).reshape(-1, 3).astype(np.int64),
            "material": material,
            "image": None if ref is None else doc["images"][
                doc["textures"][ref["index"]]["source"]]["name"]})
    return doc, parts


def _signatures(points, uv):
    """A row a triangle, whatever corner it starts at: its middle, its middle on the picture, and
    which of its places goes with which on the picture."""
    return np.concatenate([points.mean(1), uv.mean(1), (points * uv[..., :1]).mean(1),
                           (points * uv[..., 1:]).mean(1)], axis=1)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_decorations_wear_their_pictures_in_the_glb(decorated, label):
    """S-509-Req-1: every triangle of every placed Prop is in the GLB ``decor`` mesh with its own
    UVs, on a part whose picture is its material's, cut out where the picture is."""
    from scipy.spatial import cKDTree
    from exporters.gltf import preview
    from scene import CUTOUT, HIDDEN

    _spec_, result = decorated[label, "normal"]
    scene = result.scene
    models = {m.name: m for m in scene.models if m.kind == "prop"}
    want: dict = {}
    for inst in scene.instances:
        if inst.model not in models:
            continue
        mesh, materials = models[inst.model].mesh, models[inst.model].materials
        for k, material in enumerate(materials):
            faces = mesh.triangles[mesh.material == k]
            if not len(faces) or material.surface == HIDDEN:
                continue
            points = inst.scale * mesh.positions[faces] @ preview._turn(inst).T + inst.position
            key = (material.texture, material.surface == CUTOUT)
            want.setdefault(key, []).append((points, mesh.uv[faces]))
    _doc, parts = _decor_parts(result.glb_path)
    got = {}
    for part in parts:
        key = (part["image"], part["material"].get("alphaMode") == "MASK")
        got[key] = (part["position"][part["triangles"]].astype(np.float64),
                    part["uv"][part["triangles"]].astype(np.float64))
    assert set(got) == set(want)
    for key, mine in want.items():
        points, uv = (np.concatenate(x) for x in zip(*mine))
        mine, theirs = _signatures(points, uv), _signatures(*got[key])
        assert len(mine) == len(theirs), key
        assert cKDTree(theirs).query(mine)[0].max() < 0.02, key
        assert cKDTree(mine).query(theirs)[0].max() < 0.02, key


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_decorations_share_their_pictures_and_parts(decorated, label):
    """S-509-Req-1: a picture is in the GLB once, and the Props that wear it are one part: as
    many draw calls as there are pictures, however many Props."""
    _spec_, result = decorated[label, "normal"]
    doc, parts = _decor_parts(result.glb_path)
    scene = result.scene
    models = {m.name: m for m in scene.models if m.kind == "prop"}
    worn = {m.texture for model in models.values()
            for k, m in enumerate(model.materials) if (model.mesh.material == k).any()}
    placements = sum(i.model in models for i in scene.instances)
    names = [i.get("name") for i in doc["images"] if i.get("name") in worn]
    assert sorted(names) == sorted(worn)
    assert sorted(p["image"] for p in parts) == sorted(worn)
    assert len(parts) < placements


def test_a_wall_prop_is_set_on_the_wall_mesh_at_its_own_height():
    """Task 13 finding 2 on a rough wall (design Risks): placement hangs a wall Prop flush
    with the wall's foot line; the build moves it onto the wall mesh at the Prop's height
    (here leaning 0.6 u back), and drops it when the mesh is more than 1 u off (a corner or
    notch the model overhangs)."""
    from types import SimpleNamespace

    import numpy as np
    from generators.builder import WALL_MOVE, _on_wall
    from generators.decor.placement import WALL_FLUSH, Prop
    from generators.room_context import _Mesh

    def wall(x_at_top, foot=0.0):
        # a wall along y, room to +x, its foot at x = foot and its face at x_at_top 20 u up
        v = [(foot, -20.0, 0.0), (foot, 20.0, 0.0), (x_at_top, 20.0, 20.0), (x_at_top, -20.0, 20.0)]
        n = np.array([20.0, 0.0, foot - x_at_top]) / math.hypot(20.0, x_at_top - foot)
        verts = [SimpleNamespace(x=a, y=b, z=c, nx=n[0], ny=n[1], nz=n[2]) for a, b, c in v]
        polys = [SimpleNamespace(v1=0, v2=1, v3=2, material=0), SimpleNamespace(v1=0, v2=2, v3=3, material=0)]
        return _Mesh(SimpleNamespace(vertices=verts, polygons=polys, materials=[SimpleNamespace(name="wall")]))

    # a plate 0.2 u thick, its back (-X, the side to the wall) 0.5 u behind its origin
    model = SimpleNamespace(vertices=[SimpleNamespace(x=x, y=y, z=z) for x in (-0.5, -0.3)
                                      for y in (-1.0, 1.0) for z in (0.0, 2.0)])
    prop = Prop("PLATE", "torch", "light", "wall", "neutral", 0.5 + WALL_FLUSH, 0.0, 10.0, 0.0, 1.0,
                0.2, 2.0, 2.0, 0.0, False, "prop", "test", "on_wall")
    flat = _on_wall(prop, model, (-1.0, 0.0), wall(0.0))
    assert flat.x == pytest.approx(prop.x, abs=1e-6)            # flush already
    lean = _on_wall(prop, model, (-1.0, 0.0), wall(-1.2))        # 0.6 u back at z = 10 to 12
    assert lean.x - 0.5 == pytest.approx(-0.6 + WALL_FLUSH, abs=1e-6) and lean.y == prop.y
    assert WALL_MOVE < 3.0 and _on_wall(prop, model, (-1.0, 0.0), wall(-3.0, foot=-3.0)) is None


def test_a_wall_prop_above_a_leaning_walls_knee_stands_on_its_face():
    """S-488-Req-6: a torch above a knee 2 u in moves out to the leaning face, past
    ``WALL_MOVE``. One past the end of a short piece still drops, though the wall beyond it
    leans too."""
    from types import SimpleNamespace

    import numpy as np
    from generators.builder import WALL_MOVE, _on_wall
    from generators.decor.placement import WALL_FLUSH, Prop
    from generators.room_context import _Mesh

    def wall(pieces):
        # wall pieces along y facing +x: (y0, y1, the foot's x, how far the knee at z = 10 is in)
        verts, polys = [], []
        for y0, y1, foot, knee in pieces:
            for (z0, x0), (z1, x1) in (((0.0, foot), (10.0, foot + knee)), ((10.0, foot + knee), (20.0, foot))):
                n = np.array([z1 - z0, 0.0, x0 - x1]) / math.hypot(z1 - z0, x1 - x0)
                k = len(verts)
                verts += [SimpleNamespace(x=x, y=y, z=z, nx=n[0], ny=0.0, nz=n[2])
                          for x, y, z in ((x0, y0, z0), (x0, y1, z0), (x1, y1, z1), (x1, y0, z1))]
                polys += [SimpleNamespace(v1=k, v2=k + 1, v3=k + 2, material=0),
                          SimpleNamespace(v1=k, v2=k + 2, v3=k + 3, material=0)]
        return _Mesh(SimpleNamespace(vertices=verts, polygons=polys, materials=[SimpleNamespace(name="wall")]))

    model = SimpleNamespace(vertices=[SimpleNamespace(x=x, y=y, z=z) for x in (-0.5, -0.3)
                                      for y in (-1.0, 1.0) for z in (0.0, 2.0)])
    prop = Prop("PLATE", "torch", "light", "wall", "neutral", 0.5 + WALL_FLUSH, 0.0, 12.0, 0.0, 1.0,
                0.2, 2.0, 2.0, 0.0, False, "prop", "test", "on_wall")
    got = _on_wall(prop, model, (-1.0, 0.0), wall([(-10.0, 10.0, 0.0, 2.0)]))
    assert got is not None and got.x - prop.x > WALL_MOVE
    assert got.x - 0.5 == pytest.approx(1.6 + WALL_FLUSH, abs=1e-6) and got.y == prop.y     # the face at z = 12
    # Its own piece ends at y = 0.5; the next stands 3 u out into the room and leans too.
    short = wall([(-10.0, 0.5, 0.0, 2.0), (0.5, 10.0, 3.0, 0.5)])
    assert _on_wall(prop, model, (-1.0, 0.0), short) is None


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(DECORATED))
def test_a_built_rooms_lights_share_a_height_and_once_kinds_stand_once(decorated, label):
    """Task 22 on a built zone, as the ZON places them: a room's wall lights hang at one
    height (or a floor level apart, more than ``LIGHT_LEVEL``), and a kind the rules hold once
    stands at most once a room."""
    from generators.decor.placement import LIGHT_LEVEL
    from generators.decor.rules import load_decor
    once = load_decor().once
    _spec_, result = decorated[label, "normal"]
    _arc, zon, side = _loaded(result)
    objs = [o for o in zon.objects if o.name.startswith("decor_")]
    rows = [(r["id"], p) for r in side["rooms"] + side.get("corridors", []) for p in r.get("props", [])]
    lit = 0
    for room in {rid for rid, _p in rows}:
        mine = [(o, p) for o, (rid, p) in zip(objs, rows) if rid == room]
        zs = sorted({round(o.z, 3) for o, p in mine if p["mount"] == "wall" and p["category"] == "light"})
        lit += len(zs) > 0
        assert all(b - a > LIGHT_LEVEL for a, b in zip(zs, zs[1:])), (room, zs)
        kinds = [p["kind"] for _o, p in mine]
        assert all(kinds.count(k) <= 1 for k in once), (room, kinds)
    assert lit


@pytest.mark.slow
def test_corridors_are_lit_on_their_walls(decorated):
    """World-sockets task 14 (Req 8): each corridor but a stair or Bridge has a context, so
    decor lights it on its walls; the sidecar lists them after the rooms, and ``decor.rooms``
    still counts rooms. S-377: a dungeon's corridors also take its corridor recipe, so some
    hold Props that aren't lights; a corridor's lights still hang on its walls."""
    from generators.room_context import _corridor_left_out

    lit = other = 0
    for label in sorted(DECORATED):
        spec, result = decorated[label, "normal"]
        side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
        rows = side.get("corridors", [])
        want = [c.id for c in spec.corridors if not _corridor_left_out(c)]
        assert [r["id"] for r in rows] == want and side["decor"].get("corridors", 0) == len(want)
        assert side["decor"]["rooms"] == len(spec.rooms)
        for r in rows:
            assert all(p["mount"] == "wall" for p in r["props"] if p["category"] == "light"), r["id"]
            lit += any(p["category"] == "light" for p in r["props"])
            other += any(p["category"] != "light" for p in r["props"])
    assert lit and other


@pytest.mark.slow
def test_light_none_adds_no_lights(decorated):
    """With Decor ``none`` the ZON lights are the rooms' own."""
    spec, result = decorated["dungeon", "none"]
    _arc, zon, _side = _loaded(result)
    assert [l.name for l in scene_lamps(zon)] == _own_lights(spec)

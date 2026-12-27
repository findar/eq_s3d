"""Wilderness POIs task 7: Sites in builds (Req 4.4, 7, 8.2, 8.4, 9.2, 9.3).

Builds place Sites and pass the gate with them; Sites ``none`` is step 9's
bytes; the same inputs give the same ``.eqg``; outdoor dungeons keep step 5's
guarantees and their Apron, Tunnel, Mouth and the dungeon under the hill clear (P8)."""

import copy
import hashlib
import json
from dataclasses import replace
from functools import lru_cache

import pytest

from analyzer import bowl_gate
from core.pfs import PfsArchive
from core.zon import ZonFile
from exporters.eq.read import load_ter_from_eqg
from generators import outdoor_dungeon as od
from generators import stages
from generators.builder import ZoneBuilder
from generators.pipeline import judge_walk
from generators.sites.placement import gap
from generators.world import world_of
import generators.wilderness.build as wb

# .eqg[:-4] sha256 of master before task 7 (step 9), with the default trees.
# A Sites ``none`` build must still give exactly these (Req 4.4, 9.2). All three recaptured by
# step 35 task 2 (the lava patch is drawn only for a lava theme).
# Every .eqg golden below recaptured once, deliberately, on 2026-11-28: the .zon is
# written as version 1 (core/zon.py), which the RoF2 client needs to show objects.
# Every entry of STEP9 and STEP10 recaptured by S-219 task 1 (wilderness ground drawn from
# the texture library): the wild_*.dds entries alone; every other archive entry identical.
# The od entries of STEP9 and STEP10 recaptured by S-241 task 1 (the dungeon's room surfaces drawn
# from the library): the dungeon_*.dds entries alone; every other archive entry identical.
# Every entry of STEP9 and STEP10 recaptured by S-248 task 1 (ground lines jittered): the TER's
# polygon material ids alone; vertices, triangles, material table and every other entry identical.
# The wild entries of STEP9 and STEP10 recaptured by S-254 task 1 (region edges wander): the TER's
# heights near the cliff band (XY, triangles and material table identical), its ground ids (step
# 248's jitter is seeded from the heights) and the .zon's trees and Sites (re-drawn on the new ground).
# Every entry of STEP9 and STEP10 recaptured by S-257 task 1 (dry grass recoloured from the grass
# picture): wild_drygrass.dds alone; every other archive entry identical.
# Every entry of STEP9 and STEP10 recaptured by S-258 task 1 (ground and trees drawn by place): the
# TER's polygon material ids and, where trees moved, the .zon's trees alone (wild 1955208177 and
# od 3 with Sites none kept every tree); vertices, triangles, Sites and every other entry identical.
# Wild entries recaptured by S-268 task 1 (the ground blend): the TER alone (version 3, the
# blend materials and their corner copies), every other entry identical.
# Wild entries again by S-272 task 2 (a wall over 75 degrees cuts hard): the TER alone (fewer
# blend quads at a wall's foot), every other entry identical.
# Wild entries again by S-283 task 1 (no unused vertex: a grid vertex only fading quads touch
# becomes its first copy): the TER alone, every other entry identical.
# The od entry recaptured by S-292 task 1 (a built room's floor UVs laid from its wall corner): the
# TER's floor UVs alone; with geometry's _lay_floor_grid switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# Every entry recaptured by S-321 task 1 (dirt at a wall's foot; each wall triangle's texture
# laid in the plane it faces, on its own corner copies): the TER alone, every other entry
# identical; with wall_foot and wall_axes switched off, the old bytes.
# Every wild entry and od 3 recaptured by S-334 task 1 (the ground fades into a cliff's and the
# rim's rock under a wall, the rock's edge wandering): the TER alone; with rock_edge and
# ROCK_REGIONS switched off, the old bytes.
# Every wild entry and od 3 recaptured by S-345 task 1 (no lone square of ground: a vertex shows
# a soft layer two of its quads hold, a lone square loses a corner): the TER alone (no river,
# so no bank); every other archive entry identical.
# wild 31337 and od 3 recaptured by S-352 task 1 (a quad that gives way to the ground round it fades between the two layers its corners show, not plain): the TER alone; with the settle's fade off
# (GroundBlend.shown None), the old bytes.
# Every wild entry and od 3 recaptured by S-358 task 1 (a quad's corners never show three layers
# it can't fade between; the wall's dirt band wanders): the TER alone; every other entry identical.
# od-3 recaptured by S-494 task 2: its doors' sills are thresholds of the frames' stone, or gone.
# od-3, and STEP10's od 1001, recaptured by S-500 task 14 (the pack's laid stone
# softer): the build's picture entries alone; the old pack rebuilds the old bytes.
STEP9 = {
    ("wild", 1955208177): "62ac6fad8f44e09bbe6072c4c0278f3074764aff347c158897c6e5ff19964a34",
    ("wild", 31337): "69ae44ca98b350c4ff54cf868d120580273f419f902133ead700efb488e31d33",
# od-3, and STEP10's od 1001, recaptured by S-504 task 1: the .zon's lamps as the client reads them;
# with the old lamps the old pins are built.
# Every entry of STEP9 and STEP10 recaptured by S-281 task 1 (the rim draws the pack's rock,
# not masonry): wild_rim.dds alone; every other archive entry identical (the old picture
# rebuilds the old bytes).
    # Recaptured by world-sockets task 20 (the spec reads the placed hill's landscape),
    # and by random placement task 11 (room footprints in stock's proportions), and by step 35
    # task 5 (the wide, flaring Mouth), and by step 35 task 12 (seed 3's host draws a scarp: a
    # cliff opening), and by step 35 task 13 (the layout toward the approach, the shortest Tunnel),
    # and by step 42 task 2 (the zone grows to keep the entrance gap: the same dungeon, moved), and by
    # S-252 task 1: corridor end floors cut at the door's wall plane (2 u x width less per flush door).
    # Again by S-256 task 1: corridor walls and ceilings cut at the door's wall plane, rough walls square to it.
    # Again by S-262 task 1 (the scarp's back and ends wander; the dungeon 12.28 u lower under the
    # hill): the TER and the .zon alone, every other archive entry identical.
    # Again by S-266 task 1 (the scarp's back blends into the hill: the dungeon 22.49 u higher and
    # 32.5 u further into the hill, its cliff opening's mouth taller).
    # Again by S-269 task 1 (the scarp's end lanes join the scarp behind its face): the TER and the
    # .zon's trees alone.
    # Again by S-271 task 1 (the host's ground blend): the TER alone; with the blend off, the old bytes.
    # Again by S-275 task 1 (no unused vertex in the merged TER): the TER alone.
    # Again by S-374 task 1 (the natural Mouth): the TER alone; with outdoor_dungeon._rim
    # returning None, the old bytes.
    # Again by S-397 task 1 (each race's own room height: rooms lower, so their walls and ceilings,
    # the Levels' heights and the ramps and stairs between them move).
    # Again by S-397 task 1's fix (a move toward the flank tried lower for its Tunnel).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    # S-502 task 10: a rock passage's roof picture keeps its size.
    ("od", 3): "bd4991b9b94f05bd1d4a7190b245bd7622a713dbe267b1a69474b5e7309b7f58",
}


# .eqg[:-4] sha256 of Sites builds at step 10 (room-decor task 11): Decor ``none``
# (and Decor left unset, which the builder takes as none) must still give these, Site
# Props or not (room-decor Req 12.2, P11). Recaptured by site-sockets task 6 (Sites stand
# on the World's points) and task 16 (the kind first, then the point). All three recaptured by
# step 35 task 2 (the lava patch is drawn only for a lava theme). All three recaptured by S-53
# task 3 (a farmstead's biggest Structure first, a cluster's Structures nearest each other, the
# shrine's altar stone): the TER, vegetation models and dungeon unchanged, only Site objects and
# models and the trees off their ground moved. All three recaptured by S-60 tasks 1-2 (the kind
# first, then the Group; stock's weights; points offer each recipe's ground): the same, the
# .zon and site_ models alone (the trees re-drawn round the new Site ground; Sites none, STEP9,
# unchanged). The two wild entries recaptured by S-60's fix (a farmstead's three fences, not
# three or four): farmstead objects alone.
# Every entry of STEP10 recaptured by S-261 task 1 (a Site's way in and arrangement drawn from
# its point's own stream): the .zon's Site objects (and the trees round their ground) and the
# site_ models and textures alone; the TER and every other entry identical.
# Every entry of STEP10 recaptured by S-267 task 1 (the World's points drawn by place): the
# .zon and the site_ models alone, as S-261's.
# Wild entries recaptured by S-268 task 1 (the ground blend): the TER alone (version 3, the
# blend materials and their corner copies), every other entry identical.
# Wild entries again by S-272 task 2 (a wall over 75 degrees cuts hard): the TER alone (fewer
# blend quads at a wall's foot), every other entry identical.
# Wild entries again by S-283 task 1 (no unused vertex: a grid vertex only fading quads touch
# becomes its first copy): the TER alone, every other entry identical.
# The od entries recaptured by S-292 task 1 (a built room's floor UVs laid from its wall corner): the
# TER's floor UVs alone; with geometry's _lay_floor_grid switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# The od entries of STEP9 and STEP10 recaptured by S-317 task 1 (floor variety): the room floor's .dds alone; with library.varied_rgb
# drawing the plain tiled picture the build is the old hash.
# Every entry recaptured by S-321 task 1 (dirt at a wall's foot; each wall triangle's texture
# laid in the plane it faces, on its own corner copies): the TER alone, every other entry
# identical; with wall_foot and wall_axes switched off, the old bytes.
# The od entries recaptured at the merge of S-317 and S-321 (the floor .dds and the TER together).
# The wild entries recaptured by S-334 task 1, as STEP9's: the TER alone.
# Every entry recaptured by S-345 task 1, as STEP9's: the TER alone.
# wild 31337 dense and od 1001 dense recaptured by S-352 task 1, as STEP9's: the TER alone.
# Every entry recaptured by S-358 task 1, as STEP9's: the TER alone.
# Recaptured by S-337 task 1 (floor variety seeded by the picture; small dirt drifts, slight warmth, small
# stains): the floor .dds entries alone; with S-337's texture changes undone the build is the old hash.
# od 1001 dense recaptured by S-374 task 1 (the natural Mouth), as STEP9's od 3: the TER alone.
# Every entry of STEP9 and STEP10 recaptured for the EverQuest-style foliage (Dec 2026): the
# trees' bark and leaf .dds alone (painted by generators/textures/painters/foliage.py).
# Again when the leaf cards' clear pixels took the nearest leaf's colour, not a dark fill: the
# leaf .dds alone.
# The outdoor dungeons' entries (here and STEP9's od 3) recaptured by S-501 task 1:
# a dungeon draws the painted pictures with no setting, and its carved bands and panels lie on
# their courses.
STEP10 = {
    ("wild", 1955208177, "normal"): "4079fc66549f6085b89e3a0fb5dfc7966d191589357e589ade0c0afa4cbd3b47",
    ("wild", 31337, "dense"): "b8d09c640346f203380ec263539e64db554f8fbed186065b9747ecc323b8b1c0",
    # Recaptured by world-sockets task 20 (the spec reads the placed hill's landscape), and by
    # site-sockets task 7 (Sites keep off the dungeon's rooms, not the hill), and by
    # random placement task 11 (room footprints in stock's proportions), and by step 35 task 5
    # (the wide, flaring Mouth), and by step 35 task 11 (Group starts, lean-to plank posts, the Group order uniform, whole Groups), and by step 35 task 13
    # (the layout toward the approach, the shortest Tunnel), and by step 36 task 4 (the ruin
    # wall's fallen block against its low end), and by step 42 task 2 (the zone grows to keep
    # the entrance gap: the same dungeon, moved), and by step 94 task 2 (the approach band is
    # every Apron the planner can make: its points move; with step 86's band it builds the old
    # bytes, and the same camp on site0 and hut on site1 stand), and by step 118 (the layout
    # moved toward the approach aligns a step back there, in one layout, not four), and by
    # S-252 task 1: corridor end floors cut at the door's wall plane (2 u x width less per flush door).
    # Again by S-256 task 1: corridor walls and ceilings cut at the door's wall plane, rough walls square to it.
    # Again by S-271 task 1 (the host's ground blend): the TER alone; with the blend off, the old bytes.
    # Again by S-275 task 1 (no unused vertex in the merged TER): the TER alone.
    # Again by S-397 task 1 (each race's own room height: rooms lower, so their walls and ceilings,
    # the Levels' heights and the ramps and stairs between them move).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    ("od", 1001, "dense"): "5a8f5630d17345088b2991c4db9511c7d2a5b8290f0930ce6a1462912f898575",
}


def _spec(kind, seed, sites="normal"):
    spec = (wb.wilderness_spec(f"b{seed}", seed) if kind == "wild"
            else od.outdoor_dungeon_spec(f"b{seed}", seed))
    spec.sites = sites
    return spec


def _build(tmp_path, spec, sub):
    return ZoneBuilder(spec).build(output_dir=tmp_path / sub, write_glb=False)


def _archive(result):
    arc = PfsArchive.from_file(result.eqg_path)
    return arc, ZonFile.from_bytes(arc.get(f"{result.spec.name}.zon"))


@pytest.mark.parametrize("kind, seed", sorted(STEP9))
def test_sites_none_is_step9_bytes(tmp_path, kind, seed):
    r = _build(tmp_path, _spec(kind, seed, "none"), "n")
    assert hashlib.sha256(r.eqg_path.read_bytes()[:-4]).hexdigest() == STEP9[(kind, seed)]
    side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))["sites"]
    assert side["control"] == "none" and side["sites"] == [] and side["models"] == []


@pytest.mark.parametrize("kind, seed, sites", sorted(STEP10))
@pytest.mark.parametrize("decor", [None, "none"])
def test_sites_with_decor_none_are_step10_bytes(tmp_path, kind, seed, sites, decor):
    spec = _spec(kind, seed, sites)
    spec.decor = decor
    r = _build(tmp_path, spec, "dn")
    assert hashlib.sha256(r.eqg_path.read_bytes()[:-4]).hexdigest() == STEP10[(kind, seed, sites)]
    side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))
    assert side["sites"]["sites"] and "decor" not in side


@pytest.mark.parametrize("seed, sites", [(1955208177, "normal"), (31337, "dense"), (4, "normal")])
def test_builds_pass_the_gate_with_sites(tmp_path, seed, sites):
    spec = _spec("wild", seed, sites)
    r = _build(tmp_path, spec, "b")
    report = judge_walk(r, spec)            # what the pipeline runs, on the scene that ships
    assert report.passed, report.rooms[0].reason

    ter, _ = load_ter_from_eqg(r.eqg_path)
    placed = wb.sites_for(spec, ter)
    assert placed.placement.sites and placed.pois()
    arc, zon = _archive(r)
    files = {f.lower() for f in arc.list_files()}
    objs = [o for o in zon.objects if o.name.startswith("site_")]
    assert len(objs) == sum(len(s.structures) for s in placed.placement.sites)
    for o in objs:
        fname = zon.models[o.model_id]
        assert fname.startswith("site_") and fname in files
    site_models = {m for m in zon.models if m.startswith("site_")}
    assert {f for f in files if f.startswith("site_") and f.endswith(".mod")} == site_models
    assert {f for f in files if f.startswith("site_") and f.endswith(".dds")}

    side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))["sites"]
    assert side["control"] == sites and sorted(side["models"]) == sorted(site_models)
    for s in side["sites"]:
        assert s["kind"] and s["inhabitant"] and s["structures"] and s["pois"]
    assert "drops" in side


def _with_scene(result, **changes):
    out = copy.copy(result)
    out.scene = replace(result.scene, **changes)
    return out


def test_the_gate_reads_the_sites_that_ship(tmp_path):
    """Faults in the scene alone, the plan untouched: a Site's points lost on the way, and its
    barn moved onto the hut's doorway."""
    spec = _spec("wild", 1955208177)
    r = _build(tmp_path, spec, "f")
    assert judge_walk(r, spec).passed
    points = [m for m in r.scene.markers if m.kind == "poi" and "site" in m.data]
    assert points

    kept = [m for m in r.scene.markers if m not in points]
    report = judge_walk(_with_scene(r, markers=kept), spec)
    assert not report.passed and "Site point(s)" in report.rooms[0].reason

    k = next(i for i, o in enumerate(r.scene.instances) if o.model.startswith("site_barn_"))
    moved = list(r.scene.instances)
    moved[k] = replace(moved[k], position=points[0].position)
    report = judge_walk(_with_scene(r, instances=moved), spec)
    assert not report.passed and moved[k].name in report.rooms[0].reason, report.rooms[0].reason


def test_same_inputs_same_eqg(tmp_path):
    a = _build(tmp_path, _spec("wild", 2024, "dense"), "a")
    for f in (wb._landscape, wb._sites, wb._vegetation):
        f.cache_clear()
    b = _build(tmp_path, _spec("wild", 2024, "dense"), "b")
    assert a.eqg_path.read_bytes()[:-4] == b.eqg_path.read_bytes()[:-4]


#: Outdoor-dungeon seeds of the gate sweep (site-sockets Req 5.3, 8.1). Seed 8 doesn't plan.
OD_SWEEP = range(40)


def _od_zone(key: tuple) -> dict:
    """Plan, build and gate one outdoor dungeon as the pipeline does (first try only); its
    Sites from the sidecar. ``plan`` False when the seed doesn't plan."""
    import tempfile
    from pathlib import Path

    _tag, seed, sites = key
    try:
        spec = _spec("od", seed, sites)
    except od.PLAN_ERRORS:
        return {"plan": False}
    with tempfile.TemporaryDirectory() as tmp:
        r = ZoneBuilder(spec).build(output_dir=Path(tmp), write_glb=False)
        gate = bowl_gate.outdoor_dungeon_report(r.eqg_path, spec).passed
        side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))["sites"]["sites"]
    return {"plan": True, "gate": bool(gate), "kinds": [s["kind"] for s in side]}


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("seed", OD_SWEEP)
def test_an_outdoor_dungeon_that_plans_gates_first_try(shared_results, seed):
    """One seed of the sweep below (a test each, so its builds spread over the workers): at
    Normal and Dense, when it plans, it passes the gate first try."""
    for c in ("normal", "dense"):
        z = shared_results.get(("od_sweep", seed, c), _od_zone)
        assert not z["plan"] or z["gate"], (c, seed)


@pytest.mark.gate
@pytest.mark.slow
def test_outdoor_dungeons_gate_first_try_with_a_site(shared_results):
    """Site-sockets Req 5.3, 8.1: outdoor dungeons at seeds 0-39, built, at Normal and Dense
    pass the gate first try on every seed that plans (step 12: 40 of 40), and at Normal get a
    Site on at least 35 of them (step 10: 8 of 39)."""
    keys = [("od_sweep", s, c) for c in ("normal", "dense") for s in OD_SWEEP][::-1]
    got = dict(zip(keys, shared_results.get_many(keys, _od_zone)))
    out = {}
    for c in ("normal", "dense"):
        zs = [got[("od_sweep", s, c)] for s in OD_SWEEP]
        planned = [z for z in zs if z["plan"]]
        out[c] = (len(planned), sum(z["gate"] for z in planned), sum(bool(z["kinds"]) for z in planned),
                  [s for s, z in zip(OD_SWEEP, zs) if z["plan"] and not z["gate"]])
    print("\noutdoor dungeons, seeds 0-39: " + "; ".join(
        f"{c} {g}/{p} first try, a Site on {k}, failed {f}" for c, (p, g, k, f) in out.items()))
    for c, (planned, passed, with_site, failed) in out.items():
        assert planned >= 38 and passed == planned, (c, failed)
    assert out["normal"][2] >= 35, out["normal"]


OD_SEEDS = range(1000, 1012)


@lru_cache(maxsize=1)
def _od_seeds_with_sites():
    """The seeds in OD_SEEDS whose outdoor dungeon gets a Site at dense (placement only, no
    build). Its open ground is small (~0.82e6 u^2), so not every seed draws one."""
    hits = []
    for seed in OD_SEEDS:
        spec = _spec("od", seed, "dense")
        ter = od.build_outdoor_dungeon_ter(spec, "ter_t.ter", 2)
        if wb.sites_for(spec, ter).placement.sites:
            hits.append(seed)
    return tuple(hits)


@pytest.mark.slow
def test_some_outdoor_dungeons_get_sites():
    """Req 7.1: outdoor dungeons get Sites on their landscape, on some seeds at least."""
    assert len(_od_seeds_with_sites()) >= 2, _od_seeds_with_sites()


@pytest.mark.parametrize("pick", [0, 1])
def test_outdoor_dungeons_keep_step5_with_sites(tmp_path, pick):
    """P8: an outdoor dungeon with Sites (dense: its open ground is small)
    keeps every Site off the Apron, Tunnel, Mouth and the dungeon under the hill (its rooms
    and corridors; site-sockets decision 3), its terrain
    is the Sites-none terrain, and step 5's gate holds: the bowl passes, every
    room is reached from the outdoor Spawn and every corridor is continuous.
    The seeds are the first two in OD_SEEDS that get a Site."""
    seeds = _od_seeds_with_sites()
    if len(seeds) <= pick:
        pytest.fail(f"fewer than {pick + 1} seeds in {OD_SEEDS} get a Site: {seeds}")
    seed = seeds[pick]
    spec = _spec("od", seed, "dense")
    r = _build(tmp_path, spec, "d")
    ter, _ = load_ter_from_eqg(r.eqg_path)
    placed = wb.sites_for(spec, ter).placement
    assert placed.sites, "no Site on this seed: pick another"
    world = world_of(spec)
    entrance = od.Entrance.from_dict(spec.wilderness[od.DUNGEON_KEY]["entrance"])
    for keep in stages.entrance_keep_clear(world, world.socket("hill0"), entrance, spec):
        for s in placed.sites:
            for c in s.clear:
                assert gap(c.shape, keep) >= 0.0, (s.kind, c.what, keep)

    report = bowl_gate.outdoor_dungeon_report(r.eqg_path, spec)
    assert report.rooms[0].room_id == "bowl"
    assert report.passed, report.summary()
    assert report.checked_corridors and report.corridors_passed

    bare = _build(tmp_path, _spec("od", seed, "none"), "n")
    arc, bare_arc = _archive(r)[0], _archive(bare)[0]
    assert arc.get(f"ter_b{seed}.ter") == bare_arc.get(f"ter_b{seed}.ter")

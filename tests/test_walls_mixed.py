"""Room layouts task 16 (Requirement 12; design F13): a room's finish is its wall style."""

import hashlib
from collections import Counter

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder
from generators.topology.ruleset import RuleSetError, load_theme_map
from generators.wall_styles import WALLS_DIR, load_style, load_styles, style_for_finish
from tests.conftest import gated_attempts, gated_key
from generators.layout import room_links

#: A plan naming a style, in master's bytes before finish chose a room's style, footer aside.
# Recaptured once, deliberately, on 2026-11-28: the .zon is written as version 1
# (core/zon.py), which the RoF2 client needs to show objects.
# Recaptured by step 39 task 1 (rough, built): an outline fills a wall slit, a
# Cell left out between floors that no body fits in. Step 39 task 2 (rough): no
# dead-end finger or sharp corner of floor no body fits in. Task 3 (rough): the wall
# wander's draws follow the wall before those passes. Step 120 task 1 (rough): a rough
# corridor's walls come in no further than a frame's or breach's jambs across it.
# All three recaptured by S-241 task 1 (room surfaces drawn from the texture library): the room
# .dds entries alone; the TER, ZON and models identical. All three recaptured by
# S-252 task 1: corridor end floors cut at the door's wall plane (2 u x width less per flush door).
# Again by S-256 task 1: corridor walls and ceilings cut at the door's wall plane, rough walls square to it.
# All three again by S-256 task 2: a rough corridor's slope starts at the wall plane.
# Rough again by S-265 task 1: a line's rise spread by span (corr_10's 0.00002 u, its TER floats).
# All three again by S-270 task 1: the relax's residual settled exactly (room_10 and room_14 0.00002 u lower, their TER floats).
# Built and hewn recaptured by S-292 task 1 (a built room's floor UVs laid from its wall corner): the
# TER's floor UVs alone; with geometry's _lay_floor_grid switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# Recaptured by S-337 task 1 (floor variety seeded by the picture; small dirt drifts, slight warmth, small
# stains): the floor .dds entries alone; with S-337's texture changes undone the build is the old hash.
# Recaptured by S-363 task 1: the ZON gains the entryway's light (`entry_light`) and, in a decorated build,
# a fill light where no light reaches a room's Props; with those switched off the build is the old hash.
# All three recaptured by S-369 task 1: the entryway's new shape and bends.
# All three recaptured by S-355 task 1 (every door meets its room's wall: its Cells floor whole, a
# collar each, no sliver by the Box's side): the rooms' Outlines; with outline.py and wall_styles.py
# as on master the build is the old hash. Again at its merge over S-363, with S-355's per-line
# chance streams (each decor line rolls on a stream of its own), so the Props move too. Again at its
# merge over S-369 and S-377 (outlines as above; S-377's decor with the per-line streams and
# S-355's dungeon kind weights, decision 7).
# All three recaptured by S-355's fix-forward: a collar cuts no Cells, and a facet room's corner
# cuts stop short of its doors' floor (the Outlines, and the decor on them).
# Built recaptured by S-383 task 1: a grid room's corner notch a door's floor reaches stops short
# of it rather than filling (room_3, room_4, room_10 and room_13's Outlines, and what sits on them);
# corridors unchanged. Rough and hewn don't move.
# Rough recaptured by S-385 task 1: a voronoi room's corner Cell a door's floor reaches keeps its
# corner cut, stopped short of that floor (room_0, 1, 3, 4, 6, 9, 10, 12, 13, 14 and 15's Outlines,
# and what sits on them); corridors unchanged. Built and hewn don't move.
# Rough again by S-386 task 1: a wandering wall holds still along a door's plane DOOR_RUN past the
# door (room_1, 2, 5, 7, 8, 11 and 15's Outlines, and what sits on them); corridors unchanged.
# Hewn recaptured by S-387 task 1: a hewn room's corner cut that reaches a door's run turns off the
# door's wall at 45 degrees (room_0, 1, 3, 5, 6, 7, 10, 12, 13 and 14's Outlines, and what sits on
# them); corridors unchanged. Rough and built don't move.
# Rough again by S-388 task 1: the wall holds still only to the door's collar and turns in at a
# step a few units on (every room's Outline, and what sits on them); corridors unchanged. Built
# and hewn don't move. At the merge of S-387 and S-388, rough is S-388's and hewn S-387's.
# Rough and hewn recaptured by S-392 task 1: each rough passage's mouth splays out of its room's
# wall (corr_0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 14 and 15, and the walls of the rooms they
# open from: room_0, 1, 2, 4, 6, 7, 8 or 13, 9, 10, 11, 12, 14 and 15). Built doesn't move.
# All three recaptured by S-397 task 1 at the merge with S-399 (its 45-degree door cuts and fill floor too) (each race's own room height: rooms lower, so their walls and
# ceilings, the Levels' heights and the ramps and stairs between them move).
# Hewn recaptured by S-402 task 2: the wall styles weigh step 402's shapes, so room_14 (a lair,
# blob) draws a clover; rough and built don't move.
# All three recaptured by S-403 task 1: an Outline's vertex on its Box side is the side to the bit,
# not its rounding to PLACES (each under half a thousandth): built rooms 1, 3, 4, 5, 7, 10, 11, 13,
# every hewn and rough room, and a few relief values by a thousandth. Corridors unchanged.
# Hewn recaptured by S-404 task 1: a hewn floor rises up to 0.8 H, not 0.5 (every room's lift
# 1.6 times as high, and the drop of room_6, 8, 11 and 13 where headroom holds it). Rough and
# built don't move; corridors unchanged.
# All three recaptured by S-411 task 1: a weld cluster within 0.01 u of a Core's or Throat's
# corner takes the corner (``outline._weld``'s keep), so those floor and wall vertices move by
# under a hundredth; the rooms' Cells and corridors are otherwise unchanged.
# All three recaptured by S-412 task 1: built rooms round toward their size class's band, not to
# the nearest whole tile, and a lizardman temple may end on a half tile: room_0 and room_12
# 56.2 -> 84.3 u square, room_7 112.4 -> 98.35 u wide, room_10 84.3 x 56.2 -> 98.35 x 84.3,
# room_15 84.3 -> 112.4 u wide. Centres and the graph unchanged.
# All three recaptured by S-428 task 1: a frame stands only where a door is meant, so corr_5,
# corr_11 and corr_13's frames (in the temple's wall) are plain openings. Rooms unchanged.
# All three recaptured by S-435 task 1: a wall's texture runs on along its rough and winding legs
# and round its rooms from the sharpest corner (wall UVs only; geometry unchanged).
# All three recaptured at the S-433 merge: rooms of a shape keep its proportions (S-433 task 1).
# All three recaptured by S-439 task 1: the crypt wing claims a branch the rules grew (room_5,
# room_6, room_8) instead of laying out four rooms of its own, so the temple's graph and every
# room move.
# Built recaptured by S-453 (2026-12-17): a finished wall frames each doorway in a dressed
# stone surround painted on the room's own wall (its faces split round the doorways, a new
# material); nothing moves. Rough and hewn walls keep their doorways plain. Later that day the
# frame followed the wall (a fortress's rusticated blocks, turned on the jambs).
# Then its head became a lintel resting on the jambs, deeper and bearing past them.
# All three recaptured on master after those commits (4a8e2e29, 2e052e2c, d2400c7d, f2df3317): every
# room of all three, temple_rock_wall's rough and hewn rooms too, carries door_surround
# craft_door_architrave_wall, so rough and hewn move as well; and the built pin above did not
# reproduce here at 4a8e2e29 either. With 4a8e2e29^ (3e75e3f2) all three are the old hashes.
# 2026-12-17 (the user: the frames' blocks and detail didn't match their walls): a laid
# wall's doorways are framed in its own stone at its own texel density, and a room whose wall
# became rough rock (rough, hewn) no longer keeps the frame it had been given.
# Recaptured for that commit (6446e2dd): its own pins never matched its tree. With 6446e2dd^
# (d167552e) the hashes are fa507244 (rough), a77530e7 (hewn) and cc060a64 (built) again.
# Recaptured 2026-12-21. Checked commit by commit since the last capture; what moved them, each on
# purpose: c7c8a063 (all; passages take their room's ceiling), d41ac698 (built; larger frame stones),
# S-459's halls by theme, adjoining rooms and kept links (all; the layout), 9f134590 (built; walls in
# matched tiles), S-459's seam cut and 42e2e1ab (built; the frames), 5a33a152 (all; the sacred wing).
# Recaptured 2026-12-23 (built only; a carved panel's sides break the joints over and under it, so the
# temple's panel wall picture and its UVs move). rough and hewn keep their hashes.
# Built recaptured by S-483 task 11 (a doorway frame's two sides step alike): with the old
# `_surround_doors` it is 5e9f9b45 again.
# Rough and hewn recaptured by S-488 task 4 (a rough corridor's walls in 8 u pieces, not 16): 9 of their
# 17 corridors each, all rough, and no room. Built keeps its hash.
# Rough again by the same task (a bend's outer corner cut): the walls of corr_4, corr_10 and the entry.
# Hewn and built keep theirs.
# Rough and hewn recaptured by S-489 task 2 (a y-running passage's roof meets its mouth): roof faces
# at the mouths alone. Built keeps its hash. Hewn again by the same task (the wall over a door where
# the roof comes down to it): 8 more wall faces, and nothing else.
# Rough and hewn recaptured by S-493 tasks 1 and 5: a rock wall's roof is its own rock, and a laid
# floor under a hewn room's lies flat. Built keeps its hash.
# Built recaptured by S-489 task 3 (a door's cut never folds a wall's sloping foot), rough by the same
# task (a winding passage's wall top meets its roof's crease in a bend). Hewn keeps its hash.
# All three recaptured by S-501 task 1:
# a dungeon draws the painted pictures with no setting, and its carved bands and panels lie on
# their courses.
# Built and hewn recaptured by S-494 task 2 (a threshold of the frame's stone, not a strip of
# wall), and built again by S-493 task 6 (a laid roof is set out from its walls: roof UVs).
# Rough and hewn recaptured by S-500 task 3 (no lone peak in a rock floor or roof). Built keeps
# its hash.
# Built and hewn recaptured by S-500 task 14 (the pack's laid stone softer): the
# build's picture entries alone; the old pack rebuilds the old bytes.
# Built recaptured by S-494 tasks 4 and 8 (a panel sits in its wall's bond, and panels and friezes
# show their whole carving): the terrain alone.
# Hewn and built recaptured by S-500 task 6 (the temple's floor is the picked ochre sandstone): the
# floor's picture alone. Rough keeps its hash.
# Recaptured by S-504 task 1: the .zon's lamps as the client reads them, and a dungeon's stored
# light (.lit); with both turned off the old pin is built.
# Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
# Recorded with step 497 task 20: frames along the long passages (terrain, light and materials).
# All three recaptured by S-500/17: the temple's painted floor and mended rock (.dds entries alone).
# S-502 tasks 4 and 5: the passages' dark rock and their cut corners (rough and hewn).
# "built" again by S-494 task 13: two doorways side by side share one head.
# S-502 task 10: the passages' relaxed roofs (both), and a corner left square under a low roof (hewn).
# Rough and hewn recaptured by S-505 task 4 (a bare rock mouth is the cave going on): the terrain
# and its light alone. Built has no bare rock mouth and keeps its hash.
# Rough and hewn recaptured by S-505 task 9 (the pictures round a mouth meet the walls beside it):
# the terrain's UVs, the wall cut where its pieces join, and the light on those new corners.
# Hewn recaptured by S-505 task 10: its rooms' roofs come down (the Outlines' drops). Rough and built keep theirs.
# Rough and hewn recaptured by S-506 task 2 (a mouth's level head and whole jambs): the mouths, and
# the floor and roof of the rooms where the turned-in jamb had a corner. Built keeps its hash.
# Built recaptured by S-506 task 3 (one passage 8 u long: its two linings meet, no strip of wall): terrain and light.
# Rough and hewn recaptured by S-507 task 2 (no mouth over 8 u above its passage): walls and roof at the mouths.
# Rough and hewn recaptured by S-508 task 5 (both roof corners cut along every passage in raw rock):
# those cuts, in place of the old ones behind the doorways. Built keeps its hash.
# Rough and hewn recaptured again by S-508 task 5: a short steep fold of a roof edge stays square,
# and two flat pieces of a cut share one picture on their side. Built keeps its hash.
# Rough and hewn recaptured again by S-508 task 5: where a mitre reaches past its piece the cut
# has no extra station and lays both sides. Built keeps its hash.
# Built recaptured on 2026-12-31: the temple's carved panel is the one accepted anew (its .dds alone).
# Recaptured by S-494 task 14 (no strip of another stone across a doorway): built, its sills gone
# (TER and light). Rough and hewn had none and keep theirs.
NAMED = {"rough": "a7f156be86c1facec81e508cf972f0557775cc853a8a0eb6be45bba9d701bc7b", "hewn": "d69254f5c3acbdeca8bb2bfe1acceecd20ce22bc62f7bcd1ceb9d7219542177c", "built": "024858ff347d43c3a88b2bcf476b1223ebced756e752c65f9a58f0b2725f373b"}


def _plan(**fields):
    fields = {"room_count": 16, "verticality": "flat", **fields}
    return ZonePlan(name="wm", zone_type=fields.pop("zone_type", "dungeon"), layout="graph", **fields).validate()


def _styles(spec):
    return Counter(spec.layout["rooms"][r.id]["style"] for r in spec.rooms)


@pytest.mark.parametrize("style", sorted(NAMED))
def test_a_named_style_keeps_its_bytes(tmp_path, style):
    """F13: naming a style still gives every room that style, as before."""
    spec = plan_to_spec(_plan(walls=style, dungeon_theme="temple", features="none"), seed=5)
    assert set(_styles(spec)) == {style}
    eqg = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False).eqg_path.read_bytes()
    assert hashlib.sha256(eqg[:-4]).hexdigest() == NAMED[style]


def test_finish_chooses_the_style_across_0_to_10():
    styles = load_styles()
    names = [style_for_finish(v, styles).name for v in range(11)]
    assert names == ["rough"] * 4 + ["hewn"] * 3 + ["built"] * 4


def test_a_styles_middle_is_as_written_and_its_ends_move():
    rough = load_styles()["rough"]
    assert rough.at_finish(0).wobble_h > rough.wobble_h > rough.at_finish(3).wobble_h
    mid = load_styles()["hewn"].at_finish(5)
    assert mid.ceiling_spread == load_styles()["hewn"].ceiling_spread
    assert mid.corridor_break == pytest.approx(load_styles()["hewn"].corridor_break)


def test_styles_must_cover_0_to_10_once(tmp_path):
    for p in WALLS_DIR.glob("*.toml"):
        (tmp_path / p.name).write_bytes(p.read_bytes().replace(b"finish = [4, 6]", b"finish = [4, 5]"))
    from generators.wall_styles import load_styles as load
    with pytest.raises(RuleSetError):
        load(tmp_path)


def test_a_style_must_name_its_band_and_a_good_tune(tmp_path):
    src = (WALLS_DIR / "rough.toml").read_text(encoding="utf-8")
    p = tmp_path / "rough.toml"
    p.write_text(src.replace("wobble_h = [1.25, 0.75]", "wobble_h = [5, 0.75]"), encoding="utf-8")
    with pytest.raises(RuleSetError) as exc:
        load_style(p)
    assert any(e.where == "tune" and e.field == "wobble_h" for e in exc.value.errors)


def test_themes_name_no_style(tmp_path):
    """One source of a room's finish."""
    p = tmp_path / "themes.toml"
    p.write_text('default = { base = "classic_eq", walls = "built" }\n', encoding="utf-8")
    with pytest.raises(RuleSetError):
        load_theme_map(p)


def test_a_zone_mixes_styles_and_a_corridor_without_a_seam_is_the_rougher_rooms():
    # Seed 5 since S-432 (the climax at the deep end, the way down on the main path): seed 4's
    # 24 rooms are all rough now, the one seed of 0-19 that mixes no styles; 5 is the next.
    spec = plan_to_spec(_plan(rule_set="classic_eq", room_count=24), seed=5)
    assert len(_styles(spec)) >= 2
    assert spec.layout["walls"] == "rules"
    styles = load_styles()
    records = spec.layout["rooms"]
    for cor in room_links(spec):
        if cor.steps or cor.bridge:
            assert cor.rough == 0
            continue
        if cor.transition is not None and cor.transition.floor_material:
            continue                # its from_room's up to the line (test_transition_rules)
        ends = sorted(records[r]["style"] for r in (cor.from_room, cor.to_room))
        if ends[0] != ends[1] and "rough" in ends:
            assert cor.rough >= styles["rough"].corridor_break * 0.75


@pytest.mark.slow
def test_a_warren_is_mostly_rough_and_a_fortress_mostly_built():
    warren, fort = Counter(), Counter()
    for seed in range(6):
        warren += _styles(plan_to_spec(_plan(dungeon_theme="warren"), seed=seed))
        fort += _styles(plan_to_spec(_plan(dungeon_theme="fortress"), seed=seed))
    assert warren.most_common(1)[0][0] == "rough"
    assert fort.most_common(1)[0][0] == "built"


def test_an_outdoor_dungeon_with_no_theme_is_mostly_cave():
    rooms = Counter()
    for seed in range(4):
        rooms += _styles(plan_to_spec(_plan(zone_type="outdoor_dungeon", room_count=8), seed=seed))
    assert rooms.most_common(1)[0][0] == "rough"


CASES = [dict(rule_set="classic_eq", verticality="moderate"), dict(rule_set="classic_eq", verticality="dramatic"),
         dict(dungeon_theme="temple", verticality="moderate"), dict(dungeon_theme="mine_delve", verticality="moderate"),
         dict(dungeon_theme="fortress", dungeon_race="ogre", verticality="moderate"),
         dict(rule_set="warren", verticality="dramatic"), dict(dungeon_race="giant", room_count=8),
         dict(zone_type="outdoor_dungeon", room_count=8, verticality="dramatic")]


MIXED_SEEDS = range(4)
_CASE_ID = {i: "-".join(str(v) for v in f.values()) for i, f in enumerate(CASES)}


def _mixed_key(fields: dict, seed: int) -> tuple:
    """``conftest.gated_attempts``'s key for a case on sweep seed ``seed``: ``_plan``'s
    fields, four attempts, 300 s."""
    plan = {"room_count": 16, "verticality": "flat", "zone_type": "dungeon", "layout": "graph",
            **fields}
    return gated_key(plan, seed, 4, 300.0)


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("case, seed", [(i, s) for i in range(len(CASES)) for s in MIXED_SEEDS],
                         ids=[f"{_CASE_ID[i]}-{s}" for i in range(len(CASES)) for s in MIXED_SEEDS])
def test_mixed_zone_passes_within_the_retries(shared_results, case, seed):
    """One seed of a case (a test each, so the sweep spreads over the workers): it passes
    every step 8 check within four attempts. The first-try count below reads these."""
    tries = shared_results.get(_mixed_key(CASES[case], seed), gated_attempts)
    assert tries is not None, "out of retries"


@pytest.mark.gate
@pytest.mark.slow
@pytest.mark.parametrize("fields", CASES, ids=lambda f: "-".join(str(v) for v in f.values()))
def test_mixed_zones_pass_the_gate(shared_results, fields):
    """Every step 8 check, on zones of more than one style, first try 3 times in 4."""
    keys = [_mixed_key(fields, s) for s in MIXED_SEEDS]
    tries = shared_results.get_many(keys[::-1], gated_attempts)[::-1]
    assert None not in tries, tries
    assert sum(t == 1 for t in tries) >= 3, tries

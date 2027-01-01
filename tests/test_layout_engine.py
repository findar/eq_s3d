"""
tests/test_layout_engine.py
---------------------------
Graph-layout task 2 (Req 2.2): the LayoutEngine seam changes nothing.

sha256 goldens of the Zone_Spec JSON and the ``.eqg`` contents for pinned
builds of every zone type, captured on the code BEFORE the room-and-graph step
moved behind ``generators/layout_engine.py``. The Zone_Spec golden catches a
change in rng order (the moved code must draw from the generator's rng exactly
as before); the ``.eqg`` golden catches the rest.

The ``.eqg`` is hashed without its last 4 bytes: the PFS footer holds the
write time (docs/LESSONS.md "Two `.eqg` writes are never byte-identical").

A mismatch is a regression in the seam, never a reason to recapture. (As in
``tests/test_hygiene.py``, a numpy/scipy bump can move float output on its
own; rule that out before suspecting the code.)
"""

import hashlib
import json

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.builder import ZoneBuilder
from generators.layout import LayoutGenerator


def _spec_hash(spec) -> str:
    return hashlib.sha256(
        json.dumps(spec.to_dict(), sort_keys=True).encode()).hexdigest()


# S-502 task 10 recaptured three .eqg pins: a rock passage's roof picture relaxed (dungeon,
# outdoor_dungeon), a framed doorway's stone lining across a sloping roof piece (temple_locks).
# label -> (ZonePlan fields, seed, Zone_Spec sha256, .eqg[:-4] sha256).
# Recaptured by S-494 task 14 (no strip of another stone across a doorway): temple_locks .eqg
# alone, its sill gone (TER, light and picture set); the Zone_Spec is unchanged.
# The Zone_Spec is hashed as the layout leaves it: the build adds to it.
# The room-graph cases name ``layout="classic"`` since task 21 made graph the
# default: these goldens pin the classic engine. Every room-graph golden
# (not wilderness) was recaptured once, deliberately, by verticality step 7
# task 17: rooms and corridors moved to stock scale for their race.
# Every .eqg golden below recaptured once, deliberately, on 2026-11-28: the .zon is
# written as version 1 (core/zon.py), which the RoF2 client needs to show objects.
# The dungeon, temple_locks and city Zone_Specs recaptured by step 99 task 1: each room's
# graph_depth is its corridors' as built (dungeon 2 rooms, city 1, temple_locks 5, and its
# second lock on corr_6 where the true depths put it); every .eqg unchanged.
# Every room-graph .eqg (and outdoor_dungeon, here and in WITH_INSTALL) recaptured by S-241 task 1
# (room surfaces drawn from the texture library by default): the room .dds entries alone; every
# TER, ZON and model identical, the Zone_Specs unchanged.
# The wilderness and outdoor_dungeon .eqg (here and in WITH_INSTALL) recaptured by S-248 task 1
# (ground lines jittered): the TER's polygon material ids alone; every other entry identical.
# The wilderness and outdoor_dungeon .eqg (here and in WITH_INSTALL) recaptured by S-258 task 1
# (ground and trees drawn by place): the TER's polygon material ids and the .zon's trees alone
# (re-drawn on the ground no height decides); vertices, triangles, Sites and every other entry
# identical, the Zone_Specs unchanged.
# Every room-built .eqg golden here and in WITH_INSTALL recaptured by S-292 task 1 (a built room's
# floor UVs laid from its wall corner): the TER's floor UVs alone; with geometry's _lay_floor_grid
# switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# The three dungeons (Zone_Spec and .eqg) recaptured by S-346 task 2: each dungeon gains its
# entryway (one more corridor, its end wall, the safe point and zone line moved into it); the
# city and the outdoor builds have none and are unchanged.
# Recaptured by S-363 task 1: the ZON gains the entryway's light (`entry_light`) and, in a decorated build,
# a fill light where no light reaches a room's Props; with those switched off the build is the old hash.
# The three dungeons (Zone_Spec and .eqg, temple_locks with and without the install) recaptured by
# S-369 task 1: each entryway takes a new shape and bends (its corridor, end wall, safe point and
# light move); every room and link unchanged.
# Recaptured at the merge of S-363 and S-367: wilderness and outdoor_dungeon take S-367's terrain (one ground
# kind round each patch), temple_locks keeps S-363's lights.
# Every entry (Zone_Spec and .eqg, here and in WITH_INSTALL) recaptured by S-397 task 1 (each race's
# own room height: rooms lower, so their walls and ceilings, the Levels' heights and the ramps and
# stairs between them move).
# outdoor_dungeon (both .eqg tables) again by S-397 task 1's fix: a move toward the flank whose wall
# takes no Tunnel is tried lower (outdoor_dungeon.plan_dungeon); seed 3's layout and Tunnel move.
# dungeon (Zone_Spec and .eqg) recaptured by S-416 task 1: its clash moves room_3-room_5's doors
# along their walls and keeps the planned room_0-room_5, where the pass swapped it for room_0-room_3.
# The wilderness and outdoor_dungeon .eqg (here and in WITH_INSTALL) recaptured for the
# EverQuest-style foliage (Dec 2026): the plains trees' bark and leaf .dds alone; again when the
# leaf cards' clear pixels took the nearest leaf's colour, not a dark fill.
# temple_locks recaptured 2026-12-21, each move traced to a commit that meant it and didn't
# recapture it: Zone_Spec by c7c8a063 (its passages take their room's ceiling); .eqg by that,
# d41ac698 (larger frame stones), d87048ab (a laid frame's courses keep their own door's height)
# and 42e2e1ab (frames from the wall's own picture). Its .eqg recaptured by S-483 task 11: a doorway
# frame's two sides step alike, and a wide stone's picture is drawn across the whole stone.
# Again by S-489 task 2 (a y-running passage's roof meets its mouth): the roof faces at the mouths alone.
# The .eqg goldens of dungeon, dungeon_flat, outdoor_dungeon and temple_locks recaptured by
# S-500 task 14 (the pack's laid stone softer): the build's
# picture entries alone; the old pack rebuilds the old bytes.
_GOLDENS = {
    # Plain dungeon with elevation (moderate verticality).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    "dungeon": (
        dict(zone_type="dungeon", room_count=8, layout="classic"), 7,
        "130cec3e9044db7a04ce06e7921e88b6c6f7c163f0d471b9f8fc2458a5a19f0d",
        "210e14f5425daf5ee9aa26c7a4c1e98c17c8e31d4479707394a23fe4c6717673"),
    # Flat dungeon (no elevation pass).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    "dungeon_flat": (
        dict(zone_type="dungeon", room_count=6, elevation=False,
             layout="classic"), 3,
        "7c3b1d57cab53479547fb1fb1a4ea02419346d46c460246e216d5243c6789701",
        "94b7715449dc89fb36d5756bc7439c9e19de58734935d9123d92168bdd5eecab"),
    # Themed dungeon with locks, race scale and dramatic elevation.
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    "temple_locks": (
        dict(zone_type="dungeon", room_count=9, locks=2, dungeon_theme="temple",
             dungeon_race="troll", verticality="dramatic",
             layout="classic"), 11,
        "43dfe5a2f687db0267007fc58faead75427e06f02c063d095fedb4be7073b10a",
        "a922e437616ac654d78d8852dfd782710a7de6707642bcfccf8a90f967ff5b91"),
    "city": (
        dict(zone_type="city", room_count=7), 5,
        "3f49bcaa4d4e3e8bbda56cbeaca8f19125070d817d02a4dad92531c4a6e5e724",
        "148f35b18adadd14936851abdffc8929e00cdf906a233bf420b2729bf3284154"),
    # Recaptured once, deliberately, by wilderness POIs task 7: the default
    # (Sites normal) build now packs Site Structures. Moved by tasks 15 and 10
    # (Site recipes and weights), by site-sockets task 6 (Sites on points)
    # and task 16 (the kind first, then the point), and by step 35 task 2 (the lava patch
    # is drawn only for a lava theme), and by step 35 task 6 (the area's extent from the plan's
    # Size: unset, seed 4 draws 9750 u square where it was 2400), and by step 35 task 11 (a
    # Group's first point from the ground still clear of every Group; lean-to plank posts;
    # the Group order uniform; whole Groups), and by step 36 task 4 (the ruin wall's fallen block
    # against its low end: the .eqg only), and by S-53 task 3 (farmsteads keep their barns and
    # stand together, the shrine's altar stone: the .eqg only, Site objects and models and the
    # trees off their ground; the TER unchanged), and by S-60 tasks 1-2 (the kind first, then
    # the Group; stock's weights; points offer each recipe's ground: the .eqg only, the .zon
    # and site_ models; the trees re-drawn round the new Site ground; the TER unchanged), and by
    # S-60's fix (a farmstead's three fences, not three or four: farmstead objects alone), and by
    # S-219 task 1 (ground drawn from the texture library: the wild_*.dds alone), and by
    # S-254 task 1 (region edges wander: the TER's heights near the cliff band and its ground
    # ids, the .zon's trees and Sites and their site_ models; the spec unchanged), and by S-267
    # task 1 (the World's points drawn by place: the .zon and site_ models alone), and by S-268
    # task 1 (the ground blend: the TER alone; the spec unchanged), and by S-272 task 2 (a wall
    # over 75 degrees cuts hard: the TER alone; the spec unchanged), and by S-283 task 1 (no
    # unused vertex: a grid vertex only fading quads touch becomes its first copy; the TER alone),
    # and by S-321 task 1 (dirt at a wall's foot, each wall triangle laid in the plane it faces on
    # its own corner copies: the TER alone; with wall_foot and wall_axes off, the old bytes), and
    # by S-334 task 1 (the ground fades into a cliff's and the rim's rock under a wall, the rock's
    # edge wandering: the TER alone; with rock_edge and ROCK_REGIONS off, the old bytes), and
    # by S-345 task 1 (no lone square of ground: a vertex shows a soft layer two of its quads
    # hold, a lone square loses a corner: the TER alone, no river here so no bank), and by S-352
    # task 1 (a quad that gives way to the ground round it fades between the two layers its
    # corners show: the TER alone; with that off, the old bytes), and by S-358 task 1 (no quad
    # shows three layers it can't fade between; the wall's dirt band wanders: the TER alone).
    "wilderness": (
        dict(zone_type="wilderness"), 4,
        "45dadcd746dd35d1e53c85fd95807d811936a5855da54fc3adf8d2ee49d51e5b",
        "aebd1961ed1ca04049c37ebff9e5332d84e697118a61c507abfd4e3a952ca3f8"),
    # Envelope-confined dungeon under a hill, with a lock. Recaptured once,
    # deliberately, by graph-layout task 12: the Envelope is now the hill's
    # disc clipped to the bowl's interior (no room under the map's edge).
    # Recaptured once more by world-sockets task 20: the spec's Spawn,
    # regions and materials now come from the placed hill's landscape. And by site-sockets
    # task 7 (Sites keep off the dungeon's rooms, not the hill; one at Normal and Dense), and by
    # step 35 task 2 (the lava patch is drawn only for a lava theme), and by step 35 task 5 (the
    # wide, flaring Mouth, in width and height: the Entrance records it, its floor 4.3 u lower;
    # rooms unchanged), and by step 35 task 12 (seed 3's host draws a scarp: the way in is
    # a cliff opening), and by step 35 task 6 (the zone from the plan's Size: unset, seed 3
    # draws 1800 x 1200 u where it was 1200 square), and by step 35 task 11 (the Sites' Group
    # order uniform, whole Groups; lean-to plank posts: the .eqg only), and by step 35 task 13 (the
    # layout laid out toward the approach, the shortest Tunnel first: the hill unchanged), and by
    # step 36 task 4 (the ruin wall's fallen block against its low end: the .eqg only), and by
    # step 42 task 2 (the zone grows to keep the entrance gap, 2400 x 1800 u: the same rooms
    # and corridors, moved together onto the new ground), and by S-60 tasks 1-2 (Sites alone:
    # the .eqg's .zon and site_ models; the spec, TER and dungeon unchanged), and by step 66
    # task 2 (seed 3 draws the medium Size, which now stands a step over small: 2400 x 2100 u,
    # was 2400 x 1800; the same rooms and corridors, moved together 1.6 u down onto the new
    # ground), and by S-60's fix (a farmstead's three fences: its fence objects alone), and by
    # S-219 task 1 (ground drawn from the texture library: the wild_*.dds alone, here and in
    # WITH_INSTALL), and by S-262 task 1 (the scarp's back and ends wander: the hill over the
    # west rooms falls where plains join the face's frozen top, so the whole layout sits 12.28 u
    # lower under the Rock_Cover, rooms' XY and the Entrance's portal, floor and mouth unchanged;
    # the .eqg's TER and .zon alone, here and in WITH_INSTALL), and by S-267 task 1 (the World's
    # points drawn by place: the .zon and site_ models alone, here and in WITH_INSTALL).
    # the .eqg's TER and .zon alone, here and in WITH_INSTALL), and by S-266 task 1 (the scarp's
    # back blends from the face's top into the hill: the rock over the rooms stands higher, so
    # the whole dungeon sits 22.49 u higher and 32.5 u further east into the hill, its west wall
    # with it and the cliff opening's mouth 66.3 u tall (was 41.0); the Entrance's portal, floor
    # and mouth columns and the Spawn unchanged; here and in WITH_INSTALL), and by S-269 task 1
    # (the scarp's end lanes join the scarp behind its face: two TER heights behind the face's
    # end move, at most 15.3 u, and the .zon's trees, re-drawn on the new ground; the Zone_Spec,
    # the dungeon and every other entry unchanged; here and in WITH_INSTALL), and by S-271 task 1
    # (the host's ground blend: the TER alone, version 3; with the blend off, the old bytes; here
    # and in WITH_INSTALL), and by S-275 task 1 (no unused vertex in the merged TER: the TER
    # alone; here and in WITH_INSTALL), and by S-321 task 1 (the host's dirt at a wall's foot and
    # wall triangles laid in their own plane: the TER alone; with wall_foot and wall_axes off,
    # the old bytes; here and in WITH_INSTALL), and by S-334 task 1 (the host's ground fades into
    # rock under a wall: the TER alone; here and in WITH_INSTALL), and by S-345 task 1 (the
    # host's lone squares of ground: the TER alone; here and in WITH_INSTALL), and by S-352 task 1
    # (the host's quads that give way fade between their corners' two layers: the TER alone; here
    # and in WITH_INSTALL), and by S-358 task 1 (the host's three-layer quads and its wall's dirt
    # band: the TER alone; here and in WITH_INSTALL), and by S-374 task 1 (the natural Mouth: its
    # arch, rock face, jambs and flare: the TER alone; with outdoor_dungeon._rim returning None,
    # the old bytes; here and in WITH_INSTALL).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    # Recorded with S-504/3 (dungeon lamps at half colour) and S-493/7, S-500/16, S-497/18 and S-494/12 (rock pictures, lava, boulders, doors).
    "outdoor_dungeon": (
        dict(zone_type="outdoor_dungeon", room_count=5, locks=1,
             layout="classic"), 3,
        "5485c5c8cdbe4e107b7514cf8a0fe4dcea296d9ffb1c843d7c21493cb5fc03c2",
        "420b5711e898f28069c6179ad0eeb7dcd1755ead1ff5ca6c0bdfc6f8f5b813dc"),
}

# The .eqg goldens above are the bytes with no install. With one (EQ_PATH), a
# build with Gates also packs the Door model (export spec task 5): recaptured
# once, deliberately, for exactly the labels with locks. Builds with no Gates
# don't move. temple_locks recaptured once, deliberately, by step 55 task 2: its doors
# are the temple's KATDOOR303A, packed in place of BBDOOR1 (every other entry identical);
# outdoor_dungeon (no theme) keeps BBDOOR1 and its bytes. outdoor_dungeon recaptured by S-60
# task 3, as its no-install entry above (Sites alone), and by step 66 task 2 (the zone), and by S-60's
# fix (a farmstead's three fences). temple_locks recaptured by step 105 task 1: its troll's
# 24 x 20 doorways take two KATDOOR301A leaves at size 100 for two KATDOOR303A at 38 (the
# .mod, its texture and the ZON's model table; every other entry identical). Both recaptured by
# S-241 task 1, as the no-install entries above (the room .dds entries alone).
# The wilderness and outdoor_dungeon .eqg goldens above and here recaptured by S-257 task 1
# (dry grass recoloured from the grass picture): wild_drygrass.dds alone, every other entry identical.
# The five room-graph .eqg goldens here and both below recaptured by S-252 task 1: corridor end floors cut at the door's wall plane (2 u x width less per flush door).
# Again by S-256 task 1: corridor walls and ceilings cut at the door's wall plane, rough walls square to it.
# dungeon and temple_locks (both tables) again by S-256 task 2: a ramp's slope starts at the wall plane.
# dungeon and temple_locks (Zone_Specs and both .eqg tables) again by S-260 task 1: the grade cap reads a straight
# ramp's run between the wall planes, so a rise at the cap is 2 u less (dungeon room_1, room_6, room_7 2 u lower and
# room_2 with them; temple_locks room_0, 1, 3, 4, 5, 6 2 u lower); nothing moves in plan.
# The wilderness and outdoor_dungeon .eqg goldens above and here recaptured by S-261 task 1 (a
# Site's way in and arrangement drawn from its point's own stream): the .zon's Site objects and
# the trees round them, and the site_ models and textures alone; the TER and Zone_Specs unchanged.
# temple_locks (Zone_Spec and both .eqg tables) again by S-270 task 1: the relax's residual settled exactly, so room_1,
# 3, 5 and 6 sit up to 0.0005 u lower and room_2 and 7 0.0002 u lower (room_1 and room_3 now exactly level over corr_3's
# zero cap); nothing moves in plan.
# The wilderness and outdoor_dungeon .eqg goldens above and here recaptured by S-281 task 1 (the
# rim draws the pack's rock, not masonry): wild_rim.dds alone, every other entry identical.
# Both entries recaptured by S-292 task 1 (a built room's floor UVs laid from its wall corner): the
# TER's floor UVs alone; with geometry's _lay_floor_grid switched off the build is the old hash.
# Recaptured again by S-296 task 1 (a built corridor's floor UVs on its room's grid): the TER's
# floor UVs alone; with geometry's _lay_corridor_grid switched off the build is the old hash.
# Recaptured again by S-301 task 1 (a door sill where a corridor's floor grid jumps): the TER's
# floor, wall and ceiling faces split on the sill's line, and the floor's materials there; with
# geometry's _lay_door_sills
# switched off the build is the old hash.
# The five room-graph .eqg goldens above and both here recaptured by S-317 task 1 (floor variety): the room floor's .dds alone; with library.varied_rgb
# drawing the plain tiled picture the build is the old hash.
# Recaptured at the merge of S-317 and S-321 (both moved these builds: the floor .dds and the TER).
# temple_locks (Zone_Spec, both .eqg) recaptured by S-327 task 1: the troll's texture scale 1.24: its themed floors and walls repeat 1.24 x wider and its built rooms are whole tiles of the wider floor (S-311).
# Recaptured by S-337 task 1 (floor variety seeded by the picture; small dirt drifts, slight warmth, small
# stains): the floor .dds entries alone; with S-337's texture changes undone the build is the old hash.
# Recaptured by S-363 task 1: the ZON gains the entryway's light (`entry_light`) and, in a decorated build,
# a fill light where no light reaches a room's Props; with those switched off the build is the old hash.
# temple_locks recaptured by S-369 task 1 (its entryway's new shape).
# temple_locks (Zone_Spec, both .eqg) recaptured by S-401 task 1: the trolls' doors leave their walls'
# middles 3 times in 10, so corr_2 and corr_7 move and room_1, room_3 and room_5 drop to -0.9 u
# (12.4, 12.4, 17.3 u before); nothing else moves in plan.
# temple_locks (both .eqg; the Zone_Spec unchanged) recaptured by S-406 tasks 1-2: the trolls'
# plain doors are cut 4.7 H wide (the Outlines drawn round them, the passages splayed out to
# them) and half their rooms draw a dome; nothing moves in plan.
# temple_locks and outdoor_dungeon (both tables) recaptured by S-423 task 1: a build with Gates
# packs our own door (obj_eqsdoor_*.mod and eqs_door_*.dds) in place of the stock one, with or
# without an install, and lists none in the ZON; so both tables now hold the same bytes.
# temple_locks (both .eqg; the Zone_Spec unchanged) recaptured by S-435 task 1: a wall's texture
# runs on round its rough legs, winding legs, pillars and breach rims (wall UVs only).
# temple_locks (both .eqg; the Zone_Spec unchanged) recaptured by step 439's texel fix: a mouth
# closed on a room's wall carries the wall's texture run (12 wall vertices' UVs only; with
# 77a66b59's geometry.py the build is the old hash).
# temple_locks (Zone_Spec, both .eqg) recaptured after origin's S-453 doorway surrounds and frames
# (4a8e2e29, then 2e052e2c, d2400c7d and f2df3317): every room gains `door_surround`
# (craft_door_architrave_wall, a new material) and its wall faces are cut round each doorway;
# nothing else in the Zone_Spec moves. With 4a8e2e29^ (3e75e3f2) the hashes are a16fa28a and
# b0fe2a74 again.
# temple_locks (Zone_Spec, both .eqg) recaptured for 6446e2dd (S-453, laid walls frame their
# doors in their own courses): every room's door_surround becomes troll_temple_doorframe_wall
# (the wall's own stone, a new material in place of craft_door_architrave_wall) and the frame's
# cuts follow the wall's courses; nothing else in the Zone_Spec moves. 6446e2dd's own pin
# (8c3f45da) never matched its tree. With 6446e2dd^ (d167552e) the hashes are 69db8d79 and
# f05b893b again.
# temple_locks (both .eqg; the Zone_Spec unchanged) recaptured by S-489 task 3: a door's cut never
# folds a wall's sloping foot.
# The four dungeon .eqg goldens recaptured by S-501 task 1 (the Zone_Specs unchanged):
# a dungeon draws the painted pictures with no setting, and its carved bands and panels lie on
# their courses.
# city, dungeon, dungeon_flat, outdoor_dungeon and temple_locks (.eqg only) recaptured by S-494
# task 2: a door the grid jumps at takes a threshold of its frame's stone, or with no stone frame
# no sill at all. temple_locks moves once more by S-493 task 6 (its laid roofs' UVs).
# temple_locks (Zone_Spec, .eqg) recaptured by S-500 task 6: the temple's floor is the picked ochre
# sandstone, so troll_temple_floor's colour, words and picture move, and nothing else.
# Recaptured by S-504 task 1: the .zon's lamps as the client reads them, and a dungeon's stored
# light (.lit); with both turned off the old pin is built.
# temple_locks (.eqg only) recaptured by S-500/17: the temple's painted floor (troll_temple_floor.dds alone).
#: Since S-465 a build reads nothing from an install, so a build with one is the build without
#: (the with-install hashes, here until S-465 task 5, were these).
GOLDENS = _GOLDENS


@pytest.mark.parametrize("label", sorted(GOLDENS))
def test_build_matches_golden(tmp_path, label):
    fields, seed, spec_golden, eqg_golden = GOLDENS[label]
    spec = plan_to_spec(ZonePlan(name=f"g_{label}", **fields).validate(), seed=seed)
    assert _spec_hash(spec) == spec_golden, "Zone_Spec changed"
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    eqg = result.eqg_path.read_bytes()
    assert hashlib.sha256(eqg[:-4]).hexdigest() == eqg_golden, ".eqg changed"


def test_heightfield_layout_matches_golden():
    """The room layout on the heightfield path (no corridor clearance, the
    half-width separation gap), which the wilderness build above never uses."""
    spec = LayoutGenerator("wilderness", seed=9).generate("g_hf", room_count=7)
    assert _spec_hash(spec) == (
        "2d7a22328be50d0760b17d21c4b6a1ef190aef1a625f95b84f90fb0bc8104a93")


class _StubEngine:
    """Three rooms in a row, sized by the engine, entered from the east end,
    rising then level: Job B's three touch points in one layout."""
    name = "stub"
    sizes_rooms = True

    def generate(self, ctx, room_count, envelope):
        from generators.layout_engine import EngineResult, Edge
        from generators.zone_spec import RoomSpec
        rooms = [RoomSpec(id=f"room_{k}", center_x=-1200.0 + 1200.0 * k, center_y=0.0,
                          floor_z=0.0, width=100.0, depth=100.0, height=ctx.ceiling)
                 for k in range(3)]
        ctx.separate(rooms)
        return EngineResult(rooms=rooms,
                            edges=[Edge(2, 1, "below"), Edge(1, 0, "level")],
                            entry=(5000.0, 0.0))


def test_engine_touch_points():
    """The engine's entry picks the entrance, ``sizes_rooms`` skips the role
    bias, and edge relations steer elevation (room 1 below room 2 on every
    seed, room 0 level with room 1)."""
    for seed in range(5):
        gen = LayoutGenerator("dungeon", seed=seed, engine=_StubEngine())
        spec = gen.generate("stub", room_count=3, add_lights=False)
        r0, r1, r2 = spec.rooms
        assert r2.role == "entrance" and r0.role == "climax"
        assert all(r.width == 100.0 and r.depth == 100.0 for r in spec.rooms)
        assert r1.floor_z < r2.floor_z - 1.0
        assert abs(r0.floor_z - r1.floor_z) < 1e-6

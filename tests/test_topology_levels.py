"""
tests/test_topology_levels.py
-----------------------------
Dungeon verticality task 4 (Requirements 4.1, 4.2; design "Levels",
"Stacking"): Levels in the graph engine.

V3  over grown graphs the Levels agree with every ``above`` / ``below`` /
    ``level`` edge; the rewrite driver rejects an application that makes the
    relations disagree round a loop, and the checker a rule (or start graph)
    that disagrees with itself.
V4  (the engine's half) ``may_overlap_in_plan`` is true only for rooms on
    different Levels with at least the Slab between them; placement leaves
    stair pairs overlapping in plan and never overlaps any other pair.

Goldens: sha256 of the Zone_Spec JSON for pinned graph builds that don't
stack (``flat``), captured by task 6 on its rule sets (the step 6 goldens
pinned the shipped sets before they gained vertical rules). Levels must not
move a build that doesn't stack. A mismatch is a regression, never a reason to recapture
(rule out a numpy/scipy bump first, as ``tests/test_layout_engine.py`` says).

The vertical rule sets here are small test sets written to ``tmp_path``.

Task 6 (Requirements 5, 6): the shipped sets' vertical rules, the
Verticality control (``flat`` no stacking and no vertical rules,
``moderate`` weights as written, ``dramatic`` x2) and V7: built dungeons'
Stacked_Share, level count and span in finding 7's bands at ``moderate``.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json

import pytest

from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from generators.layout import LayoutGenerator
from generators.layout_engine import GraphEngine
from generators.topology import embed
from generators.topology.graph import Edge, Node, TopologyGraph
from generators.topology.rewrite import BuildContext, apply_rule, grow, invariant_violation
from generators.topology.ruleset import (
    LEVEL_STEP, RuleSetError, load_rule_set, relative_levels,
)


def _spec_hash(spec) -> str:
    return hashlib.sha256(
        json.dumps(spec.to_dict(), sort_keys=True).encode()).hexdigest()


# label -> (ZonePlan fields, seed, Zone_Spec sha256). Graph engine (the default
# layout), the shipped rule sets as the themes and races pick them.
# Recaptured once, deliberately, by task 6: the shipped sets gained vertical
# rules and the Verticality control now stacks moderate and dramatic builds,
# so no plan builds step 6's output any more. The goldens now pin the
# stacking-off path, ``flat`` (vertical rules left out, one Level).
# Recaptured again, deliberately, by task 17: rooms at stock scale for their
# race.
# Recaptured by winding-tunnels task 5: relief no longer leaves a floor fan
# triangle steeper than the gate's slope (classic_eq, warren, ogre: lift only).
# Recaptured by winding-routes task 1: warren and ogre's rough corridors gain a
# ``path`` (the hash without it is unchanged).
# Recaptured by random placement task 11: every room's footprint is drawn in
# stock's proportions (sizes and aspects vary; Requirement 8).
# Recaptured by random placement task 12: an outline's wall wander no longer
# narrows a way between Cells under the gate's ``PASS_MIN`` (classic_eq, warren);
# and a shaped room's Spine runs from each door to its Core's edge (ogre).
# Recaptured by step 39 task 1: an outline fills a Cell left out between floors
# that no body fits in (a wall slit), all four. And by step 39 task 2: no
# dead-end finger or sharp corner of floor no body fits in (classic_eq, warren). And by
# step 39 task 3: the wall wander's draws follow the wall before those passes (classic_eq,
# warren, ogre).
# Recaptured by step 103 task 3: a throne room's boss stands in front of the throne, not
# inside it at the dais's centre (ogre room_6, only its POI moves).
# Recaptured by step 111 task 1: a shrine's on-dais plinth gets its altar POI on the dais
# top in front of it (temple room_2 and room_3; nothing else moves).
# Recaptured by step 249 task 1: a plain seam wears the rougher room's look, so one floor
# material moves on one corridor or its seam (classic_eq, warren, ogre; nothing else moves).
# Recaptured by step 328 task 1: temple's shrines room_3 and room_4 take a sunk water pool and
# a flush basin (``pool_3``, ``basin_4`` regions and their water material; nothing else moves).
# Recaptured by step 339 task 1: both shrines are built rooms, so ``pool_3`` and ``basin_4`` are
# rectangles (their regions alone move).
# All four recaptured by S-346 task 2: each gains its entryway corridor ``entry`` and the safe
# point moves into it (classic_eq and warren: onto its wound line). The entrance room alone
# changes (the new doorway: its open wall, an outline throat to it; ogre's plinths and their
# guards step off it). Other rooms and links unchanged.
# All four recaptured by S-369 task 1: the entryway takes a new shape and bends (its corridor
# ``entry``, the sidecar's ``entryway`` and the safe point alone move).
# Temple recaptured by S-371 task 1: its built shrines' ``pool_3`` and ``basin_4`` move onto their
# rooms' axes (``pool_3`` toward room_3's door, clear of where its dais stands, which grows, its
# plinth and altar with it); nothing else moves.
# All four recaptured by S-355 task 1, and again at its merge over S-369, S-371 and S-377: every
# door meets its room's wall (a collar of floor, whole Cells), so room outlines move, and the
# POIs, features and fills that sit on them (warren drops one). Corridors, links and the rest of
# the layout unchanged.
# All four recaptured by S-355's fix-forward: a collar cuts no Cells (the Cells it reaches are
# taken whole), and a facet room's corner cuts stop short of its doors' floor; room outlines and
# what sits on them move.
# classic_eq, temple and ogre recaptured by S-383 task 1: a grid room's corner notch a door's
# floor reaches stops short of it rather than filling (classic_eq room_8, room_9, room_11; temple
# room_1, room_4, room_6; ogre room_4, room_8: their Outlines and what sits on them). Corridors,
# links and the rest of the layout unchanged; warren doesn't move.
# classic_eq, warren and ogre recaptured by S-385 task 1: a voronoi room's corner Cell a door's
# floor reaches keeps its corner cut, stopped short of that floor (classic_eq room_1, room_4,
# room_5, room_7; warren room_0, 1, 2, 5, 7, 8, 9, 11; ogre room_2: their Outlines and what sits
# on them). Corridors, links and the rest of the layout unchanged; temple doesn't move.
# classic_eq, warren and ogre recaptured by S-386 task 1: a wandering wall holds still along a
# door's plane DOOR_RUN past the door (classic_eq room_0 to room_4; warren room_1, 3, 4, 9; ogre
# room_2: their Outlines and what sits on them). Corridors unchanged; temple doesn't move.
# warren and ogre recaptured by S-387 task 1: a hewn room's corner cut that reaches a door's run
# turns off the door's wall at 45 degrees (warren room_6; ogre room_1, room_5: their Outlines and
# what sits on them). Corridors unchanged; classic_eq and temple don't move.
# classic_eq, warren and ogre recaptured by S-388 task 1: a wandering wall holds still only to
# its door's collar, turns in at a step a few units on, and is put back on the plane only where
# it would leave a lip (classic_eq room_0 to room_5 and room_7; warren room_0 to room_5, room_7,
# 8, 9 and 11; ogre room_2, all voronoi: their Outlines and what sits on them). Corridors
# unchanged; temple doesn't move.
# warren and ogre recaptured again at the merge of S-387 and S-388 (both changes together).
# All four recaptured by S-397 task 1 at the merge with S-399 (its 45-degree door cuts and fill floor too) (each race's own room height: rooms lower, so their walls and
# ceilings, the Levels' heights and the ramps and stairs between them move).
# classic_eq and temple recaptured by S-402 task 2: the wall styles weigh step 402's shapes,
# so classic_eq room_7 (a rough lair, blob) and temple room_4 (a built hub, cross) draw a
# clover (their Outlines and what sits on them); warren and ogre don't move.
# All four recaptured by S-403 task 1: an Outline's vertex on its Box side is the side to the
# bit, not its rounding to PLACES (each moves under half a thousandth), so every outlined room's
# verts move, and a few relief values (lift, drop, a POI's z) by a thousandth and classic_eq
# room_9's fill at its third decimal. Corridors and the rest of the layout unchanged.
# classic_eq, warren and ogre recaptured by S-404 task 1: a hewn floor rises up to 0.8 H, not
# 0.5, so each hewn room's lift is 1.6 times as high (classic_eq room_6; warren room_6, room_10;
# ogre room_1, 5, 6, 7), with what stands on it (a dais or plinth's top, a POI's z) and a drop
# where headroom holds it (warren room_6). Corridors unchanged; temple doesn't move.
# ogre recaptured by S-406 tasks 1-2: its plain doors are cut 4.7 H wide (each room's Outline drawn
# round the wider door), and half its rooms draw a dome (the drop over their walls). Corridors,
# layout and the un-raced three unchanged.
# classic_eq, warren and ogre recaptured by S-410 task 1: a dais reads the floor's rise and the
# ceiling's fall over itself and a player's reach, as the mesh draws them, not the outline's
# vertices 16 u round it. classic_eq room_7 (15 u) now stands a 3.18 u dais (none before) and
# room_6's top 6.90 -> 6.51; warren room_4 6.04 -> 5.43, room_7 (18 u) 4.42 against its north wall ->
# 3.32 against its south; ogre room_6 10.05 -> 9.96. Corridors and layout unchanged; temple doesn't move.
# temple and ogre recaptured by S-412 task 1: built rooms round toward their size class's band
# (small and medium down, large to the nearest, a great hall up), a race up to 6 u tall on a half
# tile: temple room_1 84.3 x 56.2 -> 84.3 x 84.3, room_2 112.4 -> 84.3 wide, room_3 84.3 -> 56.2
# deep, room_4 112.4 -> 98.35 wide, room_6 140.5 x 56.2 -> 154.55 x 84.3, room_7 56.2 -> 84.3 wide,
# room_8 56.2 x 84.3 -> 84.3 x 98.35; ogre room_2 and room_3 (great halls) up to 234.0, room_4
# 76.17 -> 114.26 deep, room_6 76.17 -> 114.26 wide, room_7 228.52 -> 190.43 wide, room_8 76.17 ->
# 114.26 deep. Centres and the graph unchanged.
# temple recaptured by S-415 task 1: a room with no outline reads its Box's walls as walls when
# its Features and POIs are placed (``RoomGrid._by_wall``), so a floor POI stands a body's radius
# off them: room_2's and room_3's treasure 2 u in from their corners, (-186.3, 123.8) ->
# (-184.3, 121.8) and (131.3, 59.4) -> (129.3, 61.4). Nothing else moves.
# All four recaptured by S-426 task 1: each room is drawn a dais room before its size, and a dais
# room at the large class's footprint and the huge class's height; only a dais room takes a dais.
# classic_eq: room_10 152.92 x 156 x 18 -> 156 x 156 x 36 (a dais room; no dais), room_6's dais
# 6.51 -> 6.90 u, room_7 loses its 3.18 u dais (not a dais room). warren: room_1 25.46 -> 36 u
# tall, room_8 48 x 57.5 x 15 -> 53.4 x 63.9 x 36 (dais rooms), room_4's dais 5.43 -> 5.33 u,
# room_7 loses its 3.32 u dais, and the rooms are laid anew round them (room_8 and room_9 swap
# places, room_3 and room_10 stand 117 u further south). temple: the shrines room_2 84.3 x 56.2 -> 112.4 x 84.3 and room_3
# 56.2 x 56.2 -> 84.3 x 98.35, both 17.25 -> 41.4 u tall, room_4 29.27 -> 41.4 u, the
# ossuaries room_5 and room_8 22.91 -> 32.4 u, room_5 now with a 5.1 u dais; centres shift up
# to 15 u. ogre: storeroom room_5 loses its 7.65 u dais (not a dais room); nothing else moves.
# All four recaptured by S-427 tasks 1-2: a drawn dais room puts its dais up (no second roll; a
# smaller one, a stage or an aisle where the first won't stand), and the barracks' new dais line
# (its sunken aisle) draws more fortress dais rooms. classic_eq: room_10 gains a 5.1 u dais.
# warren: room_1 and room_8 gain 5.94 and 5.32 u daises. temple: ossuary room_8 trades its two
# plinths for a 5.1 u dais; shrine room_4, whose dais finds no floor, keeps its altar plinth at
# its far end. ogre: barracks room_1 is drawn a dais room, 55.62 -> 78.66 u tall, a 10.37 u dais
# for one row's pillar (its doors don't line up for an aisle). Nothing else moves.
# Three recaptured by S-428 task 1: a frame stands only where a door is meant (a Gate's door, a
# vault's Door_Spot), in a doorway material. classic_eq: corr_2's frame is a seam. temple: corr_0's
# frame is a plain opening. ogre: corr_0's and corr_8's frames are seams, and corr_6 (the Gate's)
# is framed in doorway_wall_wood_trimsheet_wall. warren and every room unchanged.
# ogre recaptured by S-428 task 5: a Gate frames nothing (locks never touch geometry), so corr_6
# (the Gate's) is a plain opening again, and room_5's and room_7's outlines, throats and decor
# spots by it move; its rooms and corridors are now identical to the same build with no locks.
# All four recaptured by S-432 tasks 1, 2 and 7: the climax moves to the farthest room
# (``layout_engine.deep_to_far_end``: the deep room swaps kind, size and shape with it; classic_eq
# room_11, warren room_9 after both, ogre room_8) and the main path stage changes (classic_eq
# descent-led at 0.12 of the rooms, warren 0.15 to 0.25), so the graph and every room move;
# temple's deep end was already farthest, and moves with the stage alone.
# All four recaptured at the master merge into S-432: S-433 task 1 draws a dog bone, T or
# clover only where its doors fit it (classic_eq's and temple's clovers draw a blob and a cut)
# and fixes three wall drawings, on top of S-432's moved climax.
# classic_eq recaptured by S-440 task 1: a climax trades draws with its District's biggest room
# before placement (``layout_engine.climaxes_drawn_big``): the climax room_11, drawn 55.4 x 113.3
# u, outgrown 3.9 x by the lair room_6's 156 x 156, so the two trade footprints and ceilings and
# every room is placed anew. warren, temple and ogre don't move (each climax within 1.6 already).
# classic_eq recaptured by S-440 task 7: the climax room_11 is grown to 0.64 of room_6's floor,
# its own shape kept (99.8 x 156 u), and room_6 keeps its 156 x 156; the rooms are placed at the
# climax's own draw, so room_11 grows in place and every other room stands as drawn.
# classic_eq, warren and ogre recaptured by S-493 tasks 1 and 5 (roofs of the walls' rock; laid
# floors and roofs flat); ogre by task 5 alone. No room or corridor moves in plan.
# classic_eq recaptured by S-501 task 1 (the painted pack has a frieze and a panel picture for
# its built rooms, which now name them: `wall_frieze`, `wall_panel`), and by S-494 task 1: its
# brick rooms take dungeon_doorframe_wall and the spec that material. Nothing moves in plan.
# All three recaptured by S-500 task 3 (no lone peak in a rock floor or roof).
# All three again by S-502 task 1: a bare hall takes pillars, and its roof rises over them.
GOLDENS = {
    # Recorded with S-504/3 (dungeon lamps at half colour).
    # Recorded with step 497 task 20: the spec names what its passages' frames are made of.
    # S-505 task 10: hewn-shaped rooms' roofs come down (their Outlines' drops alone).
    "classic_eq": (dict(zone_type="dungeon", room_count=12, layout="graph",
                        verticality="flat"), 2,
                   # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
                   "38c423e60efec980a1db3ecc69bf61220740a90f37b40ae8147854979f1a60ec"),
    # warren recaptured by S-457 task 2: corr_12 (room_6-room_9), a link its rules tagged
    # ``drop``, drops 15.1 u; with the engine's drop tags taken off, d60253ec again.
    # Back at d60253ec by S-457 task 7 (a drop never climbs to its lip): corr_12's two floors
    # are level and can't part (room_9 and room_6 are each held by a zero-grade link), so it
    # builds flush, as with no tag.
    # Recorded with S-504/3 (dungeon lamps at half colour).
    # Recorded with step 497 task 20: the spec names what its passages' frames are made of.
    # S-505 task 7: rock rooms lose their boulders, and their platforms are mounds or gone.
    # S-505 task 10: hewn-shaped rooms' roofs come down, and one room's mound and its POI are
    # lower under it.
    "warren": (dict(zone_type="dungeon", room_count=12, layout="graph",
                    rule_set="warren", verticality="flat"), 2,
               # S-502 tasks 4 and 5: a rock passage wears its rock's dark copy, so the spec names it.
               # S-507 task 1: large rock rooms take columns and heaps and keep no block but a throne's; only rooms moved.
               "13590c0141976ff4176ec6387b0eede2d2705c6af3a3558075ab45b9b6aa7d19"),
# Two recaptured by S-436 task 1: a room with a pillar stands a Size_Class step taller, in its
# race's band. warren: room_4 36.0 -> 50.91 u tall. ogre: barracks room_1 78.66 -> 90.0 u (10 H).
# Each takes ``pillar_lift`` in its layout record; nothing else moves, its walls' relief included.
# All four recaptured by S-436 task 2: each room record gains `look_finish` (the finish its look
# comes from, the middle of its dungeon's), and materials follow it. classic_eq: room's floor
# dungeon_floor -> dungeon_rock_floor (1 room). warren: 2 rooms' floors likewise. ogre: 4 rooms' and 8
# corridors' walls (3 seams' far sides) ogre_fortress_rock_wall -> ogre_fortress_wall. temple: the key alone.
# No geometry, no graph, no other field moves. warren and ogre recaptured on the merge of both tasks.
# All four recaptured on the merge of S-432 with S-436.
# temple and ogre recaptured on the merge of S-439 with origin's plinth lift (5f48bd29: a
# plinth lifts its room as a pillar does): with 5f48bd29^'s semantics.py both match S-439's
# hashes; their plinth rooms stand taller.
# temple and ogre recaptured by S-440 task 2: with no free branch the always-on wing takes a
# smaller claim (temple: the crypt takes room_2 and room_3, now a ritual chamber and an
# ossuary; ogre: the garrison takes room_4, now its barracks), the rng after the claim moves,
# and every room's size and place with it.
# temple and ogre recaptured after origin's S-453 doorway surrounds (4a8e2e29; the material follows
# the wall since 2e052e2c): every room gains `door_surround` (temple craft_door_architrave_wall, ogre
# craft_door_rustic_wall) and the spec that material; nothing else moves. With 4a8e2e29^ (3e75e3f2)
# the hashes are d040d11c and 5c7b42f9 again.
# Both recaptured for 6446e2dd (S-453, laid walls frame their doors in their own courses): the
# temple's rooms take temple_doorframe_wall (the wall's own stone) for craft_door_architrave_wall;
# the ogre's rooms, their walls rock under the fortress look, lose craft_door_rustic_wall and are
# back at the pre-frame hash. Nothing else in the Zone_Spec moves. With 6446e2dd^ (d167552e) the
# hashes are 1e80d950 (temple) and 90d3ceba (ogre) again.
# temple recaptured for 5a33a152 (the sacred wing back on the temple): the wing claims its branch
# again, so the graph and every room move (32bbec4a at eea315e2, before it).
# temple recaptured by S-500 task 6 (its floor is the picked ochre sandstone): temple_floor's
# colour and words move, and nothing else.
    # Recorded with S-504/3 (dungeon lamps at half colour).
    # Recorded with step 497 task 20: the spec names what its passages' frames are made of.
    # S-426 task 6: room_2's aisle keeps its ring pillar out of the walkway, so the room is not lifted.
    "temple": (dict(zone_type="dungeon", room_count=10, layout="graph",
                    dungeon_theme="temple", verticality="flat"), 3,
               "a85d6c9a4ee9135b5ad40a9b1994c535f3366706c7e7bb01f4c398c6532dbf67"),
    # The ogre's fortress named (step 46 task 2): with no theme an ogre now builds its
    # own warren; the hash is master's fortress hash, unchanged. Recaptured by S-327 task 1:
    # the ogre's texture scale 1.36 (fortress floors and walls 1.36 x wider, built rooms whole
    # tiles of the wider floor, S-311, so room sizes move). Recaptured by S-401 task 1: the
    # ogres' size mix (three great halls 228.5 u long, room_1, room_3 and room_6, the rest
    # 76-152 u), so every room and corridor moves. Recaptured by S-411 task 1: the great hall
    # grows as a hub (``deep_hub_large`` and ``cave_hub`` fire), so the graph and every room move.
    # Recaptured by S-415 task 1: ``deep_hub`` is drawn first (``first = true``) and the most-linked
    # huge room is drawn the biggest (``embed.crown_hall``), so the graph and every room move.
    # Recaptured again by S-415 task 1: the great hall squared to its longer side, room_3
    # 228.52 x 234.0 -> 234.0 x 234.0, so the rooms east of it shift up to 8.3 u (their
    # sizes, features and the graph unchanged).
    # Recaptured by S-439 task 1: the garrison wing no longer lays out four rooms of its own (a
    # 9-room fortress has no free branch for it now), so the base rules grow every room and
    # the graph and every room move.
    # Recaptured by S-455 task 4: the fortress grows its own grammar (rules/topology/fortress.toml),
    # so the graph and every room move; with themes.toml's fortress row on classic_eq the old
    # hash holds.
    # Recaptured by S-455 task 8 (the courtyard takes the zone's biggest draw and is a plain
    # box): the room sizes swap and every room moves (1dcbe4ef at 2892ccf9, before it).
    # Recaptured by S-406 task 6 (a race's roof stays up only at its doors and Bridges): the
    # domed rooms room_0, 2, 4, 7 and 8 change their roofs' drops; with every Outline's drop
    # cleared the Zone_Spec is the same as before it (f2338578 at 4d790616).
    # Recaptured by S-455 task 10: a hall joins the fortress's two wing roots (``court_round``,
    # not a vertical rule, so it fires at flat too), so the graph and every room move.
    # Recaptured at the merge of S-455 task 10 with S-406 task 6: both changes together
    # (24c8b673 with the hall alone, 8b9a6b1c with the roofs alone).
    # Recaptured by S-500 task 15: a fallen rock in a laid room names its rock, a material more.
    # classic_eq, temple, warren and ogre again by S-502 task 9: only the rooms' Features and heights.
    # Recorded with S-504/3 (dungeon lamps at half colour).
    # Recorded with step 497 task 20: the spec names what its passages' frames are made of.
    "ogre": (dict(zone_type="dungeon", room_count=9, layout="graph",
                  dungeon_race="ogre", dungeon_theme="fortress", locks=1,
                  verticality="flat"), 21,
             "9e5bc71f5b969a079075a141489ae4235752ae7070fbe76ed3ef3f87940458c3"),
}


@pytest.mark.parametrize("label", sorted(GOLDENS))
def test_graph_build_matches_step6_golden(label):
    fields, seed, golden = GOLDENS[label]
    spec = plan_to_spec(ZonePlan(name=f"lv_{label}", **fields).validate(), seed=seed)
    assert _spec_hash(spec) == golden, "graph-engine Zone_Spec changed"


# ---------------------------------------------------------------------------
# A vertical test rule set
# ---------------------------------------------------------------------------

# Goes down (descent), up (tower, a gallery over a hall), a ring whose
# relations agree among themselves, and a "level" shortcut that can close a
# loop across Levels (the driver must reject those placements).
VERT = '''
[set]
name = "vert"
description = "Vertical test set"
placement = "spring"
start_nodes = [ {id = "e", kind = "entrance", size = "medium"},
                {id = "a", kind = "Area"},
                {id = "d", kind = "deep", size = "large"} ]
start_edges = [ {a = "e", b = "a"}, {a = "a", b = "d"} ]

[rules.lengthen]
description = "Longer way"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "Area"}, {id = "y", kind = "Area"} ]
edges = [ {a = "x", b = "y"} ]
reattach = { x = ["x", "y"] }

[rules.descent]
description = "The way on goes down a Level"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "p", kind = "chamber", size = "medium"}, {id = "x", kind = "Area"} ]
edges = [ {a = "p", b = "x", rel = "below"} ]
reattach = { x = ["p", "x"] }

[rules.tower]
description = "A room up a stair, a dead end"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "Area"}, {id = "t", kind = "lair", size = "small"} ]
edges = [ {a = "x", b = "t", rel = "above"} ]
reattach = { x = ["x"] }

[rules.gallery]
description = "A hall with a gallery over it"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "Area"}, {id = "h", kind = "hall", size = "large"},
            {id = "g", kind = "chamber", size = "small"} ]
edges = [ {a = "x", b = "h", rel = "level"}, {a = "h", b = "g", rel = "above"} ]
reattach = { x = ["x"] }

[rules.ring]
description = "A ring of four that goes up and comes back down"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "Area"}, {id = "a", kind = "chamber", size = "small"},
            {id = "b", kind = "chamber", size = "small"}, {id = "c", kind = "chamber", size = "small"} ]
edges = [ {a = "x", b = "a", rel = "above"}, {a = "a", b = "b", rel = "level"},
          {a = "b", b = "c", rel = "below"}, {a = "c", b = "x", rel = "level"} ]
reattach = { x = ["x"] }

[rules.shortcut]
description = "Join two chambers on one Level"
match = [ {id = "p", kind = "chamber"}, {id = "q", kind = "chamber"} ]
match_hops = { p_q = [3, 3] }
replace = [ {id = "p", kind = "chamber", size = "medium"},
            {id = "q", kind = "chamber", size = "medium"} ]
edges = [ {a = "p", b = "q", rel = "level"} ]
reattach = { p = ["p"], q = ["q"] }

[rules.annex]
description = "A small room off a chamber"
match = [ {id = "c", kind = "chamber"} ]
replace = [ {id = "c", kind = "chamber", size = "medium"}, {id = "l", kind = "lair", size = "small"} ]
edges = [ {a = "c", b = "l"} ]
reattach = { c = ["c"] }

[rules.finish]
description = "Finish"
match = [ {id = "x", kind = "Area"} ]
replace = [ {id = "x", kind = "chamber", size = "medium"} ]
reattach = { x = ["x"] }

[[recipe]]
stage = "Main path"
apply = { lengthen = 2, descent = 2 }
share = 0.3

[[recipe]]
stage = "Side rooms"
apply = { tower = 2, gallery = 1, ring = 1 }
share = 0.4

[[recipe]]
stage = "Loops"
apply = { shortcut = 1 }
share = 0.1

[[recipe]]
stage = "Finish"
apply = { finish = 1, lengthen = 0.5, tower = 0.5, annex = 0.5 }
share = "rest"
'''

START_EDGES = 'start_edges = [ {a = "e", b = "a"}, {a = "a", b = "d"} ]'


def _write(tmp_path, text: str):
    p = tmp_path / "vert.toml"
    p.write_text(text, encoding="utf-8")
    return p


@pytest.fixture
def vert(tmp_path):
    return load_rule_set(_write(tmp_path, VERT))


def _disagree(graph: TopologyGraph, levels) -> list:
    """Edges whose relation the Levels break."""
    return [(e.a, e.b, e.rel) for e in graph.edges()
            if e.rel in LEVEL_STEP and levels[e.b] - levels[e.a] != LEVEL_STEP[e.rel]]


# ---------------------------------------------------------------------------
# V3: Levels agree with every above / below / level edge
# ---------------------------------------------------------------------------

def test_v3_levels_agree_over_grown_graphs(vert):
    spans = set()
    for n in (4, 7, 10, 14, 20, 26):
        for seed in range(12):
            g = grow(vert, n, seed, BuildContext(zone_type="dungeon")).graph
            assert invariant_violation(g) is None
            lv = embed.assign_levels(g)
            assert set(lv) == set(g.node_ids())
            entrance = next(r.id for r in g.rooms() if r.kind == "entrance")
            assert lv[entrance] == 0
            assert _disagree(g, lv) == [], (n, seed)
            spans.add(max(lv.values()) - min(lv.values()))
    assert max(spans) >= 2, "the vertical test set never left one Level"


def test_any_edge_takes_the_first_reached_level():
    # c is reached from e by an "any" edge, but c is tied to b (one Level
    # under a) by "below": the group {a, b, c} is placed from a, the first of
    # it reached, so c sits level with a rather than taking e's Level blindly.
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("a", "chamber", "small"),
                       Node("b", "chamber", "small"), Node("c", "chamber", "small"),
                       Node("z", "lair", "small"), Node("u", "lair", "small")],
                      [Edge("e", "a", "above"), Edge("a", "b", "below"), Edge("e", "c"),
                       Edge("c", "b", "below"), Edge("b", "z"), Edge("u", "e")])
    lv = embed.assign_levels(g)
    assert lv == {"e": 0, "a": 1, "b": 0, "c": 1, "z": 0, "u": 0}
    assert _disagree(g, lv) == []


def test_levels_independent_of_insertion_order():
    nodes = [Node("e", "entrance", "medium"), Node("a", "chamber", "small"),
             Node("b", "chamber", "small"), Node("c", "lair", "small")]
    edges = [Edge("e", "a", "above"), Edge("a", "b", "any"), Edge("b", "c", "below")]
    one = embed.assign_levels(TopologyGraph(nodes, edges))
    two = embed.assign_levels(TopologyGraph(nodes[::-1], edges[::-1]))
    assert one == two == {"e": 0, "a": 1, "b": 1, "c": 0}


def test_assign_levels_refuses_a_disagreeing_graph():
    g = TopologyGraph([Node("e", "entrance", "medium"), Node("a", "chamber", "small"),
                       Node("b", "chamber", "small"), Node("c", "chamber", "small")],
                      [Edge("e", "a", "below"), Edge("a", "b", "below"),
                       Edge("b", "c", "above"), Edge("c", "e", "level")])
    with pytest.raises(ValueError, match="disagree round a loop"):
        embed.assign_levels(g)


# ---------------------------------------------------------------------------
# The driver's new invariant and the checker
# ---------------------------------------------------------------------------

def test_driver_rejects_an_application_that_disagrees(vert):
    # p and q are 3 hops apart and p -> m goes down: a "level" shortcut p-q
    # closes a loop that goes down once and never comes back up.
    nodes = [Node("e", "entrance", "medium"), Node("p", "chamber", "medium"),
             Node("m", "chamber", "medium"), Node("k", "chamber", "medium"),
             Node("q", "chamber", "medium")]
    rule = vert.rules["shortcut"]
    g = TopologyGraph(nodes, [Edge("e", "p"), Edge("p", "m", "below"),
                              Edge("m", "k", "level"), Edge("k", "q", "level")])
    assert invariant_violation(g) is None
    apply_rule(g, rule, ("p", "q"))
    why = invariant_violation(g)
    assert why is not None and "disagree round a loop" in why
    # Through an "any" edge the same shortcut is free: no constraint to break.
    g = TopologyGraph(nodes, [Edge("e", "p"), Edge("p", "m", "below"), Edge("m", "k"),
                              Edge("k", "q")])
    apply_rule(g, rule, ("p", "q"))
    assert invariant_violation(g) is None


def test_driver_grows_round_disagreeing_placements(tmp_path):
    """A set whose only loop rule can disagree: every grown graph still agrees,
    and the driver had to reject placements to get there."""
    text = VERT.replace("apply = { shortcut = 1 }\nshare = 0.1",
                        "apply = { shortcut = 1 }\nshare = 0.25")
    rs = load_rule_set(_write(tmp_path, text))
    rejected = 0
    for seed in range(20):
        res = grow(rs, 18, seed, BuildContext(zone_type="dungeon"))
        assert relative_levels(res.graph.edges())[1] is None
        rejected += res.stats["rejected"]
    assert rejected > 0


def test_relative_levels_names_the_disagreeing_edge():
    _rel, why = relative_levels([Edge("a", "b", "below"), Edge("b", "c", "below"),
                                 Edge("c", "a", "below")])
    assert why is not None and "disagree round a loop" in why
    rel, why = relative_levels([Edge("a", "b", "below"), Edge("b", "c", "above"),
                                Edge("c", "a", "level"), Edge("c", "d", "any")])
    assert why is None and "d" not in rel
    assert rel["b"] == ("a", -1) and rel["c"] == ("a", 0)


def test_checker_rejects_a_replacement_that_disagrees(tmp_path):
    bad = VERT.replace('{a = "c", b = "x", rel = "level"}', '{a = "c", b = "x", rel = "above"}')
    with pytest.raises(RuleSetError) as exc:
        load_rule_set(_write(tmp_path, bad))
    msg = str(exc.value)
    assert "rules.ring › edges" in msg and "disagree round a loop" in msg
    assert "agree round every loop" in msg
    assert len(exc.value.errors) == 1


def test_checker_rejects_start_edges_that_disagree(tmp_path):
    bad = VERT.replace(START_EDGES, 'start_edges = [ {a = "e", b = "a", rel = "below"}, '
                                    '{a = "a", b = "d", rel = "below"}, '
                                    '{a = "e", b = "d", rel = "level"} ]')
    with pytest.raises(RuleSetError) as exc:
        load_rule_set(_write(tmp_path, bad))
    assert "set › start_edges" in str(exc.value)


# ---------------------------------------------------------------------------
# may_overlap_in_plan
# ---------------------------------------------------------------------------

def test_may_overlap_in_plan_cases():
    S = embed.Storey
    lh = embed.level_height([120.0, 90.0])
    assert lh == 120.0 + embed.SLAB
    low, up = S(0, 0.0, 120.0), S(1, lh, 90.0)
    assert embed.may_overlap_in_plan(low, up) and embed.may_overlap_in_plan(up, low)
    assert embed.may_overlap_in_plan(S(-1, -lh, 120.0), S(1, lh, 120.0))
    # Same Level: never, whatever the heights.
    assert not embed.may_overlap_in_plan(S(0, 0.0, 10.0), S(0, 500.0, 10.0))
    # Different Levels but less than the Slab between them: no.
    assert not embed.may_overlap_in_plan(S(0, 0.0, 120.0), S(1, 120.0 + embed.SLAB - 1, 90.0))
    assert embed.may_overlap_in_plan(S(0, 0.0, 120.0), S(1, 120.0 + embed.SLAB, 90.0))
    # Plain graph nodes (step 6's call) never.
    assert not embed.may_overlap_in_plan(Node("a", "chamber", "medium"),
                                         Node("b", "chamber", "medium"))
    st = embed.storeys({"a": 0, "b": -1}, {"a": 100.0, "b": 140.0})
    assert st["b"].floor == -(140.0 + embed.SLAB)
    assert embed.may_overlap_in_plan(st["a"], st["b"])


# ---------------------------------------------------------------------------
# Placement: stair pairs stay over each other, nothing else overlaps
# ---------------------------------------------------------------------------

def _engine_run(rs, n, seed, stacking=True, race=""):
    gen = LayoutGenerator("dungeon", seed=seed, engine=GraphEngine(rs, stacking=stacking))
    gen._apply_room_scale(n)
    ctx = gen._layout_context(n, "", race)
    return gen.engine.generate(ctx, n, None)


def _gap(a, b) -> float:
    return max(abs(a.center_x - b.center_x) - (a.width + b.width) / 2,
               abs(a.center_y - b.center_y) - (a.depth + b.depth) / 2)


@pytest.mark.parametrize("race", ["", "ogre"])
def test_placement_stacks_stair_pairs(vert, race):
    stairs = overlapping = 0
    for n in (8, 12, 18):
        for seed in range(6):
            res = _engine_run(vert, n, seed, race=race)
            rooms, lv = res.rooms, res.levels
            assert lv is not None and res.level_height > max(r.height for r in rooms)
            assert res.record["levels"] == {r.id: v for r, v in zip(rooms, lv)}
            for e in res.edges:
                if e.rel in LEVEL_STEP:
                    assert lv[e.j] - lv[e.i] == LEVEL_STEP[e.rel]
            st = [embed.Storey(v, v * res.level_height, r.height) for r, v in zip(rooms, lv)]
            for i in range(len(rooms)):
                for j in range(i + 1, len(rooms)):
                    if _gap(rooms[i], rooms[j]) < -1e-6:
                        assert embed.may_overlap_in_plan(st[i], st[j]), (n, seed, i, j)
            for e in res.edges:
                if lv[e.i] != lv[e.j]:
                    stairs += 1
                    overlapping += _gap(rooms[e.i], rooms[e.j]) < 0
    assert stairs > 20
    # Stair pairs are pulled over each other (92 % overlap straight out of the
    # springs); separation within a Level then moves some off. Measured on
    # this sweep: 0.81 (no race), 0.93 (ogre).
    assert overlapping >= 0.7 * stairs, (overlapping, stairs)


def test_stacking_off_ignores_levels(vert):
    res = _engine_run(vert, 12, 3, stacking=False)
    assert res.levels is None and res.level_height is None and "levels" not in res.record
    assert all(_gap(a, b) > 0 for k, a in enumerate(res.rooms) for b in res.rooms[k + 1:])


def test_one_level_stacking_is_step6(tmp_path):
    """No vertical relations: stacking on places exactly as stacking off."""
    flat = VERT
    for rel in ("above", "below", "level"):
        flat = flat.replace(f', rel = "{rel}"', "")
    rs = load_rule_set(_write(tmp_path, flat))
    for seed in range(4):
        on, off = _engine_run(rs, 14, seed, True), _engine_run(rs, 14, seed, False)
        assert set(on.levels) == {0}
        assert ([dataclasses.asdict(r) for r in on.rooms]
                == [dataclasses.asdict(r) for r in off.rooms])
        assert on.edges == off.edges


# ---------------------------------------------------------------------------
# Task 6: the shipped vertical rules and the Verticality control (V7)
# ---------------------------------------------------------------------------

from pathlib import Path
from statistics import fmean

import numpy as np

from ai.expand import VERTICAL_RULES, layout_engine
from generators.layout_engine import is_vertical, opens_level, scale_vertical
from generators.topology.ruleset import load_for_theme

RULES = Path(__file__).resolve().parents[1] / "rules" / "topology"


def test_shipped_sets_carry_the_vertical_rules():
    for base in ("classic_eq", "warren"):
        rs = load_for_theme(RULES, None, base)
        assert {"descent", "stair_hall", "gallery"} <= {n for n, r in rs.rules.items()
                                                        if is_vertical(r)}, base
        used = {r for s in rs.recipe for r in s.apply}
        assert {"descent", "stair_hall", "gallery"} <= used, base
    temple = load_for_theme(RULES, "temple")
    assert is_vertical(temple.rules["crypt"])
    # passage and tunnel stay Level drops (task 6's decision).
    assert is_vertical(load_for_theme(RULES, None).rules["passage"])
    assert is_vertical(load_for_theme(RULES, None, "warren").rules["tunnel"])


def test_scale_vertical_weights():
    rs = load_for_theme(RULES, None)
    vertical = {n for n, r in rs.rules.items() if is_vertical(r)}
    assert scale_vertical(rs, 1.0) is rs
    flat = scale_vertical(rs, 0.0)
    assert not any(r in vertical for s in flat.recipe for r in s.apply)
    # Dramatic doubles the rules that open a Level, not the dead ends hung on one
    # (S-432 task 7: doubled galleries cost dramatic its Levels).
    opening = {n for n in vertical if opens_level(rs.rules[n])}
    assert opening == {"passage", "descent", "stair_hall", "undercroft"}
    double = scale_vertical(rs, 2.0)
    for s0, s2 in zip(rs.recipe, double.recipe):
        for r, w in s0.apply.items():
            assert s2.apply[r] == (2 * w if r in opening else w)


def test_verticality_drives_stacking():
    for vert, (stacking, weight) in VERTICAL_RULES.items():
        eng = layout_engine("graph", "", vert)
        assert eng.stacking is stacking and eng.vertical_weight == weight
    assert VERTICAL_RULES["flat"] == (False, 0.0)
    assert VERTICAL_RULES["dramatic"][1] == 2 * VERTICAL_RULES["moderate"][1]
    assert layout_engine("classic", "", "dramatic") is None
    # Flat grows no vertical rule.
    plan = ZonePlan(name="f", zone_type="dungeon", room_count=20, layout="graph",
                    verticality="flat").validate()
    spec = plan_to_spec(plan, seed=5)
    rs = load_for_theme(RULES, None)
    assert not any(is_vertical(rs.rules[a[1]]) for a in spec.layout["applied"])
    assert "levels" not in spec.layout


# V7 over BUILT dungeons (plan_to_spec), per shipped set. Finding 7's bands
# (p10-p90 over nine stock zones): Stacked_Share 0.02-0.36, 1.8-4.0 levels
# (a level holds at least 10 % of the floor area), span p10-p90 of the floor
# height by area 1.1-3.7 floor-to-floor gaps (the build's level_height). The
# sweep MEAN is judged, as step 6 judges the built shape. Room floors only
# (corridors left out). Measured on this sweep, see the task 6 commit.
V7_BANDS = {"stacked": (0.02, 0.36), "levels": (1.8, 4.0), "span": (1.1, 3.7)}
V7_SETS = {"classic_eq": dict(), "warren": dict(rule_set="warren"),
           "temple": dict(dungeon_theme="temple")}
# Seeds 0-23 since S-440 (0-7 before): over eight seeds warren's mean Levels tied (2.425 moderate
# and dramatic) and the climax's size trade tipped it to 2.450 against 2.425, a sample too small
# to hold the order. Over 0-23, every V7 test of every set holds on S-440's build (moderate
# stacked / levels / span / fidelity, then dramatic's): classic_eq 0.106 / 2.483 / 1.571 / 0.969,
# 0.120 / 2.675 / 1.867 / 0.964, built shape dead end 0.299, cycles 0.103, deep end 0.368;
# temple 0.103 / 2.550 / 1.657 / 0.963, 0.125 / 2.725 / 1.891 / 0.965; warren 0.097 / 2.525 /
# 1.790 / 0.953, 0.116 / 2.667 / 1.955 / 0.952, built shape 0.171, 0.218, 0.259; flat one Level
# and nothing stacked in all 360 flat builds.
V7_SEEDS = range(24)
V7_NS = (10, 15, 20, 25, 30)
CELL = 4.0
STACK_GAP = 12.0       # a floor this far over another stacks on it (survey's CLEARANCE)
LEVEL_SHARE = 0.10


def _vertical_measures(spec) -> dict:
    rooms = spec.rooms
    lv = spec.layout.get("levels") or {}
    lh = spec.layout.get("level_height")
    stacked = total = 0.0
    by_level = {}
    for r in rooms:
        a = r.width * r.depth
        by_level[lv.get(r.id, 0)] = by_level.get(lv.get(r.id, 0), 0.0) + a
        xs = np.arange(r.center_x - r.width / 2 + CELL / 2, r.center_x + r.width / 2, CELL)
        ys = np.arange(r.center_y - r.depth / 2 + CELL / 2, r.center_y + r.depth / 2, CELL)
        X, Y = np.meshgrid(xs, ys)
        cov = np.zeros(X.shape, bool)
        for o in rooms:
            if o is not r and o.floor_z > r.floor_z + STACK_GAP:
                cov |= (np.abs(X - o.center_x) < o.width / 2) & (np.abs(Y - o.center_y) < o.depth / 2)
        stacked += cov.mean() * a
        total += a
    order = sorted(rooms, key=lambda r: r.floor_z)
    cum = np.cumsum([r.width * r.depth for r in order]) / total
    z = [r.floor_z for r in order]
    p10, p90 = z[int(np.searchsorted(cum, 0.10))], z[int(np.searchsorted(cum, 0.90))]
    return {"stacked": stacked / total,
            "levels": sum(1 for v in by_level.values() if v >= LEVEL_SHARE * total),
            "span": (p90 - p10) / lh if lh else 0.0,
            "fidelity": spec.layout["edge_fidelity"]}


def _v7_build(key):
    """``("v7", label, vert, n, s)`` -> (spec, its V7 measures)."""
    _tag, label, vert, n, s = key
    plan = ZonePlan(name="v7", zone_type="dungeon", room_count=n, layout="graph",
                    verticality=vert, **V7_SETS[label]).validate()
    spec = plan_to_spec(plan, seed=1000 * n + s)
    return spec, _vertical_measures(spec)


def _v7_sweep(shared, label, vert):
    """The sweep's dungeons, each planned once per session whichever worker asks first
    (``conftest.SharedResults``): the four V7 tests read the same sweeps, and two that run
    at once split one between them. Every read is a fresh copy."""
    return shared.get_many([("v7", label, vert, n, s) for n in V7_NS for s in V7_SEEDS],
                           _v7_build)


def _v7_means(shared, label, vert):
    rows = [m for _s, m in _v7_sweep(shared, label, vert)]
    return {k: fmean(r[k] for r in rows) for k in ("stacked", "levels", "span", "fidelity")}


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(V7_SETS))
def test_v7_moderate_falls_in_the_survey_bands(shared_results, label):
    m = _v7_means(shared_results, label, "moderate")
    bad = [f"{k} {m[k]:.3f} not in {lo}-{hi}" for k, (lo, hi) in V7_BANDS.items()
           if not lo <= m[k] <= hi]
    assert not bad, f"{label}: " + "; ".join(bad)


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(V7_SETS))
def test_v7_flat_is_one_level_and_dramatic_is_more(shared_results, label):
    for spec, m in _v7_sweep(shared_results, label, "flat"):
        assert "levels" not in spec.layout and m["stacked"] == 0.0
    mod = _v7_means(shared_results, label, "moderate")
    dram = _v7_means(shared_results, label, "dramatic")
    for k in V7_BANDS:
        assert dram[k] >= mod[k], f"{label}: dramatic {k} {dram[k]:.3f} < moderate {mod[k]:.3f}"


# Edge_Fidelity of stacked builds (moderate and dramatic): the bar is the
# measured mean less 0.03, as step 6's bars (tests/test_topology_embed.py).
# Measured on this sweep (task 6, with task 18 merged; see its commit).
STACKED_FIDELITY_MEASURED = {"classic_eq": 0.963, "warren": 0.933, "temple": 0.955}


@pytest.mark.slow
@pytest.mark.parametrize("label", sorted(V7_SETS))
def test_v7_stacked_fidelity(shared_results, label):
    for vert in ("moderate", "dramatic"):
        fid = _v7_means(shared_results, label, vert)["fidelity"]
        bar = STACKED_FIDELITY_MEASURED[label] - 0.03
        assert fid >= bar, f"{label} {vert}: mean Edge_Fidelity {fid:.4f} < bar {bar:.3f}"


# Req 6.2: the corridors' graph of stacked builds (moderate) keeps step 6's
# built shape bands. Measured (task 12): classic_eq cycles 0.104, dead ends
# 0.296, deep end 0.368; warren 0.194, 0.198, 0.263. Warren's loops come from
# Job B keeping its edges (doors along the wall for a stair, a dropped edge
# restored once clear), not the grammar: its n >= 20 cycles are at the warren
# band's 0.29 already (tests/test_ruleset_warren.py).
@pytest.mark.slow
@pytest.mark.parametrize("label", ["classic_eq", "warren"])
def test_v7_stacked_builds_keep_the_built_shape(shared_results, label):
    from tests.test_topology_embed import BUILT_BANDS, _built_shape
    rows = [_built_shape(spec, spec.layout) for spec, _m in _v7_sweep(shared_results, label, "moderate")]
    bad = []
    for m, (lo, hi) in BUILT_BANDS[label].items():
        mean = fmean(r[m] for r in rows)
        if not lo <= mean <= hi:
            bad.append(f"{m}: built mean {mean:.3f}, band {lo:.2f}-{hi:.2f}")
    assert not bad, f"{label}: " + "; ".join(bad)

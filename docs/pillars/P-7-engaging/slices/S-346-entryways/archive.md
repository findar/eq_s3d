# Archive — S-346 Entryways

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock entryways surveyed: 24 of 28 Classic to Velious zones land the player in a passage, Z and L 19 of 34 | `215bc76a` |
| 2 | Every dungeon starts in a Z or L entryway to a dead end, the safe point and first zone line in it (`CorridorSpec.entryway`) | `05b59386` |
| 3 | Acceptance: step 346's looks (the section left the look list on 2026-12-23, its game check passed) | `07f51a85` |

## Decisions

1. **Entryways is step 346** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock entryways (task 1).** In 24 of 28 Classic to Velious zones the player lands in a passage, and 3 gave no reading. Z and L are 19 of the 34 passages counting turns of 60 deg or more, about evenly split. Sizes go by H: length p25/p50 20/31 H, width 2.9/3.6 H. The zone-in end is a dead end in 30 of 34, and the player lands 23% along it. The [design](design.md#what-stock-does) has the full table.
3. **The generated entryway (for task 2)** is drawn Z or L half and half. It is 20 to 45 H long, at the race's corridor width and height, and level. It runs out of a free wall of the entrance room to a dead end with an end wall, with the safe point 15% of its length from that end. It is a `CorridorSpec` that names no `to_room` and carries a new `entry` field, built last from its own salted rng, and never a room or a pacing edge. `corridor_route` can't make an L from two rooms (`exit_axis_x` is symmetric), so the L takes its second exit axis from that field. The [design](design.md#how-the-layout-should-place-one) has the outline.
4. **The survey's first room** is floor at least twice the passage's width where the player lands, 40 u at the least and 80 u at the most. A fixed 40 u called Permafrost's and Chardok's 40 u entry halls rooms.
5. **The entryway as built (task 2).** The field is `CorridorSpec.entryway` (`"z"` or `"l"`), not `entry`, which a list field (a cave's bearings) already has. The length (20 to 45 H) governs: a Z's jog takes 0.25 to 0.55 of it (at least a width plus 1 u) and its two stubs share the rest evenly (`plan_route` puts the jog at the midpoint); an L's legs are 7 to 23 H each. The passage takes the entrance room's materials and the zone's ceiling.
6. **Dungeons only.** A city (its gate is its way in) and an outdoor dungeon (an `envelope` build, entered from the ground) get none. The fit pads by half the passage's width from rooms and corridors (stairwells too) on its storey (one over or under it with the 14 u Slab between is clear), and keeps the walk gate's 16 u cell rule (`CONFLICT_CELL`) against corridors that don't share its room. It tries the drawn shape, then the other, on every wall with no door (facing away from the rooms first), both turns, the doorway at the wall's middle and then slid half its free run either way; with no fit, all again at 0.75 and 0.5 of the length and at the band's floor (20 H). With no fit at all the build has none (0 of 50 swept).
7. **The safe point** sits on the passage's centreline, max(15% of its length, 3 H) from the dead end, 5 u over the floor; `expand._dress_rooms` puts it back on the wound path once the walls (`measure_winds`) have set it, so the spec is final before the build; the builder does the same for a spec loaded or edited. The first zone line (a `zoneline` region 2 H deep) goes against the end wall. The sidecar's `layout.entryway` names the corridor, shape, legs, length, width, room and wall.
8. **Owns widened (task 2)**: `generators/zone_spec.py` (the field), `generators/routing.py` (`entry_wall`, the entryway's exit axes), `analyzer/traverse.py` (`corridor_continuity` walks a one-ended corridor to its dead end), `ai/expand.py` (the zone line), `generators/room_context.py` (its door leads outside), `generators/resize.py` (the passage moves with its wall), and the tests that looped `spec.corridors` as room pairs (now `layout.room_links`). `tests/test_room_context.py`'s corpus budget went 5.0 to 6.0 MB: the 13 recorded dungeons each gained the entryway's corridor context (4.89 to 5.48 MB).

## Follow-ups

1. Four zones gave no entryway reading: Kaesora (its zone-in temple floor is too small a walkable piece to snap to), Kedge Keep (swum, not walked), Permafrost (its 40 u halls lead to no floor 80 u wide) and the Qeynos catacombs (a sewer passage that meets no room). Read them another way, or by eye.
2. Straight entryways: stock has 7 to 9 of 34, mostly short stubs (Befallen, Upper Guk). Offer straight as a third shape if the Z and L ones look too uniform.
3. Entryway headroom: stock's p50 is 3.1 H, and our corridor is 2.5 H.
4. Stair entryways: 8 of 34 stock passages climb 12 u or more (caves, Kael, Chardok). Ours are level.
5. A door or gate on the passage, as 7 of 34 stock ones have (the EQEmu `doors` table).
6. A zone-in marker on the **Map** and the in-game map at the entryway's dead end.
7. Edits that move or resize the entrance room carry the passage along (resize does), but `add_room`'s median-run counts and the edit tools don't know the entryway; check them.
8. A light in the entryway, as stock zone-ins usually have one near the landing.
9. The **Map**'s District label search (`mapview._free_spot` on its own region) took 17 s on raced seed 2003 (built seed 484316499): the entryway now crowds District 1's label, and the 1 px search over its 444-point outline is slow. Raced builds swept 96 s before, 173 s after (summed); speed it up.
10. The in-game check of walking in from the zone-in (346.4) is held with the other game checks: [P-3-30](../../../P-3-rof2-eqemu/OPEN.md#p-3-30).

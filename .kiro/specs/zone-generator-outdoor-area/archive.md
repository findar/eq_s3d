# Archive — zone-generator-outdoor-area

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `scripts/stock_outdoor_area.py`: 62 open Classic-PoP outdoor zones' extent (width p50 7120 u, aspect p50 1.21), 331 interiors' host size, Mouth width and way-in kinds; the defaults in decision 2 | `a5cdc84` (spec), `f857d88`, `047b102`, `1b64727` |
| 2 | The lava patch follows the plan's theme (`matrix.wants_lava`), off otherwise; themed zones keep their bytes (decision 3) | `a20b2b3`, `cb15198`, `cedb9e2`, `6089788`, `d577db3`, `7fdeab5` |
| 3 | The area is read once: `tunnel_doors`, `sidecar_block`, `_host_grid`, `_hill` read `area_world`, not `landscape_for`; byte-identical | `1f859da`, `c3e2d8f` |
| 4 | The host hill sized from rooms and race before the dungeon is laid in (`interior_side`, `matrix.host_hill`, `host_zone_size`): giant and dragon 5 rooms keep 20/20 (was 5/20, 10/20); the 223 s plan 1.5 s (decisions 4, 5) | `e214593`, `2e687e9`, `89f6800`, `6e56dd3`, `cf87fe1` |
| 5 | A wide Mouth flaring at most 45 degrees in width and in height, from stock (decision 6) | `0f8bd79`, `77fe9b7`, `ce64e1b`, `bdf8aa2`, `c5ccd6e` |
| 12 | A scarp on the host hill on 46 in 131 seeds and a cliff opening cut into it; the map's "Way in" layer (decision 7) | `5613418`, `0740a11`, `9332a46`, `d57a5db`, `f4cdf36`, `f4fb411`, `31e2524` |
| 6 | The extent from the plan's Size: wilderness bands at stock's aspect, the outdoor dungeon's zone from its Size, both counted in built cells (`built_cell_size`); the gate builds the walk surface once (decision 8) | `57633f7`, `faede6c`, `9fd3115`, `daa479a`, `6f77b65`, `7e8a733`, `aa2a1eb`, `df461ef`, `fce0c7b`, `a21413f`, `78dbc02`, `f29ce25`, `2964d40` |
| 11 | Sites take whole Groups, drawn uniformly, from ground still clear; tent poles inside the canvas (decisions 9, 10) | `4c4b7a0`, `d899617`, `ce14ab8`, `906c011`, `8c54a8c`, `e586698` |
| 7 | Gate, bands and time: Footprint Rule 1 settled per object, so dense trees cost under 3 s at huge; gate 750 passed | `77dc579`, `0fb4559` |
| 13 | The dungeon laid out toward its Mouth (`toward_approach`, `toward_envelope`), the deeper floor for tall stacks (`stack_depth`): giant 30 Tunnel median 1857 -> 122 u (decision 11) | `0007500`, `51157b1`, `3b59937`, `531d9d4`, `9278dce` |
| 14 | Giant dungeons build in time: map-file pairs by XY bin, one TER read and walk surface for the gate, numpy passes, one RoomGrid per room; giant 30 75-96 -> 29-33 s, byte-identical | `7fe3637`, `2456f11`, `eae6769`, `4ab2bf0`, `6926ea2`, `9e10828`, `2dfea29` |
| 15 | The cliff band never seals Spawn in front of a scarp: laid a cell at a time when whole would strand ground; `StrandedAreaError` is a 422 | `a2fda2b`, `dbe8794`, `2421c9e` |
| 8 | The ACCEPTANCE "Step 35" section: 10 cases, each first build through the gate | `60225f7`, `8332459`, `11504c0` |
| 9 | The user's look: "all of those things look correct.", "Tunnels look good" | `a5a85b0` |
| 10 | Close: ROADMAP, the pillars' OPEN and DESIGN, this archive | `f810e71` and its tick |

## Decisions

1. **Step 35 is the area layer** (the lead, 2026-11-28, on the user's "Yes, plan it" after "to be clear, we should be working top down. area map > dungeon > rooms > decor" and "i mean one zones area, so like a wilderness or outdoor dungeon. we should be generating the external area before anything we attach to it").
   The area is generated first; what attaches is fitted after. Ground textures
   ([P-5-3](../../../docs/pillars/P-5-look-and-feel/OPEN.md#p-5-3)) are left for a look step.
2. **Area defaults from the stock measure** (task 1, `scripts/stock_outdoor_area.py`; proposed, for tasks 4-6).
   Walked extent of 62 open Classic-PoP outdoor zones (water, island and covered zones left out, named
   in the output): width p10/p25/p50/p75/p90 4054/4803/7120/10451/13899 u, depth p50 5524, aspect p50 1.21,
   p90 1.96. Today's 2400 u is under every one, so a plan with no Size does not keep it.
   - *Size (wilderness)*: width small 4000-4800, medium 4800-7100, large 7100-10500, huge 10500-13900 u
     (p10-p25-p50-p75-p90); unset draws 4000-13900; depth = width / aspect, aspect drawn 1.0-2.0.
     At 150 u/cell, huge is up to 93 cells a side against today's 16: task 6 must time it.
   - *Size (outdoor dungeon's zone)*: weak signal, 5 zones (beholder, crushbone, mistmoore, unrest,
     citymist): width 793-3804, p50 1234 u, aspect 1.03-1.60. Medium keeps 1200; small 800, large 1700,
     huge 2500.
   - *Host margin*: rock interiors with a host of their own (69 of 132 in-zone; 57 sit in the zone's
     edge massif): footprint-to-host-edge p50 48 u (p10 11), host side / interior side p50 1.8, host
     height p50 283 u over the way in. Default: the host is the dungeon's footprint plus 48 u each side
     (never under 16), at least 1.8 times its side.
   - *Mouth width*: rock "mouth" ways in (200), p10/p50/p90 16/48/159 u. Default 48 u, drawn 32-96.
   - *Second kind*: cliff opening, the most frequent of the listed kinds (rock ways in: mouth 200, cliff
     opening 101, sinkhole 59, ravine 21; widest way per interior 85/46/23/9), weight about 1 in 3. Ruin
     stairs (74 of 443 built ways in, doors 369) belongs to built interiors. Well: no signal (a shaft
     can't be walked, so the survey can't see one).
3. **The lava patch is themed** (task 2, `matrix.wants_lava`). A wilderness or outdoor dungeon's interior lava
   patch is drawn only when the plan's element is `lava` (the rule planner's lava, magma, volcanic, molten,
   fire, volcano) or its dungeon theme is `lava_forge`; off otherwise. The spec's wilderness payload and the
   World's recipe carry `"lava": true` only when on, so themed zones keep their bytes.
4. **The host is sized from the plan** (task 4). Interior side = 2.5 × √rooms medium room sides of the race
   (graph layouts spread to ~31.5 H × √rooms on an unconstrained hill); host = side + 48 u each side, at least
   1.8 × side, never under the default hill; the zone grows to hold it in even 150 u cells. Task 6's size bands
   take the larger of the band and this. Giant 30 rooms reaches 7500 u, above stock's largest outdoor dungeon (3804 u).
5. **Three Levels is the dungeon layer's, not the area's** (the lead, task 4 review). With no hill at all the
   outdoor engine builds 2 Levels on 30 of 30 seeds at 5 rooms: `GraphEngine._descending` takes the first
   one-way graph and sets every room above the entrance to Level 0. Moved to P-7-19.
6. **The Mouth flares in width and height** (task 5, the lead). Tunnel at the race's corridor width (at most the
   40 u cell), flaring at most 45 degrees to the drawn width; the ceiling rises over the flare to height/width drawn
   0.25-1.97, p50 0.61 (stock rock mouths 32-96 u wide, n=74, `stock_outdoor_area.py`; cliff openings 1.65 p50, for
   task 12). Too tall to cover: halfway down, then the Tunnel's height; too wide: 0.8 narrower, then one cell.
7. **The scarp is the area's, the cliff opening the dungeon's** (task 12, the lead's option 2). The host Landform
   may carry a scarp (`Landform.scarp`), drawn on its own stream at `SCARP_SHARE` = 46/131 (decision 2's widest way
   per interior, mouth against cliff opening). The scarp is a frozen ~110 u face on the approach side, over a frozen
   level foot, with its top 10 u under the crown behind it. The dungeon cuts a cliff opening into it, else a Mouth:
   - the floor is at the foot, and the Apron digs at most 1 u;
   - height/width is drawn 0.48-4.43 (p50 1.65), capped by the face;
   - no Apron may rise to its floor or fall more than `MAX_GRADE` a cell.
   Synth tiles a 150 u matrix cell as 160 u, so the Socket reads the foot off the field (`scarp_foot`).
8. **The area's extent from the plan's Size** (task 6, the lead). An unset Size stays `""` on a wilderness or
   outdoor dungeon, and is medium on a dungeon or city.
   - *Wilderness* (`matrix.draw_zone_extent`): the width is drawn in the Size's band, and unset picks the band
     15/25/25/15. The aspect is drawn from stock's quantiles (`WILDERNESS_ASPECT_QUANTILES`, p10/p50/p90
     1.02/1.21/1.96, max 2.6).
   - *Outdoor dungeon* (`draw_outdoor_zone_extent`): the Size's side (unset picks one of four evenly) at
     stock's 5-zone aspect. Neither side is under `host_zone_size`, and both are even cells. A host past huge
     stays square.
   - Both draws count cells at the side a cell builds at (`built_cell_size`, 160 u: synth tiles a 150 u cell
     as 4 x 40 u), so the band holds the built terrain's width (`built_extent`). The zone size handed on is
     still in matrix units, so a World given an explicit size keeps its bytes.
   - The gate shares one walk surface between `check_bowl` and the Footprint checks.

9. **The Sites' Group order is uniform** (task 11, the lead). Placement drew the next Group in proportion to
   its size (site-sockets Req 3.4) while the points already draw Group sizes in stock's shares (Req 2.3), which
   counted the size mix twice: at task 6's zone sizes the share of Sites within 300 u reached 0.67-0.68 from
   large up (band 0.33-0.65) and single Groups fell to 0.54 (stock 0.69). Now uniform; Req 3.4 is revised.

10. **Small zones' Site R is not asserted** (task 11, the lead). Uncorrected Clark-Evans R isn't a valid measure
    at about 4 Groups a zone: built small (Normal, seeds 1000-1159) reads 1.006 with 40-seed pools 0.94-1.11,
    wider than the gap to the band's 0.95 top, and stock's own small open zones (4000-4800 u, all biomes) read
    1.09. `test_site_bands` asserts R at unset, medium, large and huge, and the share within 300 u, NN p10,
    density and single Groups at every Size; small's R is printed. No per-Size band: one band, one exemption.

11. **The dungeon is laid out toward its Mouth** (task 13, the lead). `plan_dungeon` lays each layout out again
    with its centre and way in moved toward the approach (`toward_envelope`), as far as the footprint holds, the
    Entrance takes the shortest Tunnel before the least digging, and a stacked tall race's floor limit is deep
    enough for its stack under the footprint's edge (`stack_depth`). The hill never moves. Tunnel run bar:
    flank + 2 cells; cliff openings on a 30-room or off-centre layout can't meet it (the face is fixed).

## Follow-ups

Each open one is filed in its pillar's `OPEN.md` (the ID in brackets).

- Cliff openings on big hills still give long Tunnels (task 13: dragon 12 seed 1 492 u, dragon 30 seed 15
  1081 u, giant 30 seed 15 1124 u; giant 12 seed 17 397 u is a Mouth). The scarp sits 150-320 u past the host
  footprint and round footprints stop side rooms short of the edge; the area layer's scarp placement (or a
  footprint the layout can fill) is the fix, not the dungeon.
  ([P-7-40](../../../docs/pillars/P-7-engaging/OPEN.md#p-7-40))
- Giant and dragon cliff openings are squat (200-300 u wide, 65-86 u tall, height/width ~0.3 vs stock p10 0.48):
  the scarp's ~110 u face caps them. A scarp scaled to the race's Mouth would fix it (task 12).
  ([P-7-39](../../../docs/pillars/P-7-engaging/OPEN.md#p-7-39))
- Steps 5 and 10's surveys (`outdoor_dungeon_survey.py`, `site_survey.py`) take a zone's main ground as the largest
  network by area, which in some zones is a flat sheet under the map (steamfont z -232, fieldofbone z -279);
  task 1's script picks by face count. Step 10's site densities may be off (task 1, not checked).
  ([P-7-42](../../../docs/pillars/P-7-engaging/OPEN.md#p-7-42))
- Wells: no signal (a vertical shaft can't be walked, so the survey can't see one). Sinkholes, ravines and ruin
  stairs aren't built either. ([P-7-41](../../../docs/pillars/P-7-engaging/OPEN.md#p-7-41))
- ~~The giant 30-room outdoor dungeon (7500 u zone) takes 77-152 s for one attempt (alone, seeds 3000-3004, median
  127 s; task 4 measured 119.6 s). An attempt over 120 s leaves no retry inside the 240 s budget (task 7).~~
  Resolved by task 14 (merge `cb1392c`): giant 30 26-33 s over seeds 1-10.
- Outdoor dungeon seed 1020 (dramatic, large or unset: an 1800 u zone) fails the room gate, "room_1: wall across
  throat (100.6, 1.4, 138.9, 19.4)", from task 6 (6647d62) on. The base a5cdc84 and cb42f51 pass it on the same
  five rooms in a 1200 u zone (floors 8 u lower, the Entrance elsewhere). The gate blames the rooms stage, so a
  generate rerolls them; only the pinned seed fails. Not fixed (task 7).
  ([P-2-16](../../../docs/pillars/P-2-traversable/OPEN.md#p-2-16))
- Terrain parsing is per-vertex Python: `core/ter.py` makes a Python object per vertex (~0.7 s of a giant 30
  generate, task 14's largest remaining cost outside its Owns). ([P-9-17](../../../docs/pillars/P-9-engineering/OPEN.md#p-9-17))
- An unpinned generate doesn't retry a `StrandedAreaError`: it isn't in `PLAN_ERRORS`
  (`generators/outdoor_dungeon.py`), so a seed whose area strands ground fails the generate (a 422) instead of
  drawing a fresh seed (task 15). ([P-9-18](../../../docs/pillars/P-9-engineering/OPEN.md#p-9-18))
- Turning lava on also changes nearby Sites and trees: task 8's cases l and p (seed 1, medium, lava and plain)
  build 623 vs 625 trees and 12 vs 10 Sites. ([P-5-39](../../../docs/pillars/P-5-look-and-feel/OPEN.md#p-5-39))
- No Element control in the web Controls: on the page a lava area comes only from prompt words; the API's
  Controls take `elemental_tint` (task 8).
  ([P-1-18](../../../docs/pillars/P-1-web-app/OPEN.md#p-1-18))

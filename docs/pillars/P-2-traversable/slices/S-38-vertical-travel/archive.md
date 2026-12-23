# Archive — S-38 Vertical travel

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock's vertical travel, measured: Stair survey, stock's vertical travel measured | `870ea8d8` |
| 2 | A long climb rests at landings: A long climb rests at landings; Recapture the tomb golden and the outdoor tomb corpus; Two doors on one wall keep a pier apart | `8b3dd115`, `970b7372`, `0c9494d5` |
| 3 | A spiral stair for a big climb: A spiral stair for a big climb; A spiral keeps off its own route's other legs | `5adb2f7b`, `fad6c17a` |
| 4 | The walk gate swims: The walk gate swims through water volumes | `7aee4dd3` |
| 5 | A water column between Levels: A water column between Levels; An outdoor dungeon's shaft keeps its water | `63c847d4`, `4ede1ed1` |
| 6 | Gate, bands and time: Tick tasks 6 and 7, bands and time at the base's | `a725615f` |
| 7 | Acceptance section: Step 38, rests, a spiral and a water column | `774781c2` |
| 8 | The look: dropped 2026-12-21: replaced by steps 126 and 140 (stairs) and 368 (columns), passed | — |

## Decisions

1. **Vertical travel is step 38**. Measure stock first so rests and shapes
   have targets; landings before new shapes (the user's complaint is the long flight); the gate learns to swim before a
   water column is built, so the column is gated from its first build.
2. **Stock's vertical travel, measured** (task 1, `scripts/stair_survey.py`; `styles/dungeon.json` `vertical`).
   Over 42 Classic-PoP dungeons, 606 geometric stairs (ramps with stepped art are counted apart: one found). Risers
   are 1 u p50, 2 u p90 (only 24 % in the card's 2-8 u window). Climbs of 24 u or more: longest flight 12/25/56 u
   (p10/50/90), 53 % have a landing, landings 8/13/35 u deep. Spirals: 9 stairs in 4 tower zones, rise 35-95 u in a
   33-55 u footprint. Flooded shafts that join floors: 37 in 9 zones (kedge, cazicthule, ssratemple, chardok and more).
3. **The gate swims through the spec's water regions** (task 4, `analyzer/traverse.py` `find_swims`). The water
   volume is the ZoneSpec's `RegionSpec(kind="water")` box (top = water line), the one step 24 draws its flooded
   surface at; no new marker. Voxelised (4 u XY, 2 u Z), shut where a solid face passes; a floor is in a pool by the
   open voxel over it, or a lip when an open edge is within `max_step_up` of the water line with a clear climb out.
   Pools link walk components two-way. Task 5: a shaft's region must start under its bottom floor and its top lie
   within 3 u of the upper floor's lip.
4. **A long climb rests at landings** (task 2, `generators/geometry.py`). A flight climbs at most `FLIGHT_RISE_H`
   = 25/6 H (stock's big-climb longest flight, p50; the card said p90, but its 56 u is the long flight the user
   complains of, and the brief asked for about 24 u), a landing is at least `LANDING_H` = 13/6 H (stock's landing
   p50), both read from the `vertical` block and scaled by the corridor's H (its height / 2.5): 25 u for a human,
   92 u for a giant. The fewest flights `k` under the cap: straight (`k` in a line, a landing between each) when
   the carry leg holds them, else a Switchback in today's two-lane stairwell: lane 1 holds the first half of the
   flights out (the odd one), lane 2 the rest back, a landing between each, so no floor is over another (stacking
   the flights two by two split each stair over extra map bands, and the gate's crossing check reads one floor per
   plan point). Two-flight and uncapped plans build as before; a cramped leg keeps the old stretched stair.
5. **Two doors on one wall keep a pier apart** (task 2, Owns widened by the lead: `generators/layout.py`
   `_clash_3d`). Corridors sharing a room ask `_doors_clash` for it, as the Bridge straightening did: two stairs'
   doors abutting on room_24's east wall (seed 1752055716) left an open seam.
6. **A spiral only where every Switchback overlaps** (task 3). A planned stair turns round a newel
   (`geometry._layout_spiral`) only when every Switchback stairwell overlaps rooms or the route's legs and the
   spiral's square overlaps them less; it turns under once (about 300°), so no tread is over another and every
   check that reads one floor per plan point reads a spiral as a Switchback.
7. **A water column takes a stair's own volume** (task 5, Owns widened by the lead). A planned Switchback is
   built as a flooded shaft (`generators/shafts.py`) in its stairwell, drawn at stock's share, 37/606 (stock's
   flooded shafts joining floors over its stairs, task 1), from its own rng after gating, never on a drop, a Bridge,
   a locked corridor, nor where it would be the only way to a climax or a room a lock needs. The gate judges it by
   its swim (`traverse.pool_links`), not the stair walk; a build the draw leaves dry is byte-identical.

## Follow-ups

- [P-9-22](../../../P-9-engineering/OPEN.md#p-9-22): `site_survey.regions` reads a 0x29 region type only from the fragment's name, but most dungeons name it
  `Z0001_ZONE` and put the type (`WTN__…`, `DRNTP…`) in the user-data string, so it sees no water or zone lines
  there; `stair_survey.water_regions` reads both. Its water and zoneline numbers may have missed regions in
  such zones (task 1).
- [P-5-40](../../../P-5-look-and-feel/OPEN.md#p-5-40): the water shafts found are not checked in 3D or in the client: the qcat and kedge ones that "join" nothing
  may be BSP-region quirks rather than shafts (task 1).
- [P-2-21](../../OPEN.md#p-2-21): the Sidecar's connector record (`builder.py`) says `switchback` but not how many flights or landings (task 2).
- [P-2-17](../../OPEN.md#p-2-17): `generators/rebuild.py` `SHELLS.key` leaves the spec's regions out, so a kept shell could carry swims for water
  regions a later spec with the same TER no longer has (task 4; a partial rebuild keeps them, so it is latent).
- [P-2-18](../../OPEN.md#p-2-18): `corridor_continuity` knows nothing of swims: if task 5 builds the water column as a corridor, its local flood
  will fail it (task 4).
- [P-2-22](../../OPEN.md#p-2-22): the Sidecar's connector record and the map read a spiral or a water column as a `switchback` stair
  (tasks 3 and 5).
- [P-2-23](../../OPEN.md#p-2-23): a room edit that reroutes a shaft corridor keeps its `shaft_<id>` water region where it was; the layout sets
  it once (task 5).
- [P-5-48](../../../P-5-look-and-feel/OPEN.md#p-5-48): a water column's lower doorway is a vertical water face the player walks into: not looked at in 3D or the
  client (task 5).
- [P-7-53](../../../P-7-engaging/OPEN.md#p-7-53): `outdoor_dungeon.py`'s placement retry takes `math.floor` of an infinite reading and crashes outdoor dungeon,
  dragon, 30 rooms, seeds 15 and 17 (moderate); on master too (found in task 3's sweep).

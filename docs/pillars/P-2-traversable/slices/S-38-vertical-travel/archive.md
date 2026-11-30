# Archive — S-38 Vertical travel

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Vertical travel is step 38** (the user, 2026-11-29: "Vertical travel"). Measure stock first so rests and shapes
   have targets; landings before new shapes (the user's complaint is the long flight); the gate learns to swim before a
   water column is built, so the column is gated from its first build.
2. **Stock's vertical travel, measured** (task 1, `scripts/stair_survey.py`; `styles/dungeon.json` `vertical`).
   Over 42 Classic-PoP dungeons, 606 geometric stairs (ramps with stepped art are counted apart: one found). Risers
   are 1 u p50, 2 u p90 (only 24 % in the card's 2-8 u window). Climbs of 24 u or more: longest flight 12/25/56 u
   (p10/50/90), 53 % have a landing, landings 8/13/35 u deep. Spirals: 9 stairs in 4 tower zones, rise 35-95 u in a
   33-55 u footprint. Flooded shafts that join floors: 37 in 9 zones (kedge, cazicthule, ssratemple, chardok and more).
3. **A long climb rests at landings** (task 2, `generators/geometry.py`). A flight climbs at most `FLIGHT_RISE_H`
   = 25/6 H (stock's big-climb longest flight, p50), a landing is at least `LANDING_H` = 13/6 H (stock's landing
   p50), both read from the `vertical` block and scaled by the corridor's H (its height / 2.5): 25 u for a human,
   92 u for a giant. The fewest flights `k` under the cap: straight (`k` in a line, a landing between each) when
   the carry leg holds them, else a Switchback in today's two-lane stairwell: lane 1 holds the first half of the
   flights out (the odd one), lane 2 the rest back, a landing between each, so no floor is over another (stacking
   the flights two by two split each stair over extra map bands, and the gate's crossing check reads one floor per
   plan point). Two-flight and uncapped plans build as before; a cramped leg keeps the old stretched stair.

## Follow-ups

- [P-9-22](../../../P-9-engineering/OPEN.md#p-9-22): `site_survey.regions` reads a 0x29 region type only from the fragment's name, but most dungeons name it
  `Z0001_ZONE` and put the type (`WTN__…`, `DRNTP…`) in the user-data string, so it sees no water or zone lines
  there; `stair_survey.water_regions` reads both. Its water and zoneline numbers may have missed regions in
  such zones (task 1).
- [P-5-40](../../../P-5-look-and-feel/OPEN.md#p-5-40): the water shafts found are not checked in 3D or in the client: the qcat and kedge ones that "join" nothing
  may be BSP-region quirks rather than shafts (task 1).
- The Sidecar's connector record (`builder.py`) says `switchback` but not how many flights or landings (task 2).
- Two stairs out of one wall may abut with no pier: `layout._clash_3d` lets two corridors sharing a room touch, and
  only the Bridge straightening asks `_doors_clash`. Cave graph dramatic 28 rooms, seed 1752055716: room_24's E-wall
  doors 378-396 and 396-414 meet, the floor's edge 388.5-399.1 straddles both, and the gate finds an open seam
  (`test_a_dais_tops_edge_is_no_way_through`). Asking `_doors_clash` for the shared rooms in `_clash_3d` clears it
  (tried, not committed: `layout.py` is outside task 2). Task 2's bigger stairwells moved this layout (task 2).
- `test_bridges::test_straightening_keeps_off_a_door_already_on_the_wall` needs a re-pin: seed 21's layout moved
  (its invariant still holds); seed 57 (room_4, corr_23/corr_27, N wall) has a Bridge door beside another (task 2).
- The room corpus's `cave_graph` recording no longer matches on master either (`record_rooms.py --check` at
  `2546607`), a drift from before task 2; it has no stair (task 2).

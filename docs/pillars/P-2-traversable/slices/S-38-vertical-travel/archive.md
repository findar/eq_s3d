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
3. **The gate swims through the spec's water regions** (task 4, `analyzer/traverse.py` `find_swims`). The water
   volume is the ZoneSpec's `RegionSpec(kind="water")` box (top = water line), the one step 24 draws its flooded
   surface at; no new marker. Voxelised (4 u XY, 2 u Z), shut where a solid face passes; a floor is in a pool by the
   open voxel over it, or a lip when an open edge is within `max_step_up` of the water line with a clear climb out.
   Pools link walk components two-way. Task 5: a shaft's region must start under its bottom floor and its top lie
   within 3 u of the upper floor's lip.

## Follow-ups

- [P-9-22](../../../P-9-engineering/OPEN.md#p-9-22): `site_survey.regions` reads a 0x29 region type only from the fragment's name, but most dungeons name it
  `Z0001_ZONE` and put the type (`WTN__…`, `DRNTP…`) in the user-data string, so it sees no water or zone lines
  there; `stair_survey.water_regions` reads both. Its water and zoneline numbers may have missed regions in
  such zones (task 1).
- [P-5-40](../../../P-5-look-and-feel/OPEN.md#p-5-40): the water shafts found are not checked in 3D or in the client: the qcat and kedge ones that "join" nothing
  may be BSP-region quirks rather than shafts (task 1).
- [P-2-17](../../OPEN.md#p-2-17): `generators/rebuild.py` `SHELLS.key` leaves the spec's regions out, so a kept shell could carry swims for water
  regions a later spec with the same TER no longer has (task 4; a partial rebuild keeps them, so it is latent).
- [P-2-18](../../OPEN.md#p-2-18): `corridor_continuity` knows nothing of swims: if task 5 builds the water column as a corridor, its local flood
  will fail it (task 4).

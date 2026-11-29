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

## Follow-ups

- [P-9-22](../../../P-9-engineering/OPEN.md#p-9-22): `site_survey.regions` reads a 0x29 region type only from the fragment's name, but most dungeons name it
  `Z0001_ZONE` and put the type (`WTN__…`, `DRNTP…`) in the user-data string, so it sees no water or zone lines
  there; `stair_survey.water_regions` reads both. Its water and zoneline numbers may have missed regions in
  such zones (task 1).
- [P-5-40](../../../P-5-look-and-feel/OPEN.md#p-5-40): the water shafts found are not checked in 3D or in the client: the qcat and kedge ones that "join" nothing
  may be BSP-region quirks rather than shafts (task 1).

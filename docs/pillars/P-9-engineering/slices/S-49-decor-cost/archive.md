# Archive — S-49 Decor check cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The decor cut check judges the TER and Props exactly as the gate reads them, and the gate reuses its floor and Prop verdict: 38 decor builds byte-identical, 218.8 s to 200.8 s (base with no cut check 186.8 s). Room-graph dungeons and cities are back to base; outdoor dungeons are not (P-9-25) | `c4a2399`, `51b7d91` |
| 2 | `stage.py decor_stage` settles each room as the build does | `09a1d54` |

## Decisions

1. **Decor check cost is step 49** (the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now"). Opened from open items whose files no step in flight owns.
2. **The cut check judges what the gate reads** (task 1): the TER parsed back from its written bytes, the gate's
   arguments (default agent, corridors), each Prop as float32 with its model as packed. The gate takes that shell
   when bytes and agent match, and the Prop verdict when `placed_key` matches the ZON's Placed list.

3. **S-49-Req-1 holds for room-graph dungeons and cities only** (the lead, at the close): outdoor dungeons'
   ZON also places veg_/site objects, so their gate checks the Props again; that remainder is P-9-25.

## Follow-ups

- Outdoor dungeons still check Props twice (od6: 37.6 s against a no-cut base of 26.3): their ZON also places
  veg_/site objects, so the gate's Placed list differs from the cut check's. Needs a cheaper or per-shell cached
  `check_room_props` in `analyzer/footprints.py`.
- `decor_stage` settles rooms but does not apply the build's cut drops (`drop_cutting_props`) or its per-room
  decor seeds, so a staged room can still keep a Prop the build drops.

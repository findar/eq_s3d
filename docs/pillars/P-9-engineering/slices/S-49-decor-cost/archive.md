# Archive — S-49 Decor check cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Decor check cost is step 49** (the user, 2026-11-30: "Continue work on other items that are unblocked.  We can merge these as is and leave acceptance as pending  for now"). Opened from open items whose files no step in flight owns.
2. **The cut check judges what the gate reads** (task 1): the TER parsed back from its written bytes, the gate's
   arguments (default agent, corridors), each Prop as float32 with its model as packed. The gate takes that shell
   when bytes and agent match, and the Prop verdict when `placed_key` matches the ZON's Placed list.

## Follow-ups

- Outdoor dungeons still check Props twice (od6: 37.6 s against a no-cut base of 26.3): their ZON also places
  veg_/site objects, so the gate's Placed list differs from the cut check's. Needs a cheaper or per-shell cached
  `check_room_props` in `analyzer/footprints.py`.
- `decor_stage` settles rooms but does not apply the build's cut drops (`drop_cutting_props`) or its per-room
  decor seeds, so a staged room can still keep a Prop the build drops.

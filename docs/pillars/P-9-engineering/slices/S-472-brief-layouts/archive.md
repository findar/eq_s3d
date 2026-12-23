# Archive — S-472 The brief's plain layout pictures and slot words

## What landed

## Decisions

- **Each slot carries its own words, in `slots.json`** (task 1), not a `slot_words` table in `brief.json` as the card first asked. Every material of a build already has words (`MaterialSpec.description`: the theme's for its floor and wall, "frieze carved in ..." for a matched tile, a liquid's, a trim's), so `slots[].words` copies them and the brief writes none of its own. A brief with no theme has words too.
- **`slots[].layout_file` is `null` exactly where the slot has no painted recipe** (task 1): the liquids today. The picture is `picture(e)` saved as 24-bit PNG at `tile_px`; a matched tile's is the carved one.
- **New keys go last** (task 1): `layout_file` then `words` end each slot, and `layouts` ends `brief.json`'s `files`. The format number stays 1.

## Follow-ups

## Notes

# Archive — S-475 The brief gives the stock game's fidelity

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `3d42a0da` | `analyzer/style_builder.py` measures a picture's colours and the size of its finest detail; `scripts/measure_fidelity.py` adds `textures.fidelity` to the four measured profiles; the brief's `slots.json` carries it as `fidelity_bands`; the format document says how each is measured |

One merge into master: `c74af9ce`. Batch over `d69a8b60`: gate 887 passed, 10 xfailed; full 8289 passed, 5 failed, 11 skipped, 18 xfailed; the 5 passed when rerun alone.

## Decisions

- **Advice, not a check** (task 1): the brief's `check_textures.py` does not judge the fidelity numbers, and no build reads them. An art tool chooses how to hold to them.
- **Detail size is a shrink test** (task 1): the smallest of 32, 64 and 128 pixels a picture can be shrunk to and scaled back from, within a quarter of its brightness spread. A wave needs about six pixels to pass.
- **Colours are counted as the game draws them** (task 1): a compressed stock picture shows more colours decoded than its artist chose.

## Follow-ups

## Notes

- Stock pictures are richer than expected: the dungeon median is 2,064 colours and full-size (256 px) detail; one picture in ten is as coarse as 128 px. The four looks are close to each other.
- Each profile file's `"textures_measured"` line gained a comma; no older number changed.
- `equiv.py check --fast`: 38 of 38 the same.

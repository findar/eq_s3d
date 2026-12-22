# 3 — The Kenney library becomes the first pack

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-466-Req-4](../requirements.md#s-466-req-4), [the plan's step 4](../../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs), as `Move:` commits: `assets/textures/kenney-retro-fantasy/` gets a `pack.toml` whose `[picks]` holds every stem table of [`generators/textures/library.py`](../../../../../../generators/textures/library.py) (`THEMES`, `SURFACE_DEFAULTS`, `GROUND`, `LIQUIDS`, `LARGE`, `RECOLOURS`, `NATURAL_STEMS`, `COVER_GROUNDS`, `TINT`), and the pack provider draws it in Texture_Mode `library`. The folder stays where it is.

## Done when
- [x] `Move:` commits only; `python scripts/equiv.py check --fast` passes before each, with no re-record.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check` (all 47 cases) passes with no re-record after the last commit.
- [x] `grep -n "LIBRARY_DIR\|kenney" generators/textures/*.py` finds nothing, and no stem literal is left in a table there (`grep -n "floor_ground_\|wall_brick_\|floor_tiles_" generators/textures/*.py` finds nothing).
- [x] The first commit adds a test that the manifest's `[picks]` equals the tables in code (`""` for `None`); a later commit deletes the tables.
- [x] `python scripts/check_pack.py assets/textures/kenney-retro-fantasy` exits 0.
- [x] `python scripts/check_parts.py` clean; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Every rule must read the manifest exactly as it read the code: the longest theme suffix, the big race's swap, a variant's `_damaged` file and a doorway's stem only where the file exists (now: where the pack has the picture), a floor's variety seeded by its stem.
- The sidecar's `library_png` is a path from the repo root, and the corpus hashes it: the folder must not move (design, "Where the plan and the code differ").
- Names stay importable ([`REARCHITECTURE.md`](../../../../../REARCHITECTURE.md#rules-for-the-whole-plan), rule 6): `library.THEMES` (read by `generators/material_zone.py`), `COVER_GROUNDS` (by `builder.texture_manifest`) and the rest become values read from the manifest. Tests that import `LIBRARY_DIR` read the pack's folder instead, in the same commit that drops it.
- The folder is named once, outside `generators/textures/`: `rules/packs.toml`, read through `packs.rules`, unless the code shows a better home; say which in the archive's Decisions.
- `generators/covered.py` compares a pick with `"wall_rock"`: leave the code, note in the archive that a different library pack would change it.
- The pack's pictures are kept as downloaded: add `pack.toml`, edit nothing else there but a line in `SOURCE.md`.
- The Pages build copies `assets/` whole, so the manifest reaches the page; check the page still builds a room.

## Result
✔ 6ae9a624 · 5842 passed; gate and full: lead batch

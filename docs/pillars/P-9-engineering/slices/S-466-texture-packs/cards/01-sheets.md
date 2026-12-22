# 1 — Sheets in the pack format, and the pack check learns slots

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-466-Req-1](../requirements.md#s-466-req-1) and [S-466-Req-2](../requirements.md#s-466-req-2), as [the plan's steps 1, 2 and 5](../../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) list them, in the form [`design.md`](../design.md#the-manifest) gives: `[textures]` and `[picks]` in `pack.toml`, read by `packs.load` into a new `Pack.sheets`, and checked against the texture sheet by `scripts/check_pack.py`. Nothing in a build reads them yet.

## Done when
- [x] `python -m pytest tests/test_packs.py -q`: a pack with textures and no models loads; each `[textures]` field and each `[picks]` table is read; the pictures come out as pixels; one refusal for each fault (no slot, a missing file, a frame or variant file missing, a side not a power of two, over the cap, a `[picks]` stem with no file), each naming the image and the field.
- [x] The same file: `check_pack.py` refuses a copy of a good sheet pack whose `temple_wall.png` is 128 px, and one whose `slot` is not the one `sheet.slot_of("temple_wall")` gives, exit 1 naming the image and its slot; it passes the good copy, and `python scripts/check_pack.py packs/fixture` still exits 0.
- [x] `python -m pytest tests/test_texture_sheet.py -q`: `scripts/texture_brief.py` writes a `pack.toml` beside `slots.json` (`[pack]` left for the owner to fill, a `[textures]` line per file with its slot), and `check_pack.py` passes that folder once `[pack]` is filled and a plain `tile_px` picture stands in for each file.
- [x] `python scripts/check_parts.py` is clean: `packs` imports only `model` and `scene`.
- [x] `python scripts/equiv.py check --fast` passes with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- The size rules (design, "Where the plan and the code differ"): a named image is the sheet's `tile_px` square; a picked image has each side a power of two that divides `tile_px`. Read `tile_px` from the sheet; add no number to code ([`AGENTS.md`](../../../../../../AGENTS.md), "Architecture conventions").
- `packs` can't import `generators`, so the slot check is in the script; the loader checks only what it can alone.
- A manifest and its pictures come from strangers, as with models: a path out of the folder or a corrupt picture is a refusal, not a crash ([step 465 card 1](../../S-465-packs/cards/01-pack.md)).
- `[picks]` only has to be read and checked here; nothing writes one until task 3.

## Result
✔ 2e9d74f2 · 5832 passed; gate and full: lead batch

# Archive — S-466 Texture sheets from packs

## What landed

| Task | What | Commits |
|---|---|---|

## Decisions

1. **A pack's texture art is `Pack.sheets`** (task 1, `packs/sheets.py`): `named`, each `[textures]` entry as a `Named` (its picture, `materials`, `frames` and `frame_ms`, `variants`; `fills` and `Sheets.for_material` give what it fills), and `picks`, a `Picks` of the nine tables (`""` read as None; every table optional, `tint` 0 when unsaid) with `pictures`, every PNG at the top of the folder by stem. Pixels are RGBA and read-only.
2. **What is checked where** (task 1): `packs.load` refuses what the pack alone shows (fields, files, a path out, an unreadable picture, a side no power of two, over `limits.texture`, a `[picks]` stem with no picture, a material filled twice); `check_pack.sheet_faults` what needs the sheet: the slot `slot_of` gives, every named picture (frames, variants) `tile_px` square, frames only in the `liquid` slot, a `none`-layout slot refused, a picked picture's sides dividing `tile_px`. The brief's `pack.toml` leaves out a `none`-layout material. `Fault` and the field reader moved to `packs/fields.py` (re-exported from `packs`), and `gltf.pixels` is a function both readers use.

## Follow-ups

## Notes

# 1 — Library provider

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-219-Req-1](../requirements.md#s-219-req-1), [S-219-Req-2](../requirements.md#s-219-req-2). Add a `library` Texture_Mode: a provider that picks a pack PNG for a material by its surface class and name (stone, brick, rock, dirt, grass, sand, wood, tiles, water...), tiled up to the texture size without blurring the pixel-art look, written as DDS like the others; its module names the pack's folder, `SOURCE.md` and licence. Use it where a labelled placeholder is drawn today (wilderness ground and liquids) and wherever `EQ_S3D_TEXTURE_PROVIDER=library` asks; a material no pack texture fits keeps its placeholder.

## Done when
- [x] Every material the generators name mapped or left to its placeholder, as a table in the archive; a dungeon, a city and a wilderness built with `library` and their GLBs opened; the provider's tests (a known name gets its PNG, an unknown one its placeholder, the bytes the same run to run); no EverQuest client art committed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The pack's files are third-party: read them, never edit them. Step 3 and the interesting-textures spec set the modes (`factory.py`'s docstring).

## Result
✔ 38456a9e, 8f2f67aa · quick ✔ 4287 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)

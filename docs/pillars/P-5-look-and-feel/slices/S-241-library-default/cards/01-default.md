# 1 — Library everywhere

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-241-Req-1](../requirements.md#s-241-req-1). Make `library` the default Texture_Mode for dungeon and city surfaces as well as wilderness; `recipe`, `placeholder` and the env override still choose the old painters. Show first that only texture entries move, then recapture the goldens.

## Done when
- [x] A dungeon, a city and a wilderness built before and after: only texture entries differ (every TER, ZON and model byte-identical, named in the commit); `tests/test_texture_control.py` and the recaptured golden tests in full; the page's Textures box still picks each mode.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 219's archive has how the goldens were recaptured and why the env override never makes a zone worse.

## Result
✔ 214d8b62 · quick ✔ 4373 passed; gate and full: lead batch; full ✔ 6119 passed (lead batch `2c4d21f8`)

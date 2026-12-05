# 1 — Everywhere

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-229-Req-1](../requirements.md#s-229-req-1). Send the Textures choice from Describe mode too, add `main.py generate --textures default|recipe|library` (the env override still wins), and show a Textures row in the readout for the version on screen.

## Done when
- [x] A described dungeon built with Library; a CLI build with `--textures library` and its manifest; the readout naming the choice for a new build and a reroll; the server, web and CLI tests; `cd web; npx vite build`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 223's archive has the request field and `texture_mode`.

## Result
✔ 95cc8791 · quick ✔ 4363 passed; gate and full: lead batch; full ✔ 6109 passed (lead batch `4606bc31`)

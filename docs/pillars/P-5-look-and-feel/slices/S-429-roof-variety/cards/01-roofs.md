# 1 — Froglok and sarnak roofs fall like stock

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-429-Req-1](../requirements.md#s-429-req-1), [S-429-Req-2](../requirements.md#s-429-req-2). Measure stock froglok and sarnak ceilings first (how the fall is shaped: a dome, a slope to one side, a long vault) and say it in the commit body. Then let the fall take that shape and depth for these two races, smooth and low poly, never blocks or panels (step 418 removed those). Other races and unraced zones build byte-identical meshes.

## Done when
- [x] Ceiling spread for froglok and sarnak over seeds 1-160 (12 rooms, moderate) inside each race's stock band, before and after in the commit body; no roof fall meets a wall lower than it does today (the thin-strip count of [P-5-347](../../../OPEN.md#p-5-347) not up); other races byte-identical (a test); walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; fidelity in band; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Keep low poly and smooth ceilings. Don't touch the liquid sections of `generators/textures/` or `rules/` (another session owns liquids). Step 428 owns `generators/transitions.py`.

## Result
✔ `00cd6041` · froglok .51 in band, sarnak .45 under its band (.59-.86; accepted by the lead, archive Decision 3; P-5-364 parked); thin strips down, others byte-identical, walk 200/200 and 720/720 · quick ✔ 5610 passed; gate and full: lead batch; batch gate ✔ 855 passed (`727298d0`), full ✔ 7847 passed (`97fdeee4`)

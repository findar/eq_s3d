# 1 — Survey and design

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-325-Req-1](../requirements.md#s-325-req-1). Read Mistmoore and Lower Guk (`mistmoore.s3d`, `gukbottom.s3d`) and other zones with hidden walls (read only, `F:\everquest_rof2`): the faces drawn with a wall texture but not collidable (the WLD passable flag; in `.eqg` a polygon without the 0x01 collision flag, [LESSONS](../../../../../LESSONS.md)), how big, what lies behind them (a secret room, a shortcut, a District link), and whether the server's map treats them as open. Then write a design: where our layouts would put a hidden wall (a District link, a way to a climax or treasure room, a loop shortcut), how the walk gate and the solvability check read it (passable, never the only way unless a lock says so), how the maps show it (or hide it), and the files a build would change.

## Done when
- [x] The survey's table (zones, hidden faces, sizes, what's behind) in the commit; the design names the placements, the gate and map rules, and the files.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 6's archive (graph layout); step 31's archive (District links).

## Result
✔ d8067dbc, 6b0599a6 · quick ✔ 4888 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)

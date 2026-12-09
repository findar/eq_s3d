# 1 — Survey and design

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-341-Req-1](../requirements.md#s-341-req-1), [S-341-Req-2](../requirements.md#s-341-req-2), [S-341-Req-3](../requirements.md#s-341-req-3). Read stock (read only, `F:\everquest_rof2`): zones with ladders or climbable walls (for example Kaesora, Highpass, Kael, Paineel's lifts, and EQG zones with ladders) and zones with ice floors (Velious: Iceclad, Tower of Frozen Shadow, Velketor's, Eastern Wastes; later ice zones). For each, read the polygon flags, material names and shader properties, WLD region fragments (0x29 region types and their names, such as `WTN_`, `LAN_`, `DRN_`, `SLN_`), EQG region and `.ter`/`.zon` records, and the EQEmu server's region and map code (`zone/map`, `azone`, the region type enum) for any climb or slip type. Write the design: what each is, where it is stored, what the RoF2 client does with it, and what our builds should write; open the build step's outline in the design.

## Done when
- [x] A survey table per zone (surfaces, flags, regions, counts) in the design and the commit; the survey script's test; the answer to each question (climb, slick) with its evidence, or an honest "no marker found" with what was searched.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to `F:\everquest_rof2` or `F:\emu\server`; core/wld.py and core/eqg.py read the formats.

## Result
✔ 50c135b1 · quick ✔ 5056 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)

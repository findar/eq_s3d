# 10 — A mine's galleries wind

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
[S-459-Req-1](../requirements.md#s-459-req-1). The 459.3 look failed on 2026-12-23: the mine's hall from room_4 to room_9 read as a plain Z-shaped passage, not as a gallery dug along the ore. Task 1 gave a mine delve longer halls (`hall = 1.5` in `rules/topology/themes.toml`) and nothing else, so a mine's hall is the same passage every theme builds, only longer. Read with `plan_to_spec` at the look's settings (mine delve, graph, moderate, 30 rooms, seed 4, master `2fbe13ed`): corr_2 is a square three-leg Z, 104 u door to door, 18 u wide and 15 u high like all 32 corridors, in rock (`rough` 0.05) but with no `wind` and no `path`, so its legs are straight and its two corners square. Of the zone's 21 level halls 11 are such three-leg Zs, and only 12 of its 32 corridors wind at all: a leg winds only when it is long enough between its run-ins and has room beside it (`transitions.measure_winds`, `routing.wind_leg`, the `[tunnel]` in `rules/walls/rough.toml`), and a 104 u Z's legs are too short.

Make a mine delve's level halls read as dug galleries: the line a gallery takes door to door wanders the way a drift follows a seam (a winding route line with eased bends, step 25's `measure_routes` and `routing.wind_route`, taken in place of the square Z where it clears everything else), for every level mine hall long enough to show it. Find why corr_2 gets no route line first and fix that cause; a theme value (a key in the theme's `themes.toml` entry, as `hall` is) may turn it on for a mine, but no other theme's build may change. Then write 459.3 again in `docs/acceptance/LOOKS.md` for the first seed from 4 whose longest level gallery winds, take the "Hold off" note off its section, and say in the test what a gallery looks like.

Not this task: side cuts where the ore ran out, a gallery that swells into a worked chamber, timber props. If the line alone can't make a gallery read as one, say so in the Result and the archive's Notes.

## Done when
- [x] A test in `tests/test_hall_length.py`: over mine delve seeds 1-16 at 30 rooms, the share you set of the level halls longer than the length you set take a winding line (no square corner between their run-outs), and no other theme's corridors change (the counts before and after, and the share and length, in the commit body). `python -m pytest tests/test_hall_length.py -q` green.
- [x] The walk gate passes the new 459.3 link (`python -m analyzer.traverse` on its build, or the server's generate validated in one attempt), and the mine's median hall stays within 1.5 H of its 12 H target (task 1's measure).
- [x] `python scripts/equiv.py check --fast` differs only in mine delve builds, re-recorded in a `Behaviour:` commit that names them.
- [x] 459.3 in `docs/acceptance/LOOKS.md` names the new seed, hall and rooms; `python scripts/check_links.py` clean.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- Held files ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture"): `generators/geometry.py`, `generators/mesh/` and `generators/shapes/` build the winding strip and are phase 5's; `generators/semantics.py` is phase 4d's. This task changes which corridors get a line, not how one is built. If the fix needs a held file, stop and report.
- A layout change moves other looks' rooms: re-check the open mine delve looks (455's Reference names seed 5) at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").
- `rules/` is being edited by other sessions: fetch origin before you start and before you merge.

## Result
✔ deff8024 · quick 6003 passed; gate and full: lead batch. The line takes the square corners out (78 → 122 of 141 long level Z halls, seeds 1-16) but is two 45 degree bends on most halls; it may not be enough on its own to read as a dug gallery ([archive Notes](../archive.md#notes)). Not looked at in 3D.

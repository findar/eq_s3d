# 8 — A panel sits in the bond

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-494-Req-4](../requirements.md#s-494-req-4), its second half, by [the design](../design.md#5-a-joint-that-runs-on-past-a-panel). It closes [P-5-405](../../../OPEN.md#p-5-405), a check the owner failed.

## Done when
- [x] `_set_walls` works out, for each panel, the wall's own picture at its two sides: which columns they fall on, and where the upright joints are in the course the wall draws just over the panel and just under it. It moves the panel along its stretch of wall, by half a stone at most either way, to where both sides are farthest from those joints. The move is the smallest that does it, and none where the wall shows no upright joints.
- [x] `matched._off_the_perpends` does this arithmetic already, for a panel in the middle of the tile. Give it the rows and the middle column the panel has on the wall, rather than write a second one. On the wall it reaches half a stone either way, not a course's height (26 px against 43 in the tomb), and the joints over and under come first, the slivers it also weighs second: by its score as it is, 2 of the lair's 81 panels stay 3.8 px from a joint. `matched.layout` keeps its own move, by the reach and the score it has today: with the new score there the carving's place goes 4 px in the wizard's lair and up to 51 in the tomb. The artist's brief takes the carving's place from it, and the accepted pictures have their carving there: without it [task 4](04-panels.md)'s cut goes wrong again, by 12 px in the temple and the wizard's lair and 16 in the tomb, and `scripts/pack_ledger.py` calls those three panels stale.
- [x] Every check a panel passes today it still passes at its new place: clear of doors and their frames, of corners, of what stands near the wall, and on whole wall (`_wall_covers`). A panel that can't move stays where it was. And at its new place no corner of it lies within 0.01 u of an edge of the wall's own faces, as the frieze's lines keep clear of their corners: a corner a hair from such an edge leaves an open seam, and the walk gate refuses the zone. On master that is so in the wizard's lair of seed 511169 (`room_4`). It was so in the lair of seed 911002 too (`room_8`), which passes since [step 502](../../S-502-doorways-and-halls/tasks.md)'s pillars came in. Moving the panels mends the first. Without this rule, taking the place farthest from the joints breaks the temple of seed 911015 (`room_8`). With the rule all three pass, and the body says so: each graph, 16 rooms, moderate.
- [x] `tests/test_matched_walls.py`: on a built wizard's lair (graph, 12 rooms, seed 1, `textures=recipe`), a fortress and a temple, read from the mesh (one made with `build_mesh` straight from the plan holds no panel until `builder.assign_texel_densities` has set the tile sizes): no panel's side lies within 4 px of an upright joint of the course over it or under it. It fails on master; the body says for how many panels of how many.
- [x] Before and after pictures of one panel of each of the three, looked at, and described in the commit body.
- [x] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [x] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A panel shows its picture moved to its own place (`du`, `dv`), so its own columns say nothing of the wall round it. That is why the rule in `matched.layout`, which chose a place within the tile, never changed a wall.
- Two panels in one stretch are evenly spaced today. After this they may stand a stone's half off that. Say if it shows.

## Result

✔ a13729e1 · quick: 6603 passed, 1 failed (a byte pin, recorded after; its file then passed); gate and full: lead batch

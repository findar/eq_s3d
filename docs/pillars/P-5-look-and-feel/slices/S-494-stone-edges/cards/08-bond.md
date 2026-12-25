# 8 — A panel sits in the bond

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-494-Req-4](../requirements.md#s-494-req-4), its second half, by [the design](../design.md#5-a-joint-that-runs-on-past-a-panel). It closes [P-5-405](../../../OPEN.md#p-5-405), a check the owner failed.

## Done when
- [ ] `_set_walls` works out, for each panel, the wall's own picture at its two sides: which columns they fall on, and where the upright joints are in the course the wall draws just over the panel and just under it. It moves the panel along its stretch of wall, by half a stone at most either way, to where both sides are farthest from those joints. The move is the smallest that does it, and none where the wall shows no upright joints.
- [ ] `matched._off_the_perpends` does this arithmetic already, for a panel in the middle of the tile. Give it the rows and the middle column the panel has on the wall, rather than write a second one. `matched.layout` then needs no move of its own: say in the body what that changes in the pictures we carve.
- [ ] Every check a panel passes today it still passes at its new place: clear of doors and their frames, of corners, of what stands near the wall, and on whole wall (`_wall_covers`). A panel that can't move stays where it was.
- [ ] `tests/test_matched_walls.py`: on a built wizard's lair (graph, 12 rooms, seed 1, `textures=recipe`), a fortress and a temple, read from the mesh: no panel's side lies within 4 px of an upright joint of the course over it or under it. It fails on master; the body says for how many panels of how many.
- [ ] Before and after pictures of one panel of each of the three, looked at, and described in the commit body.
- [ ] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A panel shows its picture moved to its own place (`du`, `dv`), so its own columns say nothing of the wall round it. That is why the rule in `matched.layout`, which chose a place within the tile, never changed a wall.
- Two panels in one stretch are evenly spaced today. After this they may stand a stone's half off that. Say if it shows.

## Result

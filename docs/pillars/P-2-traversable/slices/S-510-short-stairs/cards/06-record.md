# 6 — One recording and the whole check

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-510-Req-1](../requirements.md#s-510-req-1). The corpus, the recordings and the byte pins tell the finished builds, once.

## Done when
- [ ] The ten cases of `scripts/equiv.py` that no longer build what they are kept for (`dungeon_levels`, `_shaft`, `_ladder`, `_vaulted`, `_looped`, `_winding`, `_junction`, `_large`, `districts_sequential`, `districts_switchback`) have a seed or setting that does.
- [ ] Corpus, room recordings, material snapshot and byte pins recorded in one `Behaviour:` commit; `python scripts/equiv.py check` is 48 of 48.
- [ ] `python scripts/tier.py gate` and `tests/test_race_sizing.py -m ""` have no failure; twelve themes at seeds 1 to 3 walk with no gap and no see-out.
- [ ] [Task 1](01-short-stairs.md)'s table measured again on the final code.
- [ ] Both look links opened on the finished build, at a straight stair and a folded one.

## Result
Open.

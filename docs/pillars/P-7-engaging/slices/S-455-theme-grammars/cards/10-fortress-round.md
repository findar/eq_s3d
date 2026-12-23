# 10 — A fortress you can walk round, its throne above the courtyard

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1). The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), 455.3 at seed 5) found the fortress's throne two Levels below its courtyard, and every wing a dead end off the courtyard. Keep the throne on or above the courtyard's Level, and join at least one wing back to the courtyard by a second door so the fortress can be walked round. Also fix the 455.3 and 440.3 text, which calls room_1 the courtyard while the Map labels it battle_arena (its tag is courtyard): either the label or the text should change, whichever is wrong.

## Done when
- [x] A check in `tests/test_theme_grammars.py`: over seeds 0-39 at 16 and 30 rooms, the fortress throne's floor is not below the courtyard's, and the courtyard sits on a loop through at least one wing (counts before and after in the commit body). `python -m pytest tests/test_theme_grammars.py -q` green.
- [x] Tasks 4 and 8's fortress bands still hold (the courtyard is still among the three largest rooms); the walk gate passes the 455.3 links (seeds 3 and 5).
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result
✔ b8726d0b · test_theme_grammars 29 passed; quick ✔ 5902 passed (+2 re-pinned in the commit, re-run green); gate ✔ 889 passed, full ✔ 8328 passed (batch 31277bf5; three re-run green alone after a seed re-point).

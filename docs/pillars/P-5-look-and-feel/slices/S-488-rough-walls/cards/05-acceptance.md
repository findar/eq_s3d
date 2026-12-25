# 5 — The look's section

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-488-Req-9](../requirements.md#s-488-req-9): one section in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md), under "Rooms", in the [look format](../../../../../acceptance/README.md#how-to-write-an-acceptance-file). One test, 488.1: a mine's galleries, `mine_delve`, seed 4 (graph, moderate, 30 rooms), at `corr_2` and then `corr_17`, the two corridors of 459.3, with the painted pack (`pack=painted_all`). It answers 459.3 and says so: do the walls look broken and rough with no long flat face, does the outside of a bend turn without one sharp edge, and do the two read as dug. The floor checks passed and are not asked again. The words 459.3 used, its link and its doors are in `git show cc3e411e^:docs/acceptance/LOOKS.md`, under "Step 459".

## Done when
- [x] The section is in the list and its contents, with the test, its **Link to test** bullets and two or three yes or no checks marked **[MUST]** or **[SHOULD]**, a "Known, not this step" part (ceilings, floors and the inner corner of a bend as they were; and one thing the new cut left, a lip across the ceiling of `corr_17` where it leaves its bend: ask whether it bothers them) and a collapsed Reference block (polygons, moves, the commit).
- [x] Each focused corridor is what the goal says at the merged code: `python -m pytest tests/test_hall_length.py -q` builds the zone; correct the names if a layout merge moved them.
- [x] `python scripts/check_links.py` is clean.

## Pitfalls
- Plain words for a 5th-grade reader; numbers go in the Reference block.
- A layout change moves every open look's rooms ([`docs/LESSONS.md`](../../../../../LESSONS.md#geometry--fields), "Geometry / fields").
- Tests it will move: none expected; a docs-only task.
- The look is ready only when the site has the commit. Say so in the integration note, with the waiting row for [`OPEN.md`](../../../../../../OPEN.md).

## Result
✔ 73145f3e · tests/test_hall_length.py 29 passed at -n 0 (corr_2 and corr_17 build at seed 4, no name moved); check_links clean; lint 0 new · quick: GitHub, on the merge

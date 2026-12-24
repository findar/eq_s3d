# 5 — The look's section

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-488-Req-9](../requirements.md#s-488-req-9): one section in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md), under "Rooms", in the [look format](../../../../../acceptance/README.md#how-to-write-an-acceptance-file). It is for whether natural walls read as rock somebody could have found or dug, and not as folded card. Three tests, all links on the GitHub Pages site:

| Test | Zone (graph, moderate, 30 rooms) | Focus |
|---|---|---|
| 488.1 A cave's walls | `cave`, seed 1 | `room_3`, a cavern 139 by 156 u and 47 u tall |
| 488.2 A mine's gallery | `mine_delve`, seed 4 | `corr_2`, then `corr_17`: the two corridors of 459.3 |
| 488.3 A hewn hall | `mine_delve`, seed 4 | `room_2`, a hewn storeroom 112 by 156 u and 31 u tall |

488.2 answers 459.3 and says so: its checks ask again whether the walls look broken and rough with no long flat face, whether a bend has a single sharp edge, and whether the two read as dug. Its floor checks passed and are not asked again.

## Done when
- [ ] The section is in the list and its contents, with the three tests, each with its **Link to test** bullet and two or three yes or no checks marked **[MUST]** or **[SHOULD]**, a "Known, not this step" part (ceilings and floors as they were) and a collapsed Reference block (polygons, moves, the commit).
- [ ] Each focused room or corridor is what the table says at the merged code: `python -m pytest tests/test_wall_relief.py -q -k gate` builds both zones; read their specs and correct the table's rooms if a layout merge moved them.
- [ ] `python scripts/check_links.py` is clean.

## Pitfalls
- Plain words for a 5th-grade reader; numbers go in the Reference block.
- A layout change moves every open look's rooms ([`docs/LESSONS.md`](../../../../../LESSONS.md#geometry--fields), "Geometry / fields").
- Tests it will move: none expected; a docs-only task.
- The look is ready only when the site has the commit. Say so in the integration note, with the waiting row for [`OPEN.md`](../../../../../../OPEN.md).

## Result


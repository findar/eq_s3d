# 11 — A mine's galleries read dug

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
[S-459-Req-1](../requirements.md#s-459-req-1). The 459.3 look failed a second time on 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md), failure 1; corr_2 [from inside](../../../../../acceptance/results-2026-12-23-pm/459.3-corr2-eye.jpg) and [from above](../../../../../acceptance/results-2026-12-23-pm/459.3-corr2-top.jpg), corr_17 [from above](../../../../../acceptance/results-2026-12-23-pm/459.3-corr17-top.jpg)), at mine delve seed 4 on master `2331520`. [Task 10](10-mine-galleries.md)'s bends are there: corr_2 (room_4 to room_9) turns 45 degrees into a 28 u slanted run and turns back, and corr_17 (room_3 toward room_6) zigzags about 20 degrees each way. But neither reads as a gallery dug along the ore. The walls are flat planes that meet at sharp edges, corr_2's floor is laid stone tile in a herringbone, and corr_17's is laid brick or planks. From inside, corr_2 is a paved passage with its corners cut off.

Where that comes from, read at master `f84b49e8` and not run:

- **The floor.** A corridor takes the style of its rougher end (`transitions.draw_transitions`), and `wall_styles._apply_look` moves a surface onto rock only where that style's `[look]` says `rock`. [`rules/walls/hewn.toml`](../../../../../../rules/walls/hewn.toml) has `floor = "theme"`, so a hewn gallery keeps the theme's laid floor; only [`rough.toml`](../../../../../../rules/walls/rough.toml) has `floor = "rock"`. About half a mine's halls are hewn ([archive](../archive.md#decisions) decision 9).
- **The walls.** A corridor's break is its style's `corridor_break`: 0.05 of its width for hewn against rough's 0.15, so a hewn gallery's walls stay nearly flat, and the two sides of the winding strip meet at each bend in one sharp edge.

Make a gallery theme's dug corridors read dug. They are the corridors `transitions.gallery_tunnel` already picks: a plain corridor, in a style with a break, in a theme whose halls are galleries (`ThemeEntry.galleries`, the mine delve alone).

1. **The floor is earth or rock,** never tile, brick or planks: the rock look on the floor, as a rough corridor has it.
2. **The walls are broken like rough rock's,** so no long flat plane and no single sharp edge shows at a bend.

First find which style and materials corr_2 and corr_17 wear at seed 4, and say so in the commit: corr_17's brick or planks may come from the room at one end, from the far side of a seam or from a dressed passage, not from hewn's look. A built corridor (corr_26, room_9 to room_13) stays built, and no other theme's build may change.

Then write 459.3 again in `docs/acceptance/LOOKS.md`, under "Graph layout": the section left the list when the look failed. Say in the test what a dug gallery looks like (rock under foot, broken walls, soft bends).

Not this task, from the [archive's Notes](../archive.md#notes): a narrower gallery, a tunnel rule of its own with shorter runs, side cuts where the ore ran out, a gallery that swells into a worked chamber, timber props. If the floor and the break together still can't make a gallery read as one, say so in the Result and the Notes.

## Done when
- [x] A test in `tests/test_hall_length.py`: over mine delve seeds 1-16 at 30 rooms, every plain dug gallery (task 10's set) has a rock or earth floor material (no masonry or wood recipe) and a break of at least the value you set, a built corridor keeps its floor, and no other theme's corridors change (the counts before and after, and the value, in the commit body). `python -m pytest tests/test_hall_length.py -q` green.
- [x] The walk gate passes the 459.3 link (the server's generate validated in one attempt, or `python -m analyzer.traverse` on its build).
- [x] `python scripts/equiv.py check --fast` differs only in mine delve builds, re-recorded in a `Behaviour:` commit that names them.
- [x] `python -m pytest tests/test_texture_sheet.py -q` green (a gallery's rock floor is a kind of texture the sheet already names, or its slot is added in the same change).
- [x] 459.3 is in `docs/acceptance/LOOKS.md` again with its contents line, naming the seed, halls and rooms as built; `python scripts/check_links.py` clean. The integration note names its "Waiting on the user" row.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- Held files ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture"): `generators/geometry.py`, `generators/mesh/` (with `mesh/passage/`, which builds a corridor's broken walls and the strip's bends) and `generators/shapes/` are phase 5's; `generators/semantics.py`, `ai/themes.py` and `rules/themes/` (the mine's floor recipe and colours) are phase 4d's. This task changes which look and how much break a gallery takes, not how a break is built nor what the theme's floor is. If the sharp edges can't go without the mesh, land the floor and the break, stop, and report: the rest then waits on the hold as an open item.
- A built floor cuts hard where it meets anything else (LESSONS, "A texture blend respects what the two materials are"): a gallery's rock floor ends at the door line of a tiled room, with no fade.
- No room or door may move (task 10 moved none), so the other open mine looks keep their rooms. If one does, re-point them (LESSONS, "A layout change moves every open look's rooms").
- `rules/` is being edited by other sessions: fetch origin before you start and before you merge.

## Result
✔ 45f9b75f · quick ✔ 6048 passed (the card's two files, `-n 0`: 35 passed); gate and full: lead batch. The floor is rock on all 222 long dug halls (104 were laid) and every break is 0.15 or more; walk gate 24 of 24. The walls may still not read dug: the rest is in the held mesh ([archive Notes](../archive.md#notes)). Looked at as a plot from above only, not in 3D.

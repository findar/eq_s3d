# 8 — The look's section

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-483-Req-8](../requirements.md#s-483-req-8): one section in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md), under "Surfaces and light", in the [look format](../../../../../acceptance/README.md#how-to-write-an-acceptance-file), with one test, 483.1: a painted zone on the site. It is for how the accepted pictures read together in a zone: do the walls, floor and ceiling look like one hand-made place, and do the pictures sit right on the mesh (courses level, no seams, bands where bands belong). It is not for counts, links or the control: tests prove those.

The test's link is the Pages site's, with `pack=painted_all`, on the theme whose baseline row has the most materials from the pack, at that row's seed, with `focus=` on a room that shows a wall, a floor, a ceiling and a doorway. A second bullet links the baseline page, for the other themes, as a thing to open, not a check.

## Done when
- [ ] The section is in the list and in its contents, with test 483.1, its **Link to test** bullet, two to four yes or no checks marked **[MUST]** or **[SHOULD]**, a "Known, not this step" part (the materials the pack does not paint yet, from the baseline; liquids, which another step owns) and a collapsed Reference block (the row's numbers, the pack's commit).
- [ ] The link's zone builds: `python -m pytest tests/test_pack_baseline.py -q -m slow -k <the theme>` passes (task 5's test of that theme's pinned zone).
- [ ] `python scripts/check_links.py` is clean.

## Pitfalls
- Write for a 5th-grade reader; numbers and code names go in the Reference block.
- One look, one test: the step opened while more than 10 looks wait ([`GOALS.md`](../../../../../../GOALS.md#priority-3)).
- The look is ready only when the site has the commit: say so in the integration note, with the waiting row for [`OPEN.md`](../../../../../../OPEN.md) (the lead writes it).
- Re-check the focused room at the seed after any layout merge ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A layout change moves every open look's rooms").

## Result
✔ 7f7439d6 · quick ✔ 6134 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone). Written before task 7's smoke run was proven: the look is ready once the site has these commits.

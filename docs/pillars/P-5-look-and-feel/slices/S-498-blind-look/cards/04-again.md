# 4 — The second blind look

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
Run the look by its page (`docs/acceptance/BLIND.md`, [task 2](02-score.md)) on current master, with a run name that has not been used.

## Done when
- [x] The judges are started as the page says, so they are given no project instructions and no memory, and nothing beyond the page's instructions for judges. The checker is a fresh agent too.
- [x] `docs/acceptance/RESULTS-<date>-blind.md` has the bar, the table, the planted faults found, the counts of [task 3](03-counts.md) beside the first look's, and each confirmed fault with its item.
- [x] Each theme's result is in the row "Passes a blind look, theme by theme" of the "First release" table in [`ROADMAP.md`](../../../../../../ROADMAP.md#first-release). A theme that fails gets its confirmed "at once" faults filed as open items, at most three a theme, and nothing else.

## Pitfalls
- Don't rerun a look because of its result. A theme is judged again only after a change on master that mends what gave it away.
- A theme that fails by the score and has no confirmed fault to mend is a case for the owner, not for another look.

## Result
✔ run `look2` over `00a9568c` · counts (16 of 16 planted found) · 4 of 10 themes pass, 6 of 12 in all · [results](../../../../../acceptance/RESULTS-2026-12-27-blind.md)

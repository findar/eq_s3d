# 2 — Race homes as rule data

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-48-Req-3](../requirements.md#s-48-req-3). Move `RACE_HOME_THEME` into a `[races]` table in
`rules/topology/themes.toml`, read by the loader the theme rules already use.

## Done when
- [ ] The Python table is gone; a test plans every race with no theme and gets the same theme as before.
- [ ] Spec digests over the races and seeds step 46 used are unchanged (say which); quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 7a2599e · 4782 passed (full, alone); 90 race specs (seeds 7, 46, 1001) same hash

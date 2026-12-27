# 6 — One command a tier

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-492-Req-2](../requirements.md#s-492-req-2): `scripts/tier.py` runs a tier whole: everything but its `timed` tests side by side, then those alone, then one line in a log that says what ran on which commit and what failed.

## Done when
- [x] `python scripts/tier.py quick|gate|full` runs the tier's tests without the `timed` ones as today (same workers, same profile: "Tests" in [`AGENTS.md`](../../../../../../AGENTS.md)), then its `timed` ones with `-n 0`, prints each failure's name and one summary, and exits 1 on any failure. Arguments after `--` go to both.
- [x] It takes the machine's lock itself, once for both parts, through `run` in [`scripts/heavy.py`](../../../../../../scripts/heavy.py). `run` sets `EQ_S3D_HEAVY_HELD` for its command, and a `run` that finds it set starts its command at once without taking the lock: so `python scripts/heavy.py run -- python scripts/tier.py full`, the way the rules say to run it today, doesn't wait for itself for ever. A test holds the nested case, with `lock_dir` pointed at a temporary folder.
- [x] Each part writes its own junit file, never one path for both; the names and counts come from those.
- [x] It adds one JSON line to `tiers.log` beside `heavy.log`: when, branch, commit, how many files were changed or untracked, the tier, passed, failed, skipped, seconds, the failures' names, and `moved`: true when the commit or a tracked file changed while it ran. When it moved, the summary says so, and to run it in a worktree of its own.
- [x] `python scripts/tier.py log` prints the last ten lines, readable. `python scripts/tier.py last full` prints the last full run with no failure and how many commits this branch is past it, and exits 1 when there is none.
- [x] `tests/test_tier.py`, under 20 s: the pieces that build the commands, read a result and write and read the log, with pytest itself not started. One more test holds the split on a small folder of made-up tests that it writes (timed and not, slow and gate): the two commands of each tier collect between them exactly what the tier's old command collects.
- [x] The same check over the real suite, once by hand; both counts go in the commit body.
- [x] `python scripts/tier.py quick` passes on your branch; its summary goes in the commit body.

## Pitfalls
- The lock is not re-entrant today: `heavy.py`'s `run` waits with no limit while another holds it.
- Collecting the whole suite takes about 85 s, so no test does it.
- The quick tier on GitHub ([`tests.yml`](../../../../../../.github/workflows/tests.yml)) calls pytest itself; [task 2](02-nightly.md) moves it.
- Don't edit [`AGENTS.md`](../../../../../../AGENTS.md): the close writes the new commands there. The old ones must still run.

## Result
✔ 378fbbba · tier.py quick ✔ 7132 passed; gate and full: lead batch

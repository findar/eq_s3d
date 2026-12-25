# 7 — The machine's lock lets small runs share, in the order they came

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-492-Req-6](../requirements.md#s-492-req-6). [`scripts/heavy.py`](../../../../../../scripts/heavy.py) lets one run at a time have the machine, whatever its size, and gives the machine to whoever asks at the right moment. Measured from its log, noon on 2026-12-24 to 08:50 on 2026-12-25: 211 runs held it for 1035 of 1230 minutes and waited 1985 between them. Only 408 of those minutes went to runs of nine processes; the rest went to builds and small groups of tests that use six or fewer. One finished branch waited 45 minutes while eight later runs went before it.

## Done when
- [x] **Two places.** `python scripts/heavy.py run --small -- <command>` says that the command uses at most four processes. The machine has two places: a small run takes one, any other run takes both. So two small runs go side by side, eight processes, fewer than the nine a tier uses. Nothing ever runs beside a run that isn't small.
- [ ] `--small` with a pytest command that asks for more (`-n auto`, or a number over 4) is refused at once with a sentence that says why. A pytest command with no `-n` is one process, and is let through.
- [x] **First come, first served.** A run that has to wait puts a ticket in a folder beside the lock (`heavy.queue/`, named by the time it came and its process id) and holds an OS lock on it, as it does on `heavy.lock`. It takes its places only when no older ticket is held. A ticket nobody holds is a dead run's: whoever finds it removes it. A small run never passes an older run that waits, so a big run always gets its turn.
- [x] The places are OS locks too (two bytes of `heavy.lock`, the first being the one held today), so a run that dies gives its places back, and an older copy of the script in another worktree still waits for a run that holds the first place.
- [x] `status` lists every run that holds a place, then who waits, in order, with how long each has waited. `log` lines keep their form; a small run's say `small`.
- [x] `tests/test_heavy.py` (new), in under five seconds, with a lock folder of its own (never the real one) and a short poll: three runs that come one after another start in that order; two small runs overlap; a big run overlaps neither a small one nor another big one; a small run that comes after a waiting big one starts after it; a run that dies while it waits doesn't hold up the next; `--small` with `-n auto` is refused.
- [x] By hand, beside the real lock: a small run of ten seconds from your worktree while another worktree's run holds the machine, with the lines of `status` and `log` it gave, in the commit body.
- [x] The docstring says all of this in a few lines. Your report has the sentence to add to "Tests" in [`AGENTS.md`](../../../../../../AGENTS.md); the lead adds it.

## Pitfalls
- The script runs on Windows here and on Linux on GitHub: `msvcrt.locking` and `fcntl.flock` differ (`flock` locks a whole file, so on Linux two places need two files or `fcntl.lockf`). The test runs on both.
- Other worktrees run the older script today, and will for a day. The worst that may come of it is one of their runs beside a small one.
- Don't add a time limit after which a run gives up: a full run may hold the machine for 70 minutes.
- [Task 6](06-tier.md) calls `run` from Python and has it skip the lock when it already holds it: keep `run(command)` callable.

## Result

497953b2 · 17 passed (20 runs); box 2 open: a pytest command with no `-n` is refused, not let through (`pytest.ini` adds `-n auto`), for the lead to decide.

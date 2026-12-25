# 5 — The same draws in every run

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-492-Req-5](../requirements.md#s-492-req-5). Hypothesis (6.170.5, pinned in [`requirements.txt`](../../../../../../requirements.txt)) adds to its draws the constants it finds in every module of ours the process has loaded so far (`hypothesis.internal.conjecture.providers._get_local_constants`; files under `tests/` don't count, scripts do). `derandomize=True` doesn't stop that. So a worker that has run other tests draws other values than a rerun alone: of one test's 150 cases, 4 were the same.

## Done when
- [ ] In [`tests/conftest.py`](../../../../../../tests/conftest.py): before a process's first random-draw test, the pool is the constants of all the product's modules (`core`, `scene`, `exporters`, `analyzer`, `generators`, `ai`, `server`: 185 modules, about 5 s to load and read), and it stays that, whatever is loaded later. A process that runs no such test doesn't pay for it.
- [ ] `tests/test_same_draws.py`: the first 50 draws of a sample property are the same in a fresh process and in one that has loaded a script and a module with constants of its own. It fails without the change. If a new version of Hypothesis has no such function, the test says so in words.
- [ ] Every random-draw test (45 files) runs at the default profile, once with `-n 0` and once with `-n auto`, under the lock, and gives the same result both times. The commit body lists each that fails, with its printed example.
- [ ] Each of those failures is traced to its cause. One is known: a clover-shaped room at a corner of its bands leaves 0.1% of a pit's slot off its floor ([P-5-421](../../../../P-5-look-and-feel/OPEN.md#p-5-421)). It is fixed if the cause is one place in [`generators/outline.py`](../../../../../../generators/outline.py) and `python scripts/equiv.py check --fast` stays the same. Otherwise it is pinned as a strict expected failure in that file's own way (`PINS`, `KNOWN`), and your report says what a fix would take. The same goes for any other real fault.
- [ ] `python scripts/tier.py quick`.

## Pitfalls
- Every such test draws new values once, so a fault that was there all along may show. That is the point: don't cut the number of examples, narrow a strategy or widen a rule to be rid of it.
- The clover's case, on today's code: `draw_case(shape=_band_draws()[100], complex="grid", h=6.0, w_h=21.02087201109584, aspect=1.000993905290278, across=False, height_h=7.041777235344417, finish_t=0.7896013835920899, doors=[("N", 0.5514971426508025)], slots=[(2.706762444414136, 2.9064622634651327, 0.773545108917258, 0.3333333333333333)], seed=264)`. It breaks at 148 of 300 seeds.
- Loading [`server/app.py`](../../../../../../server/app.py) makes its output folder: that is expected.

## Result

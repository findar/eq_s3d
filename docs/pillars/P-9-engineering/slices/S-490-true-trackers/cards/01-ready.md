# 1 — The tool shows only what can start

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-490-Req-1](../requirements.md#s-490-req-1) and [S-490-Req-2](../requirements.md#s-490-req-2): `python scripts/task_status.py` says READY only of a task a worker can start with its card, and `--check` fails on what can't be true.

An entry may say, beside today's bullets:

| Bullet | Means |
|---|---|
| `Depends: 1, 3` | tasks of this slice, as today |
| `Depends: S-488/4` | task 4 of step 488's slice is done or dropped |
| `Depends: step 421` | every task of step 421's slice is done or dropped |
| `Waits: <words>` | it waits on something no tracker knows (another session's branch, the owner's word) |
| `Held: allowed <words>` | the lead lets this task into a held file |
| `Where: MAIN checkout` | it is the lead's |

The three `Depends` forms may be mixed, separated by commas. `—` is none.

## Done when
- [ ] Each open agent task prints one state, the first that applies: `in progress`; `blocked on <what>` (a `Depends` not met, each named as written); `waits: <words>`; `held: <path>` (its `Owns` overlaps the held list, and it has no `Held: allowed`); `for the lead` (`Where: MAIN checkout`); else `READY`. "Agent tasks that can run now" counts only READY.
- [ ] The held list is the paths in backticks between "Held now" and the end of that sentence in [`AGENTS.md`](../../../../../../AGENTS.md) ("The re-architecture"). A folder there holds everything under it. No such sentence: nothing is held.
- [ ] `Owns` is read past backticks and anything in brackets, so `` `generators/mesh/rooms.py` (`add_outline_room` only) `` is that path.
- [ ] `--ready` prints one line for each READY task over every slice, the most important first: by the slice's `Serves: Priority <n>` (in its `requirements.md`; none counts last), then by step. Each line has the priority, the slice, the task's number, title and size, and the other READY tasks its `Owns` overlaps.
- [ ] `--check` also reports, for slices with an open task only: a `Depends` that isn't one of the three forms, or names a task, slice or step that doesn't exist. And over the trackers: an item row in the root `OPEN.md` or a pillar's `OPEN.md` whose status starts "in flight" but names no step, or only steps with no open task (a step with no slice counts as one); a bullet of `ROADMAP.md`'s "In flight" whose linked slices have no open task. Each problem names the file, the line and the item.
- [ ] Tests in `tests/test_flow_scripts.py`, on a small tree of docs made in `tmp_path`: each state, each `Depends` form, `--ready`'s order, and each new problem. They read no real tracker, and take under 5 s together. The one test of the real tables, `test_repo_tables_are_current`, is left as it is: the rows are cleaned in [task 2](02-settle.md).
- [ ] The module's docstring describes the bullets and states. `python scripts/task_status.py`, `--ready` and `--check` run on the real docs in under 5 s each; the commit body gives the READY list and the number of new problems of each kind.
- [ ] `roadmap_slices.py` and `open_summary.py` import this module: `python scripts/roadmap_slices.py --check` and `python scripts/open_summary.py --check` still pass, and the only derived statuses that change are ones an entry's new bullets explain; the commit body names them.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- `task_status.py --check` exits 1 today for problems in S-419 and S-421, which are another session's. Expect them, and the new ones, until task 2.
- `scripts/roadmap_slices.py` derives "in flight" and "waiting on the user's look" from the same tasks. A task for the lead still counts as open there.
- Don't edit any tracker or another slice's `tasks.md`: if an entry of a live slice needs a new bullet, list it in your report and the lead adds it.
- There are 480 slices: read each `tasks.md` once.

## Result

✔ e6f65a8c · quick 6191 passed; no gate or full run (no build changes)

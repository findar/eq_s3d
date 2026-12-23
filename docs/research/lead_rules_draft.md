# Draft: rules for the lead, and a handoff file

**A draft for the owner to review. Nothing here is in force.** It has three parts: a section to
add to [`AGENTS.md`](../../AGENTS.md), the format of a new handoff file, and three small script
changes the rules lean on. Written 2026-12-22.

Serves: Priority 0; G-5 (the plan's work is run by a lead and its workers).

## The problem

The lead is the agent that opens slices, starts workers, merges and closes. Three things go
wrong when its own judgement is all that guides it:

- **It may not pick the most important work.** `python scripts/task_status.py` lists slices by
  pillar, not by priority, and [`GOALS.md`](../../GOALS.md) is prose that falls behind the
  owner's decisions. On 2026-12-22 it lagged two of them.
- **It may overload the machine.** Only gate, full and sweep runs take the heavy-run lock. The
  quick tier needs about 6.7 GB and is not locked:
  [step 469](../pillars/P-9-engineering/slices/S-469-theme-brief/archive.md) records memory
  errors from three quick tiers at once, and step 472's quick tier took 805 s against 580 s
  alone with the machine at 88% CPU.
- **Its context fills up.** A lead that also researches, writes and tests reads far more than
  it needs to decide what is next. Once its history is summarised, it works from a summary of
  its own state.

## Part 1: a section for `AGENTS.md`

To go after "What to work on". The text between the lines is the draft.

---

## The lead

The lead is the one session that opens slices, starts workers, merges their branches and closes
slices, from the MAIN checkout. Every other session is a worker.

- **The lead does no task work.** It doesn't research, write code, or run a task's tests. A task
  of any size goes to a worker in a worktree. The lead's own work is: read the queue, open
  cards, start workers, merge, write integration state, run the batch.
- **The lead reads Results, not work.** From a worker it reads the card's Result line, the
  commit messages and the integration note. It opens a diff only for a merge conflict or a
  failed check.
- **Start of a session, in this order:** read `HANDOFF.md`; run
  `python scripts/goal_check.py`; run `python scripts/task_status.py --queue`. Nothing else is
  read before the first decision.
- **What is next is the queue's top row.** `--queue` lists ready agent tasks by the priority
  their slice serves, highest first. The lead takes from the top. If it wants to take a lower
  row, it writes why in the handoff file first.
- **Close before opening.** At most three slices with open agent tasks at once. A slice that
  waits only on the owner doesn't count. A merged slice whose close waits on a batch does.
- **At most three workers at once,** and at most two of them testing. Every test run takes a
  lock: `python scripts/heavy.py run --quick -- ...` for the quick tier (two may hold it),
  `python scripts/heavy.py run -- ...` for gate, full and sweeps (one may hold it, and no quick
  run starts while it does).
- **One batch a day.** The gate and full runs go once over everything merged since the last
  batch, when the owner is away from the machine. The lead doesn't start a batch for one
  merge unless nothing else is ready.
- **End a session on a boundary:** after a batch, after a phase step closes, or when its
  history is first summarised, whichever comes first. Before it ends it rewrites
  `HANDOFF.md` whole. A new lead session starts from that file, not from
  the old session.
- **An owner decision goes into a file the same day.** One that changes priorities is the
  owner's to put in [`GOALS.md`](../../GOALS.md); the lead lists it in the handoff file under
  "For the owner" until it is there.

---

## Part 2: the handoff file

`HANDOFF.md` in the repository root. It is integration state: only the lead writes it, from the
MAIN checkout. It is rewritten whole each time, never added to, and stays under about 60 lines.
History is in git.

The sections are fixed, so a new lead finds the same thing in the same place:

| Section | Holds |
|---|---|
| Written | the date, master's hash, and the last batch's hash and result |
| In flight | each slice with open agent tasks: its step, its worker's branch, what it waits on |
| Next | the three rows the lead would take next from the queue, and why if not the top three |
| Waiting on the owner | decisions and looks, each with a link; a count of looks, not a copy of the look list |
| For the owner | owner decisions not yet in `GOALS.md`; anything the lead was unsure of |
| Do not | things a fresh lead would get wrong: a slice another session owns, a file held, a run to avoid |

An example, from the state of 2026-12-22 as far as this draft's author knows it (the in-flight
rows of other sessions are theirs to fill in):

```markdown
# Handoff

## Written
2026-12-22, master `2909223e`. Last batch: over `b9c1ccfe`, gate 887 passed, full 8253 passed
(5 failed under memory pressure and pass alone).

## In flight
| Step | State | Waits on |
|---|---|---|
| 471 passage parts (phase 5 step 4) | workers on `agent/s471ends`, `agent/s471stair` | their merges |
| 472 brief layouts (phase 4d) | merged `57ea0e3f` | the next batch, then its close |

## Next
1. The batch over `57ea0e3f` and step 471's merges.
2. Close step 472.
3. Phase 4d step 2 once phase 5 stops after its step 4.

## Waiting on the owner
- Looks: see `docs/acceptance/LOOKS.md` (count from `task_status.py`).

## For the owner
- `GOALS.md` says phase 4d has steps 2 to 8; the proposal's first four steps now follow step 8.
- `GOALS.md` "Not wanted" says "AI-made textures"; packs from an outside art tool are wanted.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Start a quick tier while two others run.
```

## Part 3: three script changes

Each is small. None is written yet.

| Change | What it does | Size |
|---|---|---|
| `python scripts/task_status.py --queue` | reads each open slice's `Serves:` line and prints ready agent tasks by priority, then by step; slices that wait only on the owner are a count at the end | one file |
| `python scripts/heavy.py run --quick -- ...` | a second lock that two runs may hold at once; a gate or full run waits for both to end, and no quick run starts while it holds | one file |
| `python scripts/goal_check.py` at session start | no change to the script; the rule above moves it from weekly to every lead session | none |

## What this doesn't do

- **It doesn't shrink the always-on context.** `AGENTS.md` and `docs/LESSONS.md` are about
  48 KB together and load into every agent. Lessons that matter to one area (file formats, the
  web viewer) could move to that area's cards. That is a separate change.
- **It doesn't make the lead a program.** A script that starts workers from the queue would
  remove the lead's judgement altogether; these rules keep a session in that seat.
- **The numbers are a first guess.** Three slices, three workers and two quick runs come from
  32 GB of memory and 12 cores; change them after a week of use.

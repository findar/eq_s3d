# eq_s3d — rules for agents

Always-on context for any coding agent working in this repo, whatever the tool. Read it with
[`docs/LESSONS.md`](docs/LESSONS.md), the hard-won technical gotchas. The system itself is in
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md); doc house rules are in [`docs/STYLE.md`](docs/STYLE.md).

## What this is

A Python tool that procedurally generates game levels as a neutral scene, driven by controls
and viewable in a browser. The scene is exported for the EverQuest **RoF2 client** and, under
[the re-architecture](#the-re-architecture), as glTF for game engines. The output is a starting
point for a human authoring pass, not a finished zone.

## North-star intent (from the user; don't drift from these)

- **Indistinguishable from a hand-crafted zone.** Favour *natural* geometry (caves, hills,
  earthen walls, pillars, stalactites) over clean architecture.
- **Classic–PoP era is the default look.** That era ships as `.s3d`/WLD; GoD+ ships as `.eqg`.
  We read both for analysis; we currently *write* EQG.
- **Navigable.** Floors must be walkable: gentle undulation is fine, pits and slippery bowls are
  not. Verified by walkability tests; don't regress them.
- **No manual modelling.** Everything is parameter-driven. Building from a text prompt is no
  longer wanted; the prompt layer is removed in the re-architecture's phase 4.
- **No API, no key, no network.** Procedural textures and controls need none. The optional AI
  and LLM drop-ins go with the prompt layer.
- **Randomness is a feature.** Same inputs should not give the same output (fresh seed per
  generate unless pinned).
- **Generation under ~5 minutes is acceptable.** That relaxes the budget, but keep the
  interactive web loop snappy where you can.
- **Layouts are suggestions.** Pacing and gating are advisory metadata for a manual finishing
  pass; they must not alter geometry or collision.

## Where things are

Code:

- `core/`: binary I/O (`pfs.py`, `ter.py`, `zon.py`, `wld.py`)
- `scene/`: the neutral scene a build makes; `exporters/`: `eq/` writes the `.eqg` from it, `gltf/`
  the browser preview, the sidecar and the glTF for game engines
- `analyzer/`: style metrics; `inspect.py`, `style_builder.py`, the walk gate (`traverse.py`)
- `generators/`: `zone_spec.py` (the IR), `geometry.py` (box backend), `layout.py`, `builder.py`
  (orchestrator), `pipeline.py`, `mapview.py`, `field/`, `wilderness/`, `textures/`, and more
  ([`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) has the full module map)
- `ai/`: `schema.py` (the plan), `expand.py` (plan to ZoneSpec), `edits.py` (the edit ops)
- `godot/`: a small Godot project to walk a zone exported with `--gltf`
- `server/`: FastAPI backend (`app.py`); `web/`: the TypeScript Three.js app (`src/`)
- `styles/`, `rules/`: measured style profiles and rule data; `tests/`: pytest; `scripts/`: tools

Docs:

| Path | Holds |
|---|---|
| [`GOALS.md`](GOALS.md) | the north-star goals and the current priorities, set by the owner; every new piece of work names what it serves here |
| [`ROADMAP.md`](ROADMAP.md) | one page: in flight, next, every slice and its status, the Done table |
| [`OPEN.md`](OPEN.md) | every open item, rolled up from the pillars |
| [`SOMEDAY.md`](SOMEDAY.md) | items kept for later that serve no current priority (`parked (someday)`) |
| [`docs/pillars/`](docs/pillars/README.md) | the nine pillars; each has `PLAN.md`, `DESIGN.md` (living), `DECISIONS.md`, `OPEN.md` |
| `docs/pillars/<P-n>-<name>/slices/S-<step>-<name>/` | one slice: a roadmap step's spec (`requirements.md`, `design.md`, `tasks.md`, `cards/`, `archive.md`) |
| [`docs/umbrella/`](docs/umbrella/requirements.md) | the umbrella spec: product requirements (`ZG-Req-<n>`) and the original design |
| [`docs/acceptance/`](docs/acceptance/README.md) | the manual 3D checklists: a shared one, then one file per slice |
| [`docs/LESSONS.md`](docs/LESSONS.md) | technical gotchas and settled design calls |
| `docs/pillars/P-9-engineering/history/` | the legacy `tasks/` board, the dormant Kiro agent prompts, the old roadmap |

## Architecture conventions

- The **ZoneSpec** (`generators/zone_spec.py`) is the IR everything flows through: plan →
  ZoneSpec → geometry/textures/placement → `.eqg` + `.glb`.
- Geometry backends are selected by zone type in `builder.py`: box (dungeon, city) and
  heightfield terrain (wilderness). All consume the same layout output unchanged; keep it that way.
- **Z is up** (EverQuest convention). Three.js defaults to Y-up; the web camera is configured
  for Z-up on purpose.
- Advisory data (pacing roles, gates) rides in the `.zone.json` sidecar, never in the binary.
- **The texture sheet stays whole** (the user, Dec 19, 2026: commissioned art must fit).
  [`styles/texture_sheet.json`](styles/texture_sheet.json) names every kind of texture a build
  draws (a slot: its layout, how it repeats, what it must match) and holds the layout numbers
  the generator reads. A new kind of texture part (a stair's trim, a decoration's sheet, a new
  recipe family) adds its slot there in the same change, and any new layout number goes in
  the sheet, not in code; [`tests/test_texture_sheet.py`](tests/test_texture_sheet.py) fails
  until it does. `python scripts/texture_brief.py --theme <theme>` writes the artist's brief.

## What to work on

[`GOALS.md`](GOALS.md) decides what gets worked on; the owner sets it and agents don't edit it.

- **Name what the work serves.** Every new slice's `requirements.md` header has a line
  `Serves: Priority <n>; G-<k>` naming one priority and the goals it moves, from
  [`GOALS.md`](GOALS.md). A small change (below) carries the same as a `Serves:` trailer in its
  commit. "Keep working" or "never stop" is not a reason on its own.
- **"Keep working" means the priority list.** Work the ready tasks of open slices that serve a
  priority, then open new work for the highest priority with work left. When nothing left
  serves a listed priority, stop and report what you would do next, for the owner to pick.
  Never open a slice from an open item only because it is ready.
- **Follow-ups are opt-in.** A slice's archive files a "Follow-up" only for a bug a player or the
  owner would see, or for something that blocks or serves a priority in
  [`GOALS.md`](GOALS.md). Everything else (an edge case, "not looked at in 3D", a measure slightly
  off stock) goes under the archive's "Notes", which is not rolled up anywhere. Aim for under
  one filed item per slice.
- **Park at filing time.** A follow-up that is worth keeping but is tuning toward stock bands, a
  speed pass with the same output, a wording tweak, or a follow-up of an earlier follow-up is
  filed with the status `parked (low value)`, never `open`.
- **Small changes need no slice.** A change to one or two files that serves a priority is one
  commit: say what changed and why in the message body, and add a `Serves:` trailer. No
  `requirements.md`, cards or archive. Anything bigger is a slice as below.
- **Someday.** Items that serve no current priority are `parked (someday)` and listed in
  [`SOMEDAY.md`](SOMEDAY.md), not in the root `OPEN.md`'s item list. They come back to `open`
  only when the owner's priorities change to cover them.
- **Weekly goal check.** Once a week (the first session of a week), run
  `python scripts/goal_check.py` and put its table in your report to the owner: the work opened
  in the last 7 days by what it serves. If more than half went to Priority 4 or named nothing,
  stop opening new work and ask the owner.

## The lead

The lead is the one session that opens slices, starts workers, merges their branches and closes
slices, from the MAIN checkout. Every other session is a worker.

- **The lead does no task work.** It doesn't research, write code, or run a task's tests. A task
  of any size goes to a worker in a worktree. The lead's own work is: read the queue, open
  cards, start workers, merge, write integration state, run the batch.
- **The lead reads Results, not work.** From a worker it reads the card's Result line, the
  commit messages and the integration note. It opens a diff only for a merge conflict or a
  failed check.
- **Start of a session, in this order:** read [`HANDOFF.md`](HANDOFF.md); run
  `python scripts/goal_check.py`; run `python scripts/task_status.py`. Nothing else is read
  before the first decision.
- **What is next goes by priority.** `python scripts/task_status.py --ready` lists the agent tasks a
  worker can start now, the slice that serves the highest priority in [`GOALS.md`](GOALS.md) first,
  then the lowest step. The lead takes them in that order; if it takes another, it writes why in
  the handoff file first.
- **Close before opening.** At most three slices with open agent tasks at once. A slice that
  waits only on the owner doesn't count. A merged slice whose close waits on a batch does.
- **At most three workers at once,** and at most two of them testing. One quick tier runs at a
  time, and none beside a gate, full or sweep run: `python scripts/heavy.py run -- ...` sees to it
  ("Tests").
- **One batch a day.** The gate and full runs go once over everything merged since the last
  batch, when the owner is away from the machine. The lead doesn't start a batch for one
  merge unless nothing else is ready.
- **End a session on a boundary:** after a batch, after a phase step closes, or when its
  history is first summarised, whichever comes first. Before it ends it rewrites
  [`HANDOFF.md`](HANDOFF.md) whole. A new lead session starts from that file, not from the old
  session.
- **An owner decision goes into a file the same day.** One that changes priorities is the
  owner's to put in [`GOALS.md`](GOALS.md); the lead lists it in the handoff file under
  "For the owner" until it is there.

[`HANDOFF.md`](HANDOFF.md) is integration state: only the lead writes it, from the MAIN
checkout. It is rewritten whole each time, never added to, and stays under about 60 lines; its
history is in git. Its sections are fixed: Written (the date, master's hash, the last batch),
In flight, Next, Waiting on the owner, For the owner, Do not.

## The re-architecture

[`docs/REARCHITECTURE.md`](docs/REARCHITECTURE.md) is the plan for turning the generator into a
library with a neutral output. It governs all work on the files it holds. Read the phase you
are working in before you start; a worker reads its card, and the plan only when the card
points there.

- **Held files.** While a phase is splitting or re-wiring a file, only that phase's tasks edit
  it. Held now, by phase 5, at its step 5 (the lead updates this line in the integration step): `generators/geometry.py`,
  `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` (with `generators/mesh/passage/`), `generators/shapes/`. If your task
  needs a held file and is not part of that phase, stop and say so.
- **Two kinds of commit** in plan work. A `Move:` commit relocates or re-wires code and
  changes no build. A `Behaviour:` commit changes output on purpose, re-records the corpus and
  says which builds changed and why. No commit is both. If a move can't keep the bytes, stop
  and split it: the behaviour change first, in the old place, then the move.
- **Before every `Move:` commit** run `python scripts/equiv.py check --fast`. It must pass
  with no re-record.
- **Never re-record to make a check pass.** A corpus difference in a move is a bug in the
  move. `scripts/check_commits.py` (also phase 1) rejects a change under
  `tests/fixtures/equiv/` in a commit not marked `Behaviour:`, and a `Move:` that changes the
  checks it is judged by; the push run and the lead run it over every merged range.
- **Names stay importable during a split.** The old module re-exports what moved until the
  phase's last commit.
- **One merge per step.** Each numbered step of a phase lands as one merge commit, so it can
  be reverted alone.
- **The lead opens slices one phase at a time,** after reading the earlier phases' archives.
  Cards are checked against the current code, not copied from the plan. "Keep working" picks
  up plan work only from cards the lead has opened.
- **Stop and report** when a move can't keep the bytes after one split, a phase reaches twice
  the merges its slice expected, the build-time guard trips, or the client proof fails.
- **A fresh session checks each phase's close:** it runs the full corpus and the commit check
  itself against the phase's "Done when", and does not take the worker's report as proof.

## Working a task

- Find work with `python scripts/task_status.py`: it lists every slice, the ready tasks, and
  which can run side by side (disjoint `Owns`). Pick only slices that serve a priority in
  [`GOALS.md`](GOALS.md) ("What to work on"). `python scripts/task_status.py --check` checks
  the docs agree (see "Closing a slice").
- **Pointing at a task runs it.** When the user points you at a slice's `tasks.md` task (or
  names one), that is an instruction to **run that task**, not merely to read or summarise it:
  read the task and its card, verify them against the current code (the repo can advance past
  the docs; it has before), then work toward the card's "Done when", committing as you go. The
  card is the single source of truth for *what* to do; this file supplies the *how*. No
  kickoff prompt is needed.
- **Work top down: the graph, then rooms, then decor** ([working order](docs/pillars/README.md#working-order)).
  The lead opens the next step from the highest layer with open work. A failed look files an item;
  it doesn't jump the queue, and decor items stay parked while a coarser layer can still change them.
- Read the slice's `requirements.md` and `design.md` before working.
- Mark a task done only when its "Done when" passes.

### Validation never blocks other work

Validation is asynchronous: work never stops for it, and the user validates whenever they like
while other work runs.

- **Note it and move on.** When a task needs the user's validation (a `Type: human` task, a look
  in 3D or the browser, a sign-off), record it as waiting on the user: in the task's index entry
  (its `Type: human` task in the slice's `tasks.md`) and in the [`OPEN.md`](OPEN.md) "Waiting on
  the user" table (the row goes in through the integration step, like all integration state;
  name it in your integration note). Then go on with the next task that doesn't depend on it.
- **No waiting.** Never stop or idle waiting for a validation while unblocked work remains.
- **Validate any time.** The user can validate at any point while other work runs, on the
  GitHub Pages site (<https://findar.github.io/eq_s3d/>), which deploys every code push to
  master; look links point there. Only a look that needs the lead's machine (stock models, AI
  textures, a script's `output/` files) links the lead's server, kept on current master.
- **Act on the answer.** When the user answers, tick the human task (its card's Result: `✔ passed
  <date>`) and unblock whatever depended on it. A failed validation becomes a fix task or an open
  item that states the problem.
- **Record the problem and the approach, never the prompt.** A decision or opinion that drives
  work (a slice's reason, an archive Decision, an open item, a look's Result) is written in our
  own words as what is wrong and what we do about it. Don't quote the user's message or cite it
  as "the user, <date>: ...". Old archives keep their quotes as history.
- **One running look list.** Every look waiting on the user is a section of one file,
  [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md), not a file per step. A slice's
  acceptance task adds its sections there. Prune it constantly: a section goes once its look
  passes, or once other work has replaced or superseded it (a later step that redoes the same
  thing, or a failure turned into an open item or a fix task with its own look).
- **Keep a list.** Validations awaiting the user are kept as a short list, so the user can see
  what's waiting: the `OPEN.md` "Waiting on the user" table, and `python scripts/task_status.py`,
  which lists ready human tasks as "waiting on the user", apart from the agent tasks that can
  run now.
- **Ask the user to look only at look and feel, or at what you're unsure of.** A fact the rules or a test already prove (a count, a link, a label, a
  flag, a walk) gets no look: it gets a test, named in the card. A slice gets a `Type: human`
  look only for how something reads (shape, texture, light, does it look hand-made), or for a
  question no test can answer (the RoF2 client's behaviour, a design choice). Each look test
  names what it is for in those terms.
- **Structural tests passing is not done: eyeball it in 3D.** Note when something was NOT
  verified in the live 3D viewer, so the user knows to look.
- After a **major change** (geometry backend, layout, pacing or gating, textures, viewer), walk
  the [shared acceptance checklist](docs/acceptance/README.md#shared-checklist) and the
  slice's sections of the running look list.
- Prefer fixing a root cause over loosening a test. When a walkability or solvability test
  fails, that's usually a real geometry or graph bug.
- **Don't add tests unless they're warranted** by the change (regressions, new features). The
  user doesn't want test-for-test's-sake.
- Never start long-running processes (servers, watchers) with a blocking shell call; they hang.

## Slices and cards

Every slice is in **card format**:

- **`tasks.md` is an index only.** One checkbox per task, plus metadata bullets: `Card`, `Type`
  (agent | human), `Size` (S at most 2 files, M at most 5, L means split it), `Depends` (task
  numbers; `S-<step>/<n>` for another slice's task, `step <n>` for a whole step), `Owns` (the files
  and folders the task may edit), and, only where they apply, `Waits: <what>` (something no task
  names: the owner's word, another session's close), `Held: allowed <why>` (the lead lets this task
  edit a held file) and `Where: MAIN checkout` (the lead's own). The tool shows a task as READY only
  when none of these stops a worker. The checkbox is the ONLY status:
  `[ ]` open, `[-]` in progress, `[x]` done, `[~]` dropped. `[~]` is for a task later work
  replaced or the owner no longer wants; its card's Result says which. On a human task an agent
  sets it only on the owner's decision, and never uses it for a look that is still wanted.
- **The card is what to do:** Goal, "Done when" (each item names the exact command that proves
  it), Pitfalls (link to [`docs/LESSONS.md`](docs/LESSONS.md); don't restate it), and a one-line
  **Result** that the worker fills in (`✔ <hash> · <N> passed`). Nothing else gets written back
  into the card or the index: no logs, no timings, no rationale essays.
- **Evidence goes in git.** Every commit for a task carries the trailer `Task: <slice>/<n>` on
  its own line in the message body, where `<slice>` is the slice folder name (for example
  `Task: S-36-cliffs/2`). Slices opened before the move to `docs/pillars/` keep the spec name
  their trailers already use (`Task: zone-generator-wilderness/2`, `Task: project-docs/3`);
  `task_status.py` accepts either name. Measurements, decisions and seed lists go in the commit
  message body. A decision later tasks depend on ALSO goes in the slice's `archive.md` "Decisions" list,
  in one or two lines.
- **Integration notes are generated:** `python scripts/task_status.py <slice> --note <range>`
  lists the trailed commits and a Done-row skeleton. Don't write a "write the integration note" task.
- **Human gates are their own tasks** (`Type: human`), never subtasks of agent work. Agents
  never tick them; an agent task that needs a sign-off lists it in `Depends`.
- **Looks follow one format**
  ([`docs/acceptance/README.md`](docs/acceptance/README.md#how-to-write-an-acceptance-file)):
  a step-named section in the running look list, plain words at a 5th-grade level, one numbered
  test per look with what it's for, a `- [Link to test](...)` bullet and yes/no checks, every
  reference linked, and the measurements in a collapsed Reference block.
- **Stay inside your task's `Owns`.** If you need another file, stop and say so; don't widen the
  task silently.
- **Finished work goes to the slice's `archive.md`:** a "What landed" table, the key
  "Decisions", the "Follow-ups" that pass the opt-in rule ("What to work on"), and any "Notes".
  The full old log stays in git history.
- Specs written before the card format (M0, M1 and some early steps) are closed history; they
  keep their old free-form `tasks.md`.

**Opening a new slice** (the lead, in the MAIN checkout): pick the pillar whose outcome it
mostly moves, create `docs/pillars/<P-n>-<name>/slices/S-<step>-<name>/` with `requirements.md`
(requirement IDs `S-<step>-Req-<k>`, citing the pillar's `P-<n>-Req-<k>`: see
[`docs/STYLE.md`](docs/STYLE.md); its header carries the `Serves:` line), `design.md` if it
needs one, `tasks.md`, `cards/` and an `archive.md` with empty "What landed", "Decisions",
"Follow-ups" and "Notes"; add its row to the pillar `PLAN.md` "Slices" table, and run
`python scripts/roadmap_slices.py --write` for the [`ROADMAP.md`](ROADMAP.md) "Slices" table.
Never create a spec under a tool's folder.

## Trackers: single writer, unconditional

While working a task you update ONLY that task's own entries: the checkbox in its slice's
`tasks.md`, its card's Result, and its slice's `archive.md` "Decisions" and "Follow-ups". You
do NOT edit the **integration state**: [`ROADMAP.md`](ROADMAP.md), [`README.md`](README.md),
[`OPEN.md`](OPEN.md), [`HANDOFF.md`](HANDOFF.md), and the pillar `PLAN.md`, `DESIGN.md` and `OPEN.md` files. Those are
written once per landed branch by a single explicit integration step run from the MAIN
checkout (opening and closing a slice are integration steps). Only a task whose `Owns` names
one of them may edit it.

This is unconditional ON PURPOSE. A working agent usually cannot tell whether other agents are
running right now, so a rule that only applied "when parallel" would eventually guess wrong and
clobber `ROADMAP.md` at merge time. One rule erases that whole class of conflict. When you
finish, surface a short **integration note** (the Done-table row, the slice status, the commit
hash and count; `task_status.py --note` prints the skeleton) so whoever integrates applies it
in that one serialised step.

## Closing a slice

A slice closes, in the integration step, only when:

1. every agent task is ticked with its Result, and every human gate is ticked by the user
   (or dropped, `[~]`);
2. its pillar's `DESIGN.md` describes the behaviour the slice added (DESIGN is living: it says
   how the system works now);
3. every item in its `archive.md` "Follow-ups" is in its pillar's `OPEN.md` and the root
   [`OPEN.md`](OPEN.md), with an ID (`P-<n>-<k>`);
4. its "What landed" is written, its row in the pillar `PLAN.md` says done, the Done table has
   its row, and `python scripts/roadmap_slices.py --write` and
   `python scripts/open_summary.py --write` have refreshed the generated tables (the
   [`ROADMAP.md`](ROADMAP.md) "Slices" table and the [`OPEN.md`](OPEN.md) "Summary"); don't
   edit those two by hand;
5. a full run with no failure covers it, named by its commit. A failure that passes alone is still a failure:
   it is explained and mended, not run again until it goes away;
6. `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`,
   `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.

## Tests

Run the suite before claiming done, in tiers. One command runs a tier whole: it takes the machine's lock,
runs everything but the `timed` tests side by side and then those alone, and leaves a line with its commit in
the log (`python scripts/tier.py log`). Set `EQ_PATH`. Sizes measured 2026-12-30 at 9 workers:

- **Quick, on every edit:** `python scripts/tier.py quick` (~1000 s with nothing beside it, 7246 tests).
- **Full:** GitHub runs it every night, in 8 parts, and on a pushed tag `batch-*`. Here it is
  `python scripts/tier.py full` (~6750 s, 9740 tests, ~13 GB), for the tests that need an EverQuest install.
- **Gate, after geometry, layout or gate changes:** `python scripts/tier.py gate` (~1230 s, 899 tests);
  the same sweeps also run in full.
- **A `timed` test reads a clock** and means something only alone, so run `-m timed` with `-n 0`.
- **Leave the user a fifth of the CPU.** A heavy run that takes the whole machine makes the
  user's looks unreliable, so tests leave at least 20% of the CPU free. `-n auto` takes 80%
  of the cores (9 of 12, `pytest_xdist_auto_num_workers` in
  [`tests/conftest.py`](tests/conftest.py)), and every test process and `heavy.py` run sits at
  below-normal priority. Don't pass a bigger `-n`. To find what a run spends, set
  `EQ_S3D_BUILD_LOG` (below): its report counts builds and plan draws made more than once.
- `--hypothesis-profile thorough` only where a card asks for it.
- **Wrap every sweep and any other heavy run in the machine's lock:**
  `python scripts/heavy.py run -- <command>` (`tier.py` takes it itself). Its lock is in the main checkout's `.git`, one for the machine. Runs
  get the machine in the order they asked (`python scripts/heavy.py status` says who has it and
  who waits, `python scripts/heavy.py log` what ran).
- **A run of at most four processes is small:** `python scripts/heavy.py run --small -- <command>`.
  Two small runs share the machine; any other run has it alone. A small pytest run gives `-n 4` or
  less, because `pytest.ini` adds `-n auto`. One or two test files with `-n 0` need no lock.
- Build the frontend when web files change: `cd web; npx vite build`.
- **Reuse a shared build.** A new test that needs a built zone takes one that already exists when
  it fits: a module or session fixture in its own file, or `shared_results` in
  [`tests/conftest.py`](tests/conftest.py) (`gated_attempts` for sweeps) for a zone other files
  build too. Keep the test's own seed and assertions; a test that changes a build takes a copy.
  A card that adds a build of its own says why none fits. A sweep that several tests read
  (a 40-seed `plan_to_spec` draw is one) goes through `shared_results` too: a module fixture,
  `lru_cache` or module dict is per worker, so each test that lands on another worker draws
  it again (two such files cost 7 of a full run's 82 minutes). To count the repeats, set
  `EQ_S3D_BUILD_LOG=<folder>` for a run, then `python scripts/build_log_report.py <folder>`.

### Batched gate and full runs (parallel steps)

A full run needs ~13 GB of the machine's 32 GB, and two at once fail with `MemoryError`. To save
time, several finished branches are merged first and the gate and full suites run once over all
of them.

- **A branch worked in parallel stops at the quick tier** (plus any sweep or measurement its card
  names, under the lock). It does NOT run `-m gate` or the full suite itself; its card Result
  says `quick ✔ <N> passed; gate and full: lead batch`.
- **The full run is GitHub's.** It runs over master every night, and at once over any commit tagged
  `batch-<hash>`, on a branch too: a change of shape gets its run before it is merged. Its verdict is on the
  run's page. The lead merges the ready branches and pushes each merge at once.
- **The tests that need an EverQuest install skip there** (the verdict names them), and the exact corpus is a
  check of the home machine: `python scripts/equiv.py check` once a batch, and `python scripts/tier.py full`
  here when the owner is away. A failure is fixed forward on master.
- **A failure is bisected, not rerun whole:** take the failing test IDs, rerun only those with
  `-n 0` against subsets of the batch's branches (split in thirds or halves, built in a scratch
  worktree) until one branch or pair owns it, then fix it there (or take that branch back out).
  Rerun the full suite once more only when the batch changed.
- Bar raiser: nothing is closed until a full run over it has no failure.

## Commits and branches

- **Commit regularly**, one logical change per commit, and **push `master` periodically**
  (`git push origin master`) so local commits don't pile up unpushed. The remote
  (`github.com/findar/eq_s3d`) is purely BACKUP for a single-machine setup, so keeping `master`
  current there is the whole point: push after commits, not just once at the very end.
- **Don't push agent branches:** they're local-only, short-lived, and merged into `master` from
  the MAIN checkout (which is what gets pushed). Pushing branches adds no value on one machine.
- **Write the message to a file and `git commit -F` it**, then delete the file: heredocs fail in
  PowerShell. In a worktree, use your own file in your own worktree (`.commitmsg-<n>.txt`),
  never a shared one such as `.git/COMMIT_EDITMSG_TMP` ([`docs/LESSONS.md`](docs/LESSONS.md)).
- **A commit-message hook blocks the words "Vite" and "dev server"**: avoid them in commit
  messages (describe the frontend build without those literal words).

## Parallel agents (git worktrees)

Multiple agents can run at once, each in its **own git worktree on its own branch**, so they
never fight over the working directory. Worktrees share one `.git`; conflict avoidance comes
from branch-per-agent, module partitioning and merging often, NOT from worktrees alone.

- **Create a worktree with the helper, never by hand:**
  `./scripts/new-worktree.ps1 -Branch agent/<scope>`. It lands a ready checkout at
  `..\eq_s3d-worktrees\<scope>` (a sibling of the repo, forked from `master`) and bootstraps the
  gitignored files a fresh worktree lacks.
- **If you were spawned into a worktree, STAY in it.** Work only your branch and commit there;
  do NOT push the branch. Never `git checkout` or `switch` to another branch inside a worktree,
  never run two agents in the same directory, and don't rebase or merge another agent's
  in-flight branch unless told to.
- **Use absolute worktree paths for every edit**, including .NET and Python file calls: a
  relative path can resolve against the main checkout and leak an edit there
  ([`docs/LESSONS.md`](docs/LESSONS.md), "Worktree agents leak edits").
- **Partition by module**: `core/`, `generators/field/`, `generators/textures/`, `ai/`,
  `server/`, `web/` are the natural seams. Agents in different directories rarely collide.
- **Tracker files are handled** by the single-writer rule above. The remaining cross-branch
  hotspots are CODE: `generators/pipeline.py`, `main.py`, `requirements.txt`. Single-writer
  isn't an option for code, so partition the work so that only one agent owns each of these at
  a time, keep edits minimal, and merge often.
- **Gitignored state is not shared into a fresh worktree**; the script handles it: it copies
  `.env`, junctions `web/node_modules` from the main worktree (shared, so don't mutate web deps
  there: use `-IsolateNode` if your task changes `web/package.json`), and shares the global
  Python env unless you pass `-Venv`. If your task edits `requirements.txt`, recreate the
  worktree with `-Venv` so you don't change everyone's environment.
- **`output/` is per-worktree by design**: generate freely; your `.eqg`, `.glb` and `.png`
  artifacts won't clobber another agent's.
- **Heavy runs one at a time.** Worktrees share the machine: never run two full or gate suites
  at once (three at once ran out of memory). `scripts/heavy.py run` (see "Tests") enforces it;
  re-run failures from a run that overlapped one anyway alone.
- **Before merging a branch**, run `git status` in the main checkout; a stray edit there that
  the branch also makes is a leak (see [`docs/LESSONS.md`](docs/LESSONS.md)).
- **Tear down from the MAIN checkout** once a branch is merged, using
  `./scripts/remove-worktree.ps1 -Branch <scope> -DeleteBranch`. **Never** use a bare
  `git worktree remove` here: on Windows it follows the shared `web/node_modules` junction and
  deletes files inside the MAIN repo's `node_modules` (verified: it will gut the primary
  checkout). The remove script unlinks the junction first, then removes the worktree safely.
- **Keep `scripts/new-worktree.ps1` committed on `master`**: a worktree forked from `master`
  only inherits the tooling if it's tracked there.

## Local test environment

- The EQ install for analysis is `F:\everquest_rof2` (1057 `.eqg`, 1010 `.s3d`). Set
  `EQ_PATH=F:\everquest_rof2` for the tests.
- A local EQEmu server for in-client tests lives in `F:\emu\server`, with a separate test client
  in `F:\emu\rof2_client` ([`docs/GUIDE.md`](docs/GUIDE.md)). Never copy exports into
  `F:\everquest_rof2`. The user starts the server (Spire or `server_start.bat`); one started by
  an agent's shell dies when the command returns. The client-side facts it taught (ZON
  version 1, the `#loc` lift) are in [`docs/LESSONS.md`](docs/LESSONS.md).
- The shell is PowerShell: see [`docs/LESSONS.md`](docs/LESSONS.md), "Environment / tooling".

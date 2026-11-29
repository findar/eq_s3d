# Archive — project-docs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1, 7 | [`docs/ARCHITECTURE.md`](../../../../ARCHITECTURE.md), nine numbered pillars (PLAN, DESIGN, DECISIONS, OPEN), the root [`OPEN.md`](../../../../../OPEN.md), [`docs/STYLE.md`](../../../../STYLE.md) | `394c6b4`, `ea09662` |
| 3 | 39 closed step specs `git mv`'d to `docs/pillars/<P-n>/slices/S-<step>-<name>/`, the umbrella to `docs/umbrella/`, `tasks/` and the Kiro agents to P-9 `history/`; every link rewritten; [`scripts/check_links.py`](../../../../../scripts/check_links.py) | `94bca3b` |
| 4 | One-page [`ROADMAP.md`](../../../../../ROADMAP.md) (old one in P-9 `history/`); [`docs/acceptance/`](../../../../acceptance/README.md) per slice; [`AGENTS.md`](../../../../../AGENTS.md) and [`docs/LESSONS.md`](../../../../LESSONS.md) from the steering, `CLAUDE.md` a pointer; the close and open rules; the user's "validation never blocks other work" rule | `7d8dc6b`, `acaaf52`, `2a4b235` |
| 5 | [`scripts/task_status.py`](../../../../../scripts/task_status.py) reads slices under pillars, lists "waiting on the user", `--check`; [`scripts/heavy.py`](../../../../../scripts/heavy.py) heavy-run lock; `tests/test_task_status.py` | `9595549` |
| 6 | Master merged (step 36); project-docs moved here; `.kiro/` gone; PLAN, ROADMAP and OPEN reconciled with steps 32 to 36 | `e6f6938` and this tick |

## Decisions

1. **Pillars are the umbrella's outcome pillars P-A to P-G, plus P-H World and Engineering** (the lead,
   2026-11-27): outcome pillars say what the project is for; code areas get design docs under them. The
   user's review (task 2) can change the set.
2. **Pillars are numbered, and requirement IDs name their document** (the user, at the task 1
   review: "Can we use numbers instead of letters with the pillar, So P-1 instead of P-A", then "if a
   requirement is in a seperate requirement doc, we have a shorthand for the doc name and then
   reference the number from it"). Pillars are P-1 to P-9 (P-8 World, P-9 Engineering). A requirement
   is `<doc>-Req-<n>[.<criterion>]` at three levels: `ZG` (the umbrella), `P-<n>` (a pillar's
   `PLAN.md`), `S-<step>` (a slice). References go one level up only; the way down is a traceability
   table. Drafts with no parent get a proposed parent from ZG-Req-34 on, listed in the pillar README.
   Open items are `P-<n>-<k>`. Full rules: `docs/STYLE.md`.

3. **The repo leaves `.kiro/`** (the user, 2026-11-27: "another thing, i want to move away from the .kiro folder structure, so we should try and aim for an agnostic type"). Specs live under their pillar as slices,
   the always-on rules in a root `AGENTS.md`, lessons in `docs/LESSONS.md`; `CLAUDE.md` points at them.

4. **Slice folders and trailers** (the agent, task 3): a slice is `S-<step>-<name>`, the name the old
   spec name without `zone-generator-` (`S-M0-hygiene`, `S-1b-true-layout-artifacts`); a spec with
   no step drops that part (`S-followup`, `S-project-docs`). The umbrella is `docs/umbrella/`. Old
   trailers keep the old spec name; new slices trail their folder name; `task_status.py` reads both.
5. **The integration state is ROADMAP, README, OPEN and the pillar files** (task 4): slices open and
   close in the integration step; a slice closes only with DESIGN updated and follow-ups in OPEN.

## Follow-ups

- Traceability tables are kept by hand ([P-9-20](../../OPEN.md#p-9-20)).
- History prose in old slices still names old `.kiro/` paths in passing (what an M0 task moved, for
  example); links and live mentions are fixed, the prose is left as written (`docs/STYLE.md`, "History
  stays as written").

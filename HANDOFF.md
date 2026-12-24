# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2026-12-24, master `574ec7a2` (tag `rearch-phase-4d-done`). Last batch: over `54aec35e`, fast
corpus 38 of 38, gate 889 passed, full 8555 passed and 1 failed (the texture timing test,
P-9-46, now `open`: it fails under load and passes alone). The close's own full corpus: 47 of
47 the same. Since the batch: documents only.

## In flight
| Step | State | Waits on |
|---|---|---|
| Phase 4d (themes as data) | closed: steps 1 to 8, commit check clean over the phase (416 commits) | nothing |
| Phase 5 | paused at its step 5; it holds the five paths in `AGENTS.md` | the owner's word on what comes next (below) |
| Step 483, accepted packs on the site | tasks 1 to 6 and 8 done and merged; task 7 in progress: the smoke run's two pack checks are off by default, never run (`--pack-checks`) | Playwright to prove task 7; look 483.1; then its close |
| Step 482, tomb roof slabs | agent tasks done, colour merged | look TC.1, then its close |
| Step 487, ossuary walls and stone cornice | the art session's branch `agent/s487bones`, three `Behaviour:` commits being recorded | its hand-over; check each fixture diff; PLAN and ROADMAP rows at merge |

## Next
1. Step 487's hand-over: merge master in, read the three commits' re-records (tomb cases, the
   snapshot, pins, the brief fixture, the gallery, the texture sheet slot for the cornice),
   merge, batch, look. It adds `kind` 4 = wood to `docs/BRIEF_FORMAT.md`.
2. P-9-46: a small change to the timing test (measure alone or scale the budget), so a batch
   can be green.
3. The gap work the owner queued, by priority: rough walls with P-7-202 (Priority 1; it needs
   paths phase 5 holds, allowed in this gap), the jog trial P-5-350, the five themes' own
   materials P-5-407, the Kenney pack's removal, P-7-201.
4. Then phase 5 step 5, or the four steps `GOALS.md` names after phase 4d's step 8: ask first.
5. The painted pack's next update follows step 487 (the tomb's bone and trim pictures); read
   it before it goes out. `python scripts/pack_ledger.py packs/painted_all` says what is stale.

## Waiting on the owner
- Looks: [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md): TC.1 (tomb ceiling), 483.1
  (a painted zone on the site), 427.1, 427.3, 426.2 (the last three wait on held-file fixes
  or his local server). The review session brings them, with links.
- Not asked yet: may Playwright (with its Chromium) be installed in its own environment under
  `F:\Dev Projects\eq_s3d-scratch`, to prove step 483's smoke checks; which comes first after
  the gap work, phase 5 step 5 or the four added steps; whether a mine wall may step out as
  well as in (P-7-202); whether the colour grade gets its own work; whether P-3-1 and its
  kin close on his word that the export works in the client.
- Items for review go to the owner through a separate review session that asks in dialogs.

## For the owner
Decisions not yet in [`GOALS.md`](GOALS.md):
- The Kenney pack goes entirely, liquid looks included. Accepted packs become the default now
  that phase 4d has ended; a theme with no pack then: undecided.
- Rough walls are Priority 1 work in this gap: natural walls, lean in only, rooms and
  corridors, ceilings unchanged.
- Priority 3 says no new look-and-feel slice opens while 10 or more looks wait; 5 wait now.

## Do not
- Edit the painted-liquids slices (419, 421): another session owns them.
- Open `generators/room_layouts.py` for look fixes (P-5-351, S-426 task 5, S-427 task 6)
  outside a slice the lead opened for the gap: phase 5 holds it.
- Merge a branch from the art session without checking its fixture diff.
- Switch on the smoke run's pack checks before they have run once: a fault there stops the
  site deploying, and the owner's looks need every push deployed.
- Edit a waiting row in `OPEN.md` without running `python scripts/roadmap_slices.py --write`.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.

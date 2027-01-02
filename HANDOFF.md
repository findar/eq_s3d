# Handoff

Written by the lead, whole each time ([`AGENTS.md`](AGENTS.md), "The lead"). History is in git.

## Written
2027-01-02, on master after `a8a9bfb83`. Last batch: GitHub's whole run on `4ec9fe3c` (the seat), 9862 passed; its one failure was a
generated table, rebuilt in the merge.

Every part of [the first release](GOALS.md#first-release) has its proof ([table](ROADMAP.md#first-release)), but for
the walk of a level in the RoF2 client, which the owner set aside on 2026-12-31: what passes in the browser is trusted there.

## In flight
| Step | State | Left to do |
|---|---|---|
| [510](docs/pillars/P-2-traversable/slices/S-510-short-stairs/tasks.md), shorter stairs | built on `agent/stairs`; task 4 mends faults there, task 5 finds new seeds (`agent/stairseeds`) | task 6 records once after the seat lands; GitHub's whole run on the branch BEFORE the merge; then the look |
| [511](docs/pillars/P-1-web-app/slices/S-511-decoration-gallery/tasks.md), the decorations page | live | the owner's look (511.1, 511.2), then close |
| [509](docs/pillars/P-5-look-and-feel/slices/S-509-furnished-warren/tasks.md), a furnished warren | everything merged, the seat last (`a8a9bfb83`) | the owner's look at the seat (509.4), then close: DESIGN from the archive's decisions |
| Phase 5 of [the re-architecture](docs/REARCHITECTURE.md) | paused before its step 5; it holds the five paths in `AGENTS.md` | opens once the owner says the gap's work is over |
| [424](docs/pillars/P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md), liquids as rules and a liquid test zone | ready | task 1 |
| [54](docs/pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md) | its look waits on [P-7-201](docs/pillars/P-7-engaging/OPEN.md#p-7-201) | the fix |

## Next
The owner picked decorations on 2027-01-01; phase 5 step 5 follows.

1. **Decorations.** The art pipeline has 672 in seven sets (common kinds, warren, wizard's lair, mine, ice keep, sunken ruin,
   lava forge), none delivered here. Each theme needs its set in `SETS` (`generators/decor/catalogue.py`) and in
   `rules/decor/sets.toml`, and places for kinds our rules never ask for: the pipeline's `docs/PROPS_THEMES.md` lists them.
2. The 40 stock textures in `assets/textures/kenney-retro-fantasy/` go once cities and open country are painted.

How work is run: an agent that writes code runs on Sonnet or Haiku. A change of shape gets GitHub's whole run (a pushed
`batch-*` tag on the branch) before it is merged. A change to passages is swept over every body size. Commits carry no
Claude line. Updates go to Discord by [`docs/POSTING.md`](docs/POSTING.md), without asking.

## Waiting on the owner
Three looks: the chief's seat (509.4) and the decorations page (511.1, 511.2). Three levels are ready for the client in `output/client3`, steps in `LOAD.txt`.

## For the owner
[`GOALS.md`](GOALS.md) still calls decorations Priority 4, "Low"; step 509 serves the pick of 2027-01-01.
Version 0.1.0 is out (tag `v0.1.0`; a pushed `v*` tag makes the release from `docs/releases/<tag>.md`).

Nobody has opened a dungeon in the real client since its light was mended (step 504): that it is no longer dark there is read
from the client's own program, not seen.

## Do not
- Merge a branch from the art session without checking its fixture diff.
- Start any test run outside `scripts/heavy.py run`. Re-record the corpus in a `Move:`.
- Commit anything from `eq_s3d-scratch\leadcheck`: it holds the client's art.

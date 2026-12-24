# Tasks — S-486 The brief reads the theme files (roadmap step 486)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-486-brief-theme-files/<n>`.

Expected merges into master: 1, the step branch `agent/s486` (tasks 1 to 3); at 2 the phase stops and reports. The lead makes the step branch from master ([`design.md`](design.md#running-the-tasks)). Each task is one `Move:` commit on that branch; none re-records the corpus ([`design.md`](design.md#no-build-changes)). Tasks 1 and 2 share no file and neither depends on the other. Task 3 writes [`tests/fixtures/brief/tomb/`](../../../../../tests/fixtures/brief/tomb/brief.json), which [step 482](../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md) owns: it starts only when the art session's `Behaviour:` commit for the tomb ceiling's colour is on master and merged into the step branch. No look: [`requirements.md`](requirements.md#not-in-this-step). Task 4 closes the step and the phase.

## Tasks

- [ ] 1. The brief reads a theme's colours from its file
  - Card: [cards/01-read.md](cards/01-read.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `generators/theme_brief.py`, `docs/BRIEF_FORMAT.md`

- [ ] 2. Every look a room's roles can pick, and a look registered as a build does
  - Card: [cards/02-choices.md](cards/02-choices.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `generators/materials.py`, `tests/test_tag_materials.py`

- [ ] 3. The brief names every look, drawn or not
  - Card: [cards/03-every-look.md](cards/03-every-look.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: `generators/textures/brief.py`, `scripts/texture_brief.py`, `tests/fixtures/brief/tomb/`, `docs/BRIEF_FORMAT.md`

- [ ] 4. Close the step and phase 4d
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout

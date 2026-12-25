# Tasks — S-437 One look list (roadmap step 437)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-437-one-look-list/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. One running look list
  - Card: [cards/01-look-list.md](cards/01-look-list.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `docs/acceptance/` (LOOKS.md new; README.md; the per-step files and the triage file retired), every link to a retired file (cards, `tasks.md`, `OPEN.md` Waiting on the user), `scripts/task_status.py` and `scripts/check_links.py` only as they name acceptance files, the slice-open template's acceptance task wording

- [x] 2. Problem and approach, not quotes
  - Card: [cards/02-no-quotes.md](cards/02-no-quotes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `AGENTS.md`, `docs/STYLE.md`, `docs/LESSONS.md`, `docs/acceptance/README.md`, `OPEN.md`, each pillar's `OPEN.md`, `PLAN.md` and `DESIGN.md`, and in-flight slices' `requirements.md`, `archive.md` and cards

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: its section in docs/acceptance/LOOKS.md
  - Waits: the owner's word to drop the question; the list has been in use since 2026-12-15

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

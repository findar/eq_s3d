# Tasks — S-483 Accepted art packs, shown on the site (roadmap step 483)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-483-accepted-packs/<n>`.

No task changes a default build ([`design.md`](design.md), "What could change a default build"). Each branch stops at the quick tier, under `python scripts/heavy.py run`; the gate and full runs are the lead's batch.

Expected merges into master: 3. `agent/s483setting` (tasks 1 to 3), `agent/s483ledger` (task 4, beside it), then `agent/s483baseline` (tasks 5 to 8), forked once the first is merged.

## Tasks

- [x] 1. The setting in a build and on the command line
  - Card: [cards/01-setting.md](cards/01-setting.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/builder.py`, `main.py`, `tests/test_pack_setting.py`, `tests/test_hygiene.py`

- [x] 2. The request's field
  - Card: [cards/02-request.md](cards/02-request.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `server/app.py`, `tests/test_pack_request.py`, `tests/test_cli_controls.py`

- [x] 3. The page's control and the link key
  - Card: [cards/03-control.md](cards/03-control.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `web/index.html`, `web/src/main.ts`, `web/src/address.ts`, `web/src/api.ts`, `tests/test_pack_control.py`, `tests/test_hygiene.py`

- [x] 4. The staleness check
  - Card: [cards/04-ledger.md](cards/04-ledger.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/pack_ledger.py`, `tests/test_pack_ledger.py`, `packs/painted_all/SOURCE.md`, `docs/BRIEF_FORMAT.md`

- [x] 5. The baseline count and its route
  - Card: [cards/05-baseline-count.md](cards/05-baseline-count.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/pack_baseline.py`, `styles/pack_baseline.json`, `server/app.py`, `scripts/parts.toml`, `tests/test_pack_baseline.py`

- [x] 6. The baseline page
  - Card: [cards/06-baseline-page.md](cards/06-baseline-page.md)
  - Type: agent · Size: M · Depends: 3, 5
  - Owns: `web/baseline.html`, `web/src/baseline.ts`, `web/src/baseline.css`, `web/vite.config.ts`, `web/index.html`

- [x] 7. The site: the deploy's paths and the smoke run
  - Card: [cards/07-site.md](cards/07-site.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: `scripts/pages_smoke.py`, `.github/workflows/pages.yml`

- [x] 8. The look's section
  - Card: [cards/08-acceptance.md](cards/08-acceptance.md)
  - Type: agent · Size: S · Depends: 5, 7
  - Owns: `docs/acceptance/LOOKS.md`

- [x] 9. Look: a painted zone on the site
  - Card: [cards/09-look.md](cards/09-look.md)
  - Type: human · Size: S · Depends: 8
  - Owns: —

- [x] 11. Fix: a doorway's two sides step alike
  - Card: [cards/11-frame-sides.md](cards/11-frame-sides.md)
  - Type: agent · Size: M · Depends: 9
  - Owns: `generators/mesh/rooms.py` (`_surround_doors` only, a held file, allowed by the lead 2026-12-24), `tests/test_door_frame_sides.py` (new), `docs/acceptance/LOOKS.md`; the corpus, room fixtures and pins the card names, re-recorded

- [x] 12. Look: a doorway's frame
  - Card: [cards/12-frame-look.md](cards/12-frame-look.md)
  - Type: human · Size: S · Depends: 11
  - Owns: —

- [x] 10. Close
  - Card: [cards/10-close.md](cards/10-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 7, 8, 11, 12
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout

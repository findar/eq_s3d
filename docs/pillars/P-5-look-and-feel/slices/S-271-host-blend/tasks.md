# Tasks — S-271 Host blend (roadmap step 271)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-271-host-blend/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Blend the host
  - Card: [cards/01-host.md](cards/01-host.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outdoor_dungeon.py (`build_outdoor_ter` and the host's blend only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

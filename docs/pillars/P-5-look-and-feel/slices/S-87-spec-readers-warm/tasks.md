# Tasks — S-87 Spec readers and warm (roadmap step 87)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-87-spec-readers-warm/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Generator readers
  - Card: [cards/01-readers.md](cards/01-readers.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/mapgeom.py (`extract_outline`'s fallback only), generators/wilderness/bowl.py, generators/wilderness/build.py (`_reached_faces` only), their tests

- [x] 2. Warm after the draw
  - Card: [cards/02-warm.md](cards/02-warm.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the room view route only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

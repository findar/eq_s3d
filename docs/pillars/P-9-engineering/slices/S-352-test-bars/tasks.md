# Tasks — S-352 Test bars (roadmap step 352)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-352-test-bars/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Tighten the three
  - Card: [cards/01-tighten.md](cards/01-tighten.md)
  - Type: agent · Size: M · Depends: —
  - Owns: tests/test_ground_blend.py, tests/test_library_textures.py, tests/test_room_context.py, scripts/record_rooms.py and generators/room_context.py (only what the recordings keep), generators/wilderness/build.py and generators/textures/ only if a test shows a real defect

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

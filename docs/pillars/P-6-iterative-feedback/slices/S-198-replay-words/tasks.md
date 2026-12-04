# Tasks — S-198 Replay words (roadmap step 198)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-198-replay-words/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Plain words
  - Card: [cards/01-words.md](cards/01-words.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/main.ts (`warningToWords` only), its web tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

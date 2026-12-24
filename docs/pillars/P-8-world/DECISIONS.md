# P-8 World — decisions

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Umbrella decision numbers link to the umbrella design's
[Decisions Made in This Revision](../../umbrella/design.md#decisions-made-in-this-revision).

## Umbrella decisions

| # | Decision | In short |
|---|---|---|
| [32](../../umbrella/design.md#decisions-made-in-this-revision) | [Step 12](slices/S-12-world-sockets/tasks.md) builds a zone as stages off World Sockets | World → Attach → Build → Decor → Pack; versioned JSON hand-offs that the server never reads back; a seed per stage; reroll only the stage to blame; the seams that [M4](../../umbrella/design.md#delivery-plan)'s partial rebuild needed |

## Slice decisions

| Slice | Where |
|---|---|
| [Step 12](slices/S-12-world-sockets/tasks.md) | [`zone-generator-world-sockets/archive.md`](slices/S-12-world-sockets/archive.md) "Decisions" ([step 12 decision 5](slices/S-12-world-sockets/archive.md#decisions): stage blame), and its design questions 1 (an exact Mouth, several dungeons) and 3 (the `door` kind) |
| [Step 13](../P-7-engaging/slices/S-13-site-sockets/tasks.md) | [`zone-generator-site-sockets/archive.md`](../P-7-engaging/slices/S-13-site-sockets/archive.md) (World version 2) |

## Waiting

- The multi-zone design itself: it is reviewed before anything is chosen, and the review is parked (2026-12-24) until a whole dungeon has been walked in the client ([P-3-1](../P-3-rof2-eqemu/OPEN.md#p-3-1)) and one zone line works ([P-8-9](OPEN.md#p-8-9)).

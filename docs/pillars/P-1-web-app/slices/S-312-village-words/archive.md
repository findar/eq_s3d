# Archive — S-312 Village words

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Village, hamlet, camp and encampment beside open country plan a wilderness of camps (an outdoor dungeon with a dungeon word); city, town, market, bazaar still plan a city; a named race is never swapped | `7faf416c`, `5df5de48`, `babfdafe`, `6349345d` |

## Decisions

1. **Village words is step 312** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A small settlement in open country plans a wilderness of camps** (task 1). Village, hamlet, camp and encampment (whole words, plural counts) beside a wilderness or landscape word plan a wilderness (an outdoor dungeon when a dungeon word is said too); city, town, market, bazaar, streets and plaza still plan a city there. A village or hamlet without open country still plans a city ("hamlet" joined the city bucket; it planned a dungeon). The camp lean is the Inhabitant, and only when the prompt names no Inhabitant and no race at all: then the camp builder builds (the Inhabitant whose Weights give a camp the largest share, read from `rules/sites/inhabitants.toml`: orc, 62% camps on plains against 14% for the biome's mix). A named race is never swapped for it, even one that isn't an Inhabitant (lead review: "swapping the race they asked for is worse than fewer camps"); "a goblin village" in a forest keeps today's Inhabitant choice and only its zone type moves. A Sites phrase ("lots of camps", "no camps") doesn't pin it.

## Follow-ups

1. A named race gets no camp lean: "a forest with a goblin village" plans a wilderness, but its Sites come from the biome's mix (mostly huts and farmsteads on plains), because the only lean the planner has is choosing the builder, and it never swaps a named race. A Site-kind control (the `control` Layer `SiteRules.kind_weights` already takes) is what the goblin case needs: it would lean to camps without choosing who builds them. It needs `ai/schema.py`, `ai/expand.py` (step 313's this batch) and the Sites stage.

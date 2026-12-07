# Archive — S-312 Village words

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Village words is step 312** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A small settlement in open country plans a wilderness of camps** (task 1). Village, hamlet, camp and encampment (whole words, plural counts) beside a wilderness or landscape word plan a wilderness (an outdoor dungeon when a dungeon word is said too); city, town, market, bazaar, streets and plaza still plan a city there. A village or hamlet without open country still plans a city ("hamlet" joined the city bucket; it planned a dungeon). The camp lean is the Inhabitant: a prompt-named one wins, else the camp builder (the Inhabitant whose Weights give a camp the largest share, read from `rules/sites/inhabitants.toml`: orc, 62% camps on plains against 14% for the biome's mix). A Sites phrase ("lots of camps", "no camps") doesn't pin it.

## Follow-ups

1. The camp lean pins the camp builder as the Inhabitant, so "a goblin village" is built by orcs (hide tents). A Site-kind control (the `control` Layer `SiteRules.kind_weights` already takes) would lean to camps without choosing who builds them; it needs `ai/schema.py`, `ai/expand.py` and the Sites stage.

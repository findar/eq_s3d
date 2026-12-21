# Archive — S-464 Remove the prompt layer

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Phase 4 is step 464.** Expected merges: 2, the work and the phase check; at 4 the phase stops and reports.
2. **A controls build is always plains, with no tree density of its own** (task 1). A controls request filled only `ZonePlan` fields, and none of them names a biome; `resolve_biome` read the description alone, which was empty, so it answered `plains`, no swap and no trees, and the build's own default density applied. The word lists and both resolvers went. `BiomeSubstitution` and `WildernessIntent` stay: the build writes the sidecar of a saved spec with a swapped biome through them.

## Follow-ups

## Notes

# Archive — S-51 Water in the preview

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The preview's water is see-through, rippled and moving: alpha blend and a sheen in the GLB, a drifting procedural ripple and normal map in the viewer (`web/src/water.ts`); `.eqg` unchanged | `aa9f37d9` |
| 2 | Acceptance (its look passed 2026-12-15) | `5ad42b9b` |

## Decisions

1. **Water in the preview is step 51**. Opened from open items whose files no step in flight owns.
2. **The outdoor water tested is a river.** The generator makes rivers (edge and interior), not lakes, so the acceptance file's outdoor test is a wilderness with E and S rivers.

## Follow-ups

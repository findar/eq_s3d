# Archive — S-440 Climax size and small-zone wings

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Climax size and small-zone wings is step 440**. Opened from open items whose files no step in flight owns.
2. **The rule preview and `topology_rules.py` finish a grown graph as the layout engine does** (task 3): `preview.finish` runs `layout_engine.deep_to_far_end` then `wings.claim_wings` with the set's wings, on the rng where the grow left it; no claim logic is copied. The engine's `branching` forks are left out (the preview has no topology setting). `dry-run`'s shape measures stay the grow's.

## Follow-ups

- The rules page's sample captions don't name a wing: the preview rings the claimed rooms and its route lists them (`wings`), but `web/src/rulepreview.ts` shows neither the tag nor the layer (outside task 3's Owns) (step 440 task 3). Filed as [P-1-57](../../../P-1-web-app/OPEN.md#p-1-57).

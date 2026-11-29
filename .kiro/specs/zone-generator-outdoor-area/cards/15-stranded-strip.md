# 15 — No playable ground cut off from the Spawn

Index entry: `tasks.md` task 15. Requirements 5, 7. Added 2026-11-28 by the lead from task 8's build and
task 13's measure.

## Finding (master `1a06086`)
- Outdoor dungeon, fortress, graph, moderate, seed 1 fails `build_matrix` at giant 12, giant 30 and dragon 30:
  "playable cells unreachable from Spawn (30, 16): [(1, 1), (1, 2), ... (1, 10)]" — a strip one cell in from
  the Rim, cut off before any dungeon is laid. Seeds 2-30 pass at giant 5/12/30, human 5/12/30, dragon 5/12.
- Through the server a pinned seed returns HTTP 500, not a clean generation failure (task 8, case g moved to seed 2).
- Likely from step 35's area changes (task 4's host size, task 6's drawn extent, task 12's scarp); bisect to say.

## Done when
- [ ] Root cause found (which feature seals the strip, and since which commit) and fixed in the area layer, so the
      plan builds; the area is still built before the dungeon and never reshaped by it.
- [ ] A sweep of seeds 1-100 at giant, dragon and human 12 and 30, and wilderness at every Size, has no stranded
      cells (counts before and after in the commit body); a test pins seed 1 at giant 12.
- [ ] A plan that still can't build returns a clean error from `/api/generate` (4xx/422 with the reason, as other
      generation failures do), not a 500; a test.
- [ ] Byte changes only where the fix acts (say which zones change and why); gate sweeps at master's count or better.
- [ ] Quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- Don't swap the seed or drop the Property 5 check; fix what strands the cells.

## Result
✔ dbe8794 · 4658 passed (gate 750)

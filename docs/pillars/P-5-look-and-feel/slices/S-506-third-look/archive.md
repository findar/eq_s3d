# Archive — S-506 What the third blind look proved (roadmap step 506)

## What landed

| Tasks | What landed | Merges |
|---|---|---|
| 1 | Collapsed galleries of raw rock hold heaps and pillars: none over 6,000 square units is bare (22 of 42 were) | `f57117b3` |
| 2 | Tunnel mouths with a level head, no hood and no jamb that ends in a point (1,099 mouths counted) | the merge of `af1d9c9b` |
| 3 | A warren's step fronts wear bare earth; no strip of wall under 3 u between two linings (54 before) | `f57117b3` |
| 4 | [The fourth blind look](../../../../acceptance/RESULTS-2026-12-30-blind.md): tomb, warren and lava forge pass, ten of twelve do | — |

## Decisions

1. Opening (2026-12-29): only faults the checker proved are taken. A collapsed gallery is filled with shapes the owner has already picked (mounds, pillars of the room's rock), so no new pick is needed.
2. Task 2: a mouth's roof stays level `mouth.SOFFIT` (2.5 u) behind the wall before it slopes down, a gap has one level head, and the turned-in short jamb (`low_knee`, `high_knee`) is gone. A face of that roof within 30 degrees of plumb wears the wall's picture; a gentler one keeps the ceiling's. `Plan.gap` is a height, or None.
3. Task 1: a heap of fallen floor is a dais Feature with `steps_side` "heap": a rough mound. A Feature's lumps may only rise over its height, because the walk gate reads everything below that height, inside its plan, as the Feature's inside.
4. Task 3: the texture sheet's `lying.floors` names the floor pictures with things lying on them (only `warren_floor`); an upright face there wears its set's roof picture. Two facing door linings less than 3 u apart meet halfway.

## Follow-ups

## Notes

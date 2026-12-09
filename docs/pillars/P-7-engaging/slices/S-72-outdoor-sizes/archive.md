# Archive — S-72 Outdoor sizes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Every host's zone grows with the Size; a past-huge host's square floored at the in-range ceiling | `082d95d2`, `3f7675f4` |
| 2 | A farmstead start on the approach gets one more off it | `43ebec1c` |
| 3 | Acceptance: [step 72](../../../../acceptance/S-72-outdoor-sizes.md) | `063304d6` |

## Decisions

1. **Outdoor sizes is step 72** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A host past the huge Size keeps its square, floored at the in-range ceiling** (task 1): its zone is square at
   the larger of its own side and the longest side an in-range host's zone can reach at the Size (small 2700, medium
   3300, large 3600, huge 3900 u). Giving it each Size's lift instead grew every giant and dragon zone and turned giant
   12 seed 7's cliff opening into a Mouth.
3. **A farmstead start on the approach gets one more off it** (task 2): given a hill, the points take the approach as
   the axis-aligned line from the hill's centre toward the Spawn; a biggest-need start within `APPROACH_CLEAR` (208 u)
   plus its outer of it is followed by another biggest-need start off it. Steering the first start itself moved seed
   29's site0, the corpus's only point under a Kept_Clear.

## Follow-ups

- **The biggest hosts still get one zone for every Size** (task 1): a host of 3900 u or more (giant and dragon at 8
  rooms or more) is square at its own side whatever the Size. Lifting it per Size would need giant 12 seed 7's scarp
  host to keep its cliff opening on a bigger zone.
- **The World corpus's `outdoor_hill` no longer holds a spare over the hill** (task 2): seed 29's points fill up off
  the hill; `outdoor_river`'s two spares hold the corpus's coverage, and `scripts/record_worlds.py`'s comment on
  `outdoor_hill` is stale. Seeds 1-200 with a spare: 22 before, 23 after.
- **`APPROACH_CLEAR` is sized from the default Mouth** (task 2): a giant's or dragon's wider Apron may reach past it;
  not measured.
- From the look (72.1): the cave mouth's cut works but should look natural ([P-5-235](../../../P-5-look-and-feel/OPEN.md#p-5-235)), step 374.

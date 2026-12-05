# Archive — S-214 Unstacked cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The hall cap is measured on every build, and a link between Districts takes a clear stair route within the cap first: `link_over_cap` refusals 3 to 0, links 6491 to 6490, breaches 4137 to 4136, no-breach pairs 25; 5 zones change, each passing the gate | `43bb2203`, `cdc11ff8` |

## Decisions

1. **Unstacked cap is step 214** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The 3 `link_over_cap` refusals were all on stacked builds, and none was an unstacked link** (task 1).
   Measuring links on unstacked builds too (`_links_over_cap`) changes no zone in step 120's sweep.
   The cause was the stair route pick. `_shape` took a stair's first clear route, and
   `_reroute_stair` took its next clear route. Neither looked at the hall cap (984 u), though
   later clear routes of the same stair ran well within it:
   - moderate 16 seed 2006: the pair's only breach, stair room_2-room_8, was planned at 1002 u. A
     clear route at 572 u came next.
   - moderate 24 seed 2006: the 0-1 Threshold's own stair room_2-room_4 was planned at 1176 u
     and rerouted to 1042 u. Clear routes at 762, 626 and 492 u existed.
   - dramatic 12 seed 2033: the only breach, stair room_1-room_10, was planned at 976 u and
     rerouted past the cap. Clear routes at 859 u and shorter existed.
3. **A link between two Districts takes a clear route within its hall cap first** (task 1, Owns
   widened to `_shape` and `_reroute_stair` in layout.py, which no other worker owns). Effect on the
   sweep: `link_over_cap` refusals 3 -> 0, links 6491 -> 6490, breaches 4137 -> 4136, no-breach
   pairs 25 -> 25. 5 zones change, all passing the gate.
   - The one lost link is in moderate 24 seed 2006. Its first Draw now stands at 2+3. Before, that
     Draw was refused for its Threshold, and the next Draw built 3+3. The freed Draw has no 0-1
     candidate left to judge. It is short like the sweep's other short pairs, not because a
     breach was refused.
   - moderate 16 seed 2006 goes from 3+2 (Draw 2) to 2+3 (Draw 1).

4. **The lead kept the route-pick fix despite one lost link** (close, 2026-12-04): breaches 4137 to 4136 and links 6491 to 6490,
   no-breach pairs unchanged at 25. The loss comes from the first Draw now standing where it used to be refused, not from a
   worse judge; the redraw question is [P-7-93](../../OPEN.md#p-7-93). `43bb2203` alone changes no zone if the fix is ever dropped.

## Follow-ups

- The 5 changed zones are unchecked in 3D: raced graph moderate 16 seeds 2002 and 2006, moderate
  24 seeds 2006 and 2023, and dramatic 12 seed 2033.
- The route-pick fix loses one link (moderate 24 seed 2006: 3+3 -> 2+3). That Draw has no third
  0-1 candidate. Whether a Draw short of a pair's links should be redrawn is a separate call.

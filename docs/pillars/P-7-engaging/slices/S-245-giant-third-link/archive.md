# Archive — S-245 Giant third link

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_flatten_stairs`: after the breach rounds a stair breach gives way to the pair's breach on one Level, straight or round a detour, kept only where every pair keeps its links and the zone stays whole; the breach pass tries a pair's one-Level detours before its first stair: over 250 u 36 to 29, p90 44.6 to 38.8 u, links 6502 to 6503, breaches 4148 to 4149; 75 zones changed, each through the gate | `a5055073`, `44301781` |
| 1 | A stair breach the breach pass laid gives way to a breach on one Level of its pair where the conflict pass keeps it, the zone stays whole and every pair keeps its links (`_flatten_stairs`), and a pair's detours on one Level come before its first stair: links over 250 u 36 to 29, p90 climb 44.6 to 38.8 u, links 6502 to 6503, breaches 4148 to 4149, none lost; seed 2016's 269.5 u third link a ramp; 75 zones changed, each through the gate | `a5055073` |

## Decisions

1. **Giant third link is step 245** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A stair breach gives way to one on a Level** (task 1, P-7-106). Why the third link climbed: the
   breach pass lays each pair's links round by round as the edges stand then, so a stair laid in an early
   round stays though the crossing and conflict passes after it free a breach on one floor (raced graph
   moderate 12 seed 2016: 3-11 on the shared lower Level stood once the passes had settled, the 269.5 u
   stair 3-7 had been laid before). After the rounds, `_flatten_stairs` tries each stair breach the pass
   laid against the pair's breaches on one Level, nearest first, straight (the pass's own tests: bound,
   hall cap, degree cap, grade, no room in its way) or else on a detour (`_add_detour`): one takes the
   stair's place only where the conflict pass keeps it (`_judged_links`, every pair at least as many
   links), the zone stays whole, and the crossing and conflict passes run on it leave every pair its links;
   else the stair stays. Inside the pass, a pair's detours on one Level (step 150) are now tried before its
   first stair, not only after every tier failed.
   - Tried and dropped: a room made for a breach (`_last_breach`, step 169) before the stair too: links
     6502 -> 6507 and over 250 u 36 -> 25, but three pairs lost a link (raced graph moderate 24 seed 2010,
     raceless graph moderate 16 seed 2021 and moderate 24 seed 2000: one pair's link took the room or the
     trade `_links_hold` allows another pair's needed), also with it for the third link only. The swap without
     the whole-zone check left two zones in two (`disconnected` refusals, a pair lost on the redraw).
   - Step 120's 1440 zones, master `02d5d679` -> after: links 6502 -> 6503, breaches 4148 -> 4149, pairs
     with no breach 22 -> 22, pairs 2354; link climb median 3.6 -> 3.4, p90 44.6 -> 38.8, max 426.7 ->
     426.7, over 250 u 36 -> 29. 75 zones change (51 raceless, 24 raced; all graph), none loses a link or
     breach; raced graph dramatic 24 seed 2025 gains a third link, raceless graph dramatic 24 seed 2039
     builds on its first Draw (an `extra_link` refusal before). Over 250 u fall in raced graph moderate 12
     seed 2016, moderate 16 seed 2005 (both), moderate 24 seed 2013 (one of two), dramatic 12 seed 2016,
     dramatic 24 seeds 2017 and 2020 (one of two). A few changed zones climb a little more on one link while
     a taller one falls (raceless graph dramatic 24 seed 2020: an 87 u stair to 0, a 176 u one to 191 u;
     raced graph dramatic 24 seed 2034: a 72 u link to 85 u). All 75 through the gate. Step 231's 540 zones:
     0 failures (225 with a pit).

3. **The race-less stair test counts 7 of 10** (task 1). `test_a_race_less_breach_may_climb_between_levels`
   holds that race-less zones take stair breaches (dramatic graph 12, seeds 2000-2009, 8 of 10 before): seed
   2002's 99.2 u stair breach is now a 2.4 u ramp on one Level, as this step means, so the count is 7; the
   other nine zones' links are unchanged.

## Follow-ups

- 29 links over 250 u remain (max 426.7 u). Most have no breach on one Level that stands: none in the
  pair's bound, or only one blocked by a third room with every detour past the bound (the warren seated by
  the giants' lower rooms, its third link from their upper Level: raced graph moderate 12 seeds 2001, 2005,
  2024), or one the conflict pass would take back; a few are Thresholds the engine laid
  across Levels (raced graph moderate 12 seed 2009, 341.8 u). Those need the seat to count a third link on
  one Level, not the breach pass.
- A room made for a breach (`_last_breach`) before a stair reaches more (over 250 u to 25, five more links)
  but trades links between pairs (decision 2): it needs a judge that sees every pair's rounds.
- The 75 changed zones are unchecked in 3D; raced graph moderate 12 seed 2016 (the warren's third link now a
  ramp beside its other two) is the one to look at.

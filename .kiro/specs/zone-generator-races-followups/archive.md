# Archive — zone-generator-races-followups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Intruder Districts seated against their host (rigid move); stair breaches between Levels in raced zones; pairs at 2+ links 68.2% -> 91.7% | `1edd2f4`, `861ffd3`, `928db52`, `bb01575` |
| 2 | The stock-model cache keyed by actor, not mesh: a zone builds the same alone or after others | `6781622`, `0eeec16`, `eb4ef08` |
| 3 | `CorridorSpec.drop_return`, set only once every other link of the pair is an accepted drop; the map marks returns from it; District labels clear the legend | `a8efa1e`, `f571fb9`, `0f0097e` |
| 4 | Acceptance section, five cases built through the server | `3586c88`, `fbbb50b` |
| 5 | The user's look: "All passed"; long stairs filed as P-7-38 | — |

## Decisions

1. **Step 32 is step 31's follow-ups, breach rate first** (the lead, 2026-11-27, on the user's "You pick"):
   the user asked for overlap, and task 17's shorter links cut pairs at 2+ links from 82% to 68%.
2. **An intruder is seated against its host** (task 1). 82 % of refused breach candidates were past
   the breach bound: the giant host grows 3.67x and the intruder hangs off one host room by its
   Threshold. `layout._seat_intruders` moves the intruder (with the Districts beyond it) by a rigid
   motion (8 turns x a grid) to where most of its rooms face host rooms in reach; its halls keep their
   lengths, the host stays, and the nearest pair takes the Threshold if its own is out of reach.
   `--intrusion` seed 31: pairs at 2+ links 68.2 % -> 91.7 % (seat alone 87.5 %), links p50 20.2 ->
   26.4 H, max 163.4 H; prompt seeds 9/10 with a goblin breach.
3. **A breach may climb Levels, only in a zone with a District race** (task 1): a planned stair, as
   any edge across Levels (prompt seed 2023's goblin pairs all sat on other Levels). Race-less zones
   keep their one-Level breaches so they stay byte-identical (three race-less intrusion Graph zones
   changed without the limit).
4. **`test_new_breaches_fill_most_pairs` is back at 0.8 for both layouts** (task 1; task 17 had lowered
   Graph to 0.35): Graph 12/12, classic 11/12 of its pairs at 2+ links.

## Follow-ups
- No zone with a District race drew a return at the default drop chance (630 zones searched); returns are rare once intruders are seated.
- Long stairs: one landing per stair, so big climbs are one long flight (the user at the look; [P-7-38](../../../docs/pillars/P-7-engaging/OPEN.md#p-7-38)).
- Stair breaches are held to zones with a District race (task 1) only to keep race-less zones
  byte-identical; race-less dramatic Graph intrusions would gain breaches the same way (a named change).
- Prompt seed 2024 still joins the goblins by its Threshold alone (nearest pair 221 u, bound 158 u, no
  clear seat).

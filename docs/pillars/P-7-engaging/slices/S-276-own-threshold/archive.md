# Archive — S-276 Own threshold

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Measured: counting the seat's own Threshold lays 145 to 147 breaches over raced graph moderate 12 and 16 seeds 2001-2030, but both gains are step 203's longer-stair tier (810-870 u on a ~100 u climb) and fail the goblin length check; not landed, P-7-112 stays open | `fd536ad6` |

## Decisions

1. **Own threshold is step 276** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Counting a seat's own Threshold is measured, not landed** (task 1, P-7-112). The seat counting its own
   Threshold in the host room's corridors (with `hosted`: a link the pair has needs no room, only a new one) was
   measured: breaches 145 -> 147 over raced graph moderate 12 and 16, seeds 2001-2030, but both gains (seeds
   2004 and 2020) come from step 203's longer-stair tier as ~810-870 u stairs on a ~100 u climb, failing
   `test_goblin_links_keep_goblin_lengths[graph-16-2004]` (median 92.6 H > 60 H); not landed (the lead's call).

## Follow-ups

- Raced graph moderate 16 seeds 2003 and 2013: the warren-into-cave pair's count reads 3 in reach and the pass
  lays 1 breach; its other candidates in reach are refused by the conflict pass's judge (`_judged_links`: no
  link gained), which the seat's count can't see.
- Counting a seat's own Threshold (S-276 patch) only pays off through step 203's longer-stair tier; cap that
  tier (a stair breach's route against the climb) first, then retry the count.

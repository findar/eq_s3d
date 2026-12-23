# Archive — S-458 Stock-sized dungeons

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A zone takes 1 to 60 rooms everywhere the 30 lived: `MAX_ROOMS` in `ai/schema.py`, the plan's JSON schema, the CLI's `--rooms`, the page's room input; the plan normalisation property reads the cap | `01c431f2`, `9311e761` |
| 2 | Every key's quality band table gains a 31-60 row, drawn from 7,200 Draws by the rule the lower rows used; the rows at 30 and below don't move | `4c4b561c` |
| 3 | Stock-sized defaults: the rule planner's sizes drew up to 16 (medium), 24 (large) and 40 (huge) rooms, and the page starts at 16 | `136d9320` |
| 4 | The look (passed 2026-12-23): a 60-room dungeon reads as one dungeon with parts, a 45-room cave as one cave system, and 16 rooms is a good first size | `6b33db2c` |

Committed on master (7 commits, no branch). Batch over `6b33db2c`: gate 920 passed; full 8503 passed, and the 15 that failed also failed at `cf256b68`, before this slice. The lead's batch over `d69a8b60` holds it too: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Stock-sized dungeons is step 458**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 5, after its timing run.
2. **The cap is 60** ([design](design.md#the-timing-run)): every zone type passed the walk gate at 60 rooms, the slowest (a cave) in 115 s with four builds at once, under half the 5-minute budget.

## Follow-ups

## Notes

- The rule planner whose sizes task 3 raised went with the prompt layer ([step 464](../../../P-9-engineering/slices/S-464-no-prompt/archive.md)); the cap, the bands and the page's 16 stay.
- The look found the 60-room map's middle Levels stacked; step 459 filed it as [P-7-200](../../OPEN.md#p-7-200).

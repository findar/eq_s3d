# Archive — S-460 Re-architecture phase 0

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1, 2 | D-1 to D-7 and Priority 0 recorded; a dropped state for tasks; 36 replaced looks dropped, S-58 retired | `130db146` |
| 3 to 5 | Six worktrees, 20 merged local branches, one remote branch and one stash removed; `agent-batch402` kept | `f67a3870` and the closing commit |

## Decisions

1. **D-1 to D-7 are the plan's defaults** ([the table](../../../../REARCHITECTURE.md#what-the-owner-decides-first)), D-2 and D-4 having been decided first.
2. **The new priority is Priority 0.** Moving the others down would make every earlier `Serves: Priority 1` name the wrong work, and `scripts/goal_check.py` reads the numbers.
3. **A task can be dropped, `[~]`.** Step 437 found 36 looks replaced by later work, but agents can't tick a human task, so they kept counting as waiting. A dropped task counts as settled for what depends on it, and never as passed.
4. **Only S-58 was open for prompt words alone.** S-46, S-89 and S-98 also hold controls, readout or CLI work, so they stay.

## Branches, worktrees and stashes

Every branch is fully on master (`git cherry master <branch>` lists nothing), so none needs merging
first and none edits a file a later phase holds.

| What | Fate |
|---|---|
| Worktrees and branches `agent/s432`, `agent/s432e`, `agent/hashcheck` | removed |
| Branches `agent/s336`, `agent/s432a`, `agent/s432c`, `agent/s432d` | removed |
| Worktree `agent-batch402` and its branch | kept: the lead's scratch checkout for batch gate and full runs, always detached at a master commit |
| Worktrees `m2-11-release-452f52`, `m2-14-clearance-37adc3`, `m2-15-wildreach-01a660` | removed ([task 4](cards/04-old-worktrees.md)) |
| The 13 branches `claude/m2-*` | removed (task 4) |
| Remote branch `origin/agent/s419-painted-lava` | removed (task 4) |
| Stash "a3 hook" (step 412) | abandon; the measured and rejected hook of [S-412 decision 3](../../../P-5-look-and-feel/slices/S-412-tile-rounding/archive.md); removed (task 4) |

## Follow-ups

## Notes

- The dropped looks leave 35 slices with only their Close task open. Closing each needs its pillar's `DESIGN.md` and open items checked, which doesn't block phase 1.

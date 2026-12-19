# Design — S-458 Stock-sized dungeons

## The timing run

Run by the lead on master `8d0d00b9`, 2026-12-18: four builds at once under the heavy-run lock,
each through the pipeline's build, gate and retry loop with GLB, three seeds per case, the cap
patched out of `ZonePlan.validate`. Seconds per build (min to max over the seeds); every build
passed the walk gate, all but four on the first attempt and none past the second.

| Case | 16 rooms | 30 | 45 | 60 |
|---|---|---|---|---|
| dungeon, graph, no theme | 3.6-4.2 | 4.2-10.9 | 8.3-16.6 | 11.3-21.9 |
| dungeon, graph, tomb | 5.6-8.2 | 11.4-18.8 | 17.4-28.8 | 22.0-24.6 |
| dungeon, graph, goblin | 4.5-8.4 | 10.5-15.2 | 15.9-20.5 | 22.7-31.7 |
| dungeon, classic | 0.3 | 0.5-0.7 | 0.7-1.1 | 1.1-1.2 |
| dungeon, cave theme | 7.0-10.2 | 20.2-41.5 | 38.0-59.4 | 71.9-115.4 |
| city | 1.9 | 0.5-0.7 | 0.8-1.3 | 1.1-1.5 |
| outdoor dungeon, small | 8.8-11.5 | 12.2-22.4 | 19.7-36.1 | 31.0-47.3 |
| wilderness, small | 3.7-4.1 | 1.8-3.9 | 3.2-3.7 | 3.1-3.7 |

The archive grows about linearly (a 60-room graph dungeon 1.1 to 2.3 MB, a 60-room cave 1.6 to
1.8 MB). Past 30 rooms no quality band applies, so those builds drew no extra plans; a band
failure redraws the plan (up to 32 Draws, each a spec, not a build), which adds seconds, not
minutes. Wilderness ignores the room count (its area is drawn from Size).

The cave theme is the slow case: 115 s at 60 rooms, under half the 5-minute budget.

## The cap

60, everywhere the 30 lives: `ZonePlan.validate`, the plan's JSON schema (`maximum`), the rule
planner's two clamps, the LLM planner's prompt text, `main.py`'s `--rooms`, the page's room
input. Stock runs to 77; 60 keeps the slowest case under half the budget and covers stock's
common sizes. Districts and the outdoor dungeon need nothing new: they already scale by count.

## Quality bands past 30

The band table's top row is 23-30 for every layout and verticality. A new row 31-60 per key,
drawn by `scripts/quality_sweep.py` with its room counts extended to 60, by the rule the
existing rows used (a bound is kept only where Draws show it). Until it lands, zones past 30 are
unbounded, not failed.

## Stock-sized defaults

`_SIZE_ROOMS` medium 5 to 16, large 8 to 24, huge 14 to 40; small stays 3. "Many" words still
scale by 1.8 (capped at 60), "few" by 0.5. The page's room input starts at 16. Tests that pin a
planner's count by size re-pin to the new numbers; tests that build at an explicit count don't
move.

# Archive — S-498 A blind look anyone can repeat

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `aeb9a107`, merged in `5ba914a5` | A still of a built zone, and one command for the look's set of pictures |
| 7 | `1ba9ca5d` | Stills of a real dungeon, views chosen by the ground alone |
| 2 | `90d2be9a` | The sets dealt to judges, one page of instructions ([`docs/acceptance/BLIND.md`](../../../../acceptance/BLIND.md)) and a score command |
| 3 | `be55bba8` | The known faults counted by one command |
| 6 | — | How much a judge's score moves by itself: 0.42 on average (decision 6) |
| 4 | `17b584ef` | [The second blind look](../../../../acceptance/RESULTS-2026-12-27-blind.md): six of twelve themes pass |

A run also draws the next seed when a build refuses one (`b44272dc`).

## Decisions

1. Opening (2026-12-25): planted faults take the place of the gap views of the first look. Step 489 closes those gaps, and a look with nothing to find can't show that its judges are awake.
2. Task 1: a zone's set is ten honest views and an eleventh, from a view not among them, with the planted fault. `key.json` is `{"run", "pictures": {file: {theme, place, eye, toward, planted}}}`; `planted` is null or `{kind, detail, share, at, box}`.
3. Task 1: a run's built zones are `output/blind/<run>/zones/<theme>/*/v1/*.eqg` (`built_zones` in `scripts/blind_look.py`).
4. Planted faults get sets of their own ([task 2](cards/02-score.md)), made from another judge's zone. In a theme's own set, as task 1 left them, an awake judge fails every theme.
5. The judges of the first look were agents started in this repository, so they were given its rules and its memory index. From the second look on they are of a kind that is given neither, and their pictures sit in a folder that doesn't name the project. That makes the two looks a little less alike; [task 6](cards/06-steady.md) says how much a score moves by itself.
6. The bar is the score of real dungeons judged in the same look, less half a point, with two judges a theme on different pictures and at most five pictures of twenty with a fault seen at once (2026-12-25, after [the trial](../../../../acceptance/RESULTS-2026-12-25-control.md)). A verdict word failed a third of the real dungeons at the first judging and changed for 9 of 24 at the second. Half a point is a little more than one judge's wobble.
7. A theme that has passed is not judged again for the first release. With twelve themes and this much wobble, one look in which all twelve pass would fail most of the time even if every theme were as good as the real ones.
8. Task 7: `still.REAL_LIQUIDS` leaves out Guk's rock walls (`gukw1a1`, `gukw1a2`, `gukw1bl`, `gukw4`, `gukrw1`), which the trial's list took for water, and takes in `b1`, a red pool. `still` reads `EQ_PATH` from the environment, not from `.env`; `blind_look.py` reads both and passes the folder.
9. Task 2: `key.json` is `{"run", "pictures": {file: {judge, set, what, zone, place, eye, toward, planted}}}`; `what` is ours, real or test, and `zone` a theme or a real dungeon's name. Each test set holds four planted faults, so a look has twelve. A judge is started from a session whose working folder is the pictures' new folder, because the `Explore` type is told that path.
10. Task 3: `blind_look.py count` prints `analyzer.look_faults.COUNTS`. Its rules name materials by hand (the first look's), so a new floor, roof or wall material is counted nowhere until it is added to those tables.

## Follow-ups

## Notes

- `generators.textures.brief.collect` refuses a spec that has been built with a covered floor (`tomb_floor_covered_rubble`): such a floor is drawn from its floor's picture and its ground's, and has no slot of its own in the texture sheet. No tool hands it a built spec; `scripts/texture_brief.py --theme tomb` works (tried on 2026-12-25).

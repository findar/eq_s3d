# Archive — S-489 Closed rooms

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `1e49ab40` | [`analyzer/closed.py`](../../../../../analyzer/closed.py): where a player can see out of a dungeon |
| 2 | `5f926ce4`, `a5cd1f11`, `f2cc10b9` | No gap at a doorway: a passage's roof meets its mouth, the wall over a door closes, a frame goes round the whole hole |
| 6 | `168bcd33` | A doorway is never half walled up |
| 3 | `a1ff101d`, `97bfe1a8` | The last ten kinds of gap, but one left on purpose (decision 5) |
| 4 | `9ed4bbeb` | A dungeon a player can see out of is refused: about 1 in 40 of 199 |
| 7 | `17209a2d`, `2e0fe4ce` | A drop's floor ends at the wall, so no ledge hangs open under it; and a notch at a doorway thinner than 0.2 u is closed |
| 8 | `9805099a` | The page says why a seed was refused, and what to press |

Merged in `31639312`, `c050a9fa`, `131e0c07`, `c3c36e4b` and `b976d916`.

## Decisions

1. Opening (2026-12-25): the check comes before the fixes, so the fixes are proved by it. It joins the gate last, and only after a sweep with no false alarm. Cities, wilderness and outdoor dungeons are not judged.
2. Task 1: `analyzer/closed.py` leaves out what is see-through, so on a real build a rail well's `rail_clear` panel hides nothing. An archive read back (`scene_of`) has no surfaces and keeps the panel, as the prototype did. Task 3 has one more post foot to close than design says in the wizard's lair (10) and two more in the tomb (3): the same fault on other storeys, seen through the panel.
3. Task 3's three causes were traced by the lead on 2026-12-25, each with its fix proven in memory; the pit's was not known when the step opened. The limit of 12 more triangles a stair is dropped: a post needs an underside, two triangles, and shorter ways leave the posts at a well's edge open.
4. Task 2: the wall over a low door has a face turned to the passage, which is no jamb. `rooms._hole_edges` counts only wall faces turned into the room, told the inward side by its caller.
5. Task 3: one gap is left open on purpose, the drop's ledge (a floor 2 u into the lower room with nothing under it). Cutting it at the wall contradicts `test_wind_route_mesh` (the ledge keeps its floor), an underside fails the walk gate. Task 4 refuses such a dungeon: 7 of the sweep's 199.
6. Task 4: the check looks round only from a place a player fits at (a post inside a dais reported a closed room open).

7. 2026-12-25: the drop's ledge is closed after all (task 7). Refusing the dungeon doesn't do it: the check looks round from one place a room and meets a ledge's underside by luck, about one time in three. 6 of 50 plans (seeds 900 on, over the twelve themes) have a drop, so about one dungeon in twelve passed with the hole in it. And on the page a refused seed is an error to whoever typed it.

8. Task 8: the page's words for a refusal come from `server/app.py` `REFUSAL_FAULTS`. A new gate check in `_failed_checks` needs its entry there, or the page calls it a bad file.

9. 2026-12-25: a look of the ball that gets out through a hairline crack is let go, as the rims already let one go: the looks a hair to both sides of it, across or up and down, must meet a face turned to the player. The hair is an angle, capped so that the two looks are never 0.3 u or more apart at the wall. As an angle alone it forgave 0.4 u at 60 u, and one hole seen from 82 u away (`1351310e`).

## Follow-ups

## Notes

- Hairline cracks don't count as gaps, and a dungeon has about eight (narrower than 0.3 u, seen from no more than a step away). Until decision 9 a look of the ball could slip through one: a goblin's tomb (seed 724) was refused for a slit of 0.06 u.
- A room made wider could leave the bent passage beside it a hole. Fixed as a small change (`6dd5785a`, merged in `794e29b1`); no generated dungeon had it.
- The page's highlight of a changed passage stands 1 to 2.6 u off a ramp's floor at its doors: `_leg` in `generators/edit_tint.py` spreads the rise over half a width more at each end than the ramp has. To see it: 12 rooms, classic, seed 11, `corr_1`.

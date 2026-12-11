# Archive — S-382 Low roof decor

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Every floor Prop keeps under 0.75 of the room's height (216 over to 0, 12 themes, seeds 1-40, Normal and Dense); a model too tall gives way to a lower one of its kind, cave bosses with a stalagmite 31 to 35 of 40; room_context's corridor docstring fixed | `cf8dcb04`, `5e495476`, `b9aa35f1` |
| 2 | Acceptance section | `9420e319` |
| 3 | The user's look passed, 2026-12-09: "looks great"; the slime Props filed as P-5-268 | — |

## Decisions

1. **Low roof decor is step 382** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Every floor Prop keeps to `HANG_SHARE` (0.75) of the room's height where it stands** (task 1): step 366's
   stalagmite fit now reads every floor model, before the roof check, so one that would meet the roof shrinks too;
   never under stock's `observed.scale` p10, else it stands elsewhere or not at all. Floor Props over 0.75: 216 to 0
   (12 themes, seeds 1-40, Normal and Dense). Dungeon bands in at four salts (furniture .122-.133, debris .476-.483).
3. **A Dressing model too tall even at p10 gives way to a lower one of its kind** (task 1, `_Chooser.lower`, tallest
   first; one standing in for a model too big in plan is smaller in plan too) before the smaller-in-plan fallback.
   Cave bosses with a stalagmite at their back: 31 to 35 of 40 a decor (seeds 12, 29, 32, 39 take WARRENSTALAG202).

## Follow-ups

- Cave seed 7's room_4 boss still has only HAVRUBBLE301 (1.65 u) behind it: the boss stands by the back wall and
  every lower stalagmite fails there on wall clearance or space, not height (5 of 40 cave bosses keep a rock).
  A wider gap behind the boss is a POI placement change. Not seen in 3D.

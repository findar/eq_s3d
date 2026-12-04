# Archive — S-171 Door width

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `doors.MAX_SCALE` 4.0: a model past it isn't a fit; a theme with none takes another theme's nearest wide door, and a doorway no stock door fits is left open (no doors row): widest scale 660 to 330 | `9b477549` |

## Decisions

1. **Door width is step 171** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Width ranking stays step 105's `doors.stretch`; the new part is a scale cap, `doors.MAX_SCALE` = 4.0** (task 1).
   A model that would have to grow more than 4 times its own size to span the doorway no longer fits. 4.0 keeps
   the 20-wide doors that cave, fortress and warren giants take at 3.3 (and ice_keep's `PERDOORDBL` at 2.75), and
   rules out the 10- and 14-wide doors at 4.7 to 6.6. Not looked at in 3D or the client.
3. **A theme with no model wide enough takes the nearest wide model of another theme; a doorway is left open only
   when no stock door fits within the cap** (task 1). The fallback order is unchanged (theme, `BBDOOR1`, any
   theme). The lava_forge giant (66 x 55) now takes two `KATDOOR303A` leaves (temple, war_city) at `size` 103,
   where it took `SOLDOOR1` at 660. So do the giant and dragon doorways in corrupted_sanctum, mine_delve,
   sunken_ruin and tomb. Leaving them open would drop their locks, so it is kept only for doorways no stock door
   fits at all (none the layout cuts today). For such a doorway `doors.pick` returns `None` (it used to return
   `BBDOOR1` scaled with no limit), and the SQL export writes no row and names the Gate in the header.
4. **Widest `size` by theme, before and after** (task 1, over every race's doorway): lava_forge 660 to 270 (sarnak
   and ogre `SOLDOOR1`); tomb 549 to 225; corrupted_sanctum 471, mine_delve 472, sunken_ruin 471 to 193; cave,
   fortress and warren stay 330; ice_keep 275; wizard_lair 166; temple 125; war_city 112. Test changes that follow
   from the cap: `tests/test_sqlexport.py` corr_0 (50 x 50, no theme) takes `POMDOOR203` at 126 instead of
   `BBDOOR1` at 500. The 40-dungeon sweep now checks that a door is the theme's own exactly when one of the
   theme's doors fits.

## Follow-ups

- Giant and dragon doorways in corrupted_sanctum, lava_forge, mine_delve, sunken_ruin and tomb all take the same
  temple door (`KATDOOR303A`, decision 3). Surveying a wide stock door for those themes would keep each theme's
  own look. Not checked in 3D or the client.

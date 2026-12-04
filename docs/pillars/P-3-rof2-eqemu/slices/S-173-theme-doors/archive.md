# Archive — S-173 Theme doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A hand-picked `[wide]` list in `rules/doors/themes.toml` and a theme's `kin`: giant and dragon doorways take `DNDOOR202` (tomb), `HPCDRIN400` (corrupted_sanctum), `SOLTEMPDOOR101` (lava_forge), `DKTEMPLEDRB400` (sunken_ruin) and cave's `DOOR620X20` (mine_delve) for the temple door | `ace6599a` |
| 1 | Wide stock doors of their own for tomb, corrupted_sanctum, lava_forge and sunken_ruin (`rules/doors/themes.toml` [wide]); mine_delve takes its kin cave's; giant and dragon doorways no longer borrow `KATDOOR303A` | `ace6599a` |

## Decisions

1. **Theme doors is step 173** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Wide doors come from a hand-picked `[wide]` list in `rules/doors/themes.toml`** (task 1). A survey of every
   door-like stock model (700: named DOOR or GATE, tagged door, or named by any stock doors row; 197 hinged slabs)
   found 21 over 25 wide that fit a giant's 66 x 55 doorway (most in PoP planes, Kael and Katta); the four kept are `DNDOOR202` (necropolis, tomb, two leaves at
   82), `HPCDRIN400` (hateplaneb, corrupted_sanctum, two at 118), `SOLTEMPDOOR101` (soltemple, lava_forge, 24 wide,
   one at 275) and `DKTEMPLEDRB400` (dulak, sunken_ruin, one at 163). Those zones join their themes. The survey
   misses them on its own (stock opens them with opentype 1, 0, 26 and 2; `HPCDRIN400`'s name doesn't say door), so a
   listed model skips the opentype and name tests and the floor rule (`DKTEMPLEDRB400` pivots at mid-height; the
   export hangs a door by its top), and must still be a hinged slab. `scripts/door_survey.py` changed for it (its
   catalogue is this task's): a widening of Owns. The catalogue rebuilt from today's rows is otherwise byte-identical.
3. **A theme's `kin` is tried before any other theme** (task 1). No mine_delve zone holds a door wider than 14, so
   `mine_delve = { kin = ["cave"] }`: its giant takes `DOOR620X20` at 330 and its dragon at 315, not `KATDOOR303A`.
4. **The ranking (step 105) is unchanged, so new models win smaller doorways too** (task 1): every lava_forge
   doorway takes `SOLTEMPDOOR101` (`size` 62 to 275) for `SOLDOOR1` (150 to 270); sunken_ruin's sarnak and ogre take
   `DKTEMPLEDRB400` at 67 for `SCADOOR801` at 193; a no-theme 50 x 50 doorway two `HPCDRIN400` leaves at 89 for one
   `POMDOOR203` at 126 (`tests/test_sqlexport.py` follows). Widest `size` by theme: lava_forge 270 to 275 (giant),
   mine_delve 193 to 330 (giant), sunken_ruin 193 to 171, others unchanged; every one under `MAX_SCALE`.

## Follow-ups

- Not checked in 3D or the client: the four new doors swing as opentype 0 where stock opens them other ways, and
  `DKTEMPLEDRB400` hangs 17 u below the floor at a giant's doorway.
- mine_delve has no wide door of its own (it takes cave's); a mine door would need a stock model no Classic-PoP mine
  zone holds.

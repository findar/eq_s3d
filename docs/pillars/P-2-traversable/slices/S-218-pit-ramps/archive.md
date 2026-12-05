# Archive — S-218 Pit ramps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1-4 | A digging race (goblin, kobold, gnoll, troll, ogre: a warren home theme) climbs a folding climb by a dug pit ramp, a rough spiral rim round a pit with a rubble lip where a fall is over a riser; the layout prefers a route that holds the pit, else the turning stair; the map and sidecar name it `pit` | `3b20b524`, `56992917`, `2a83591b`, `aad9cc37` |
| 5 | The user, 2026-12-05: "the pit ramps look good", asking for irregularity next (oval, a path that varies in width) | look |

## Decisions

1. **Pit ramps is step 218** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A race digs when its home theme is a warren** (`rules/topology/themes.toml` `[races]`: goblin, kobold, gnoll, troll,
   ogre). A climb is dug when either room's race digs, so a digging District's breach into another is a pit too.
3. **Only a folding climb is a pit**; a climb that fits one straight flight stays a flight. A pit that can't fit falls
   back to the turning stair the climb would have built, and a water column never takes a pit.
4. **A rubble lip, not a shallower pit**, keeps a fall off the inner edge under `SAFE_FALL`: `RAIL_H` tall, +30 %,
   wherever the drop is over a riser.
5. **The layout prefers a route that holds the pit** (`_shape`): of a dug climb's candidate routes, the first clear one
   with a pit, else the first clear one as before.
6. **Owns widened** (task 2): `generators/zone_spec.py` for `CorridorSpec.pit`. (Task 3): the module that chooses a
   climb's kind is `generators/layout.py`; also `generators/builder.py` (`stair_shape` names it `pit`),
   `generators/eqmap.py` and `generators/mapview.py` (the map labels).

## Follow-ups

- A dug straight ramp for a digging race's climb that fits one flight (it stays a built flight).
- A stair added by an edit (`generators/edits.py`) is never flagged a pit.
- Some dug climbs still fall back to a stair tower where the pit's square doesn't fit beside the carry leg (seed 1's
  corr_12, seed 5's corr_0 in a goblin dungeon).
- Pits not yet seen in 3D: the agent walked them through the gate only (task 5's look).
- Seed 2003 (giant fortress, troll warren, graph, 24 rooms, dramatic) fails the gate on an open seam at corr_5's frame, a
  flat corridor; master fails it the same way.

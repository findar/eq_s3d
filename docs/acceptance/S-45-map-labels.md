# Step 45: Map labels and layers

[Step 45](../pillars/P-4-true-layout/slices/S-45-map-labels/tasks.md) is part of [P-4, True layout](../pillars/P-4-true-layout/PLAN.md). Waiting
on the user's look ([task 3](../pillars/P-4-true-layout/slices/S-45-map-labels/cards/03-look.md)).

## What changed

The map from above now names each District the same way the page does: "District 1 — corrupted sanctum", not
"corrupted_sanctum" ([P-1-21](../pillars/P-1-web-app/OPEN.md#p-1-21)). Each District's coloured area now hugs its own
rooms and halls, so a District that bends round another no longer paints over the other's rooms, and a District's
name never hides under the key in the corner ([P-4-2](../pillars/P-4-true-layout/OPEN.md#p-4-2)). When the walls
can't be traced, the map still has its layers and says the outline is missing
([P-4-3](../pillars/P-4-true-layout/OPEN.md#p-4-3)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Every test here is on the map: click **Map** once the zone
has loaded. Test 45.4 can't be a link, so it says what to open instead.

## 45.1 Districts have plain names on the map

A dungeon in three Districts, two of them with long theme names. The map should name them just like the Plan panel
does.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=24&verticality=moderate&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,sunken_ruin&seed=2001&generate=1)

- [ ] **[MUST]** Do the District names on the map read "District 1 — corrupted sanctum" and "District 2 — sunken
      ruin", with spaces, not underscores?
- [ ] **[MUST]** Does the key in the corner use the same names?
- [ ] **[MUST]** Are they the same names the Plan panel shows?

## 45.2 A District's colour stays on its own rooms

Here the first District (the giants) wraps round the goblins' rooms. Before this step, its coloured area was one big
shape that covered most of the goblins' rooms too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=24&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2000&generate=1)

- [ ] **[MUST]** Does each District's dashed coloured area sit over its own rooms and the halls between them, and not
      over the other District's rooms?
- [ ] **[MUST]** Is every room of a District inside its District's colour?
- [ ] **[SHOULD]** Does the shape still read as one area per District (not lots of tiny pieces)?
- [ ] **[SHOULD]** Do the edges look neat enough at full size (small steps are fine)?

## 45.3 Districts stacked on different floors

Three Districts, where some rooms of one sit right above rooms of another. Where two rooms stack, both colours may
show over them; that's right, because both Districts own that spot.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=24&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2002&generate=1)

- [ ] **[MUST]** Apart from rooms stacked over each other, does each colour stay off the other Districts' rooms?
- [ ] **[MUST]** Is every District name clear of the key in the top right corner?

## 45.4 A map whose walls couldn't be traced

Sometimes the walls can't be traced from the built zone. The map used to fall back to a plain sketch with none of
its layers. Now it keeps every layer that doesn't need the walls, and says the walls are missing.

- No link: a build can't be asked to fail its trace. Ask the lead to open a map made with the walls missing (the
  command is in the Reference below), or open one that a real failed build left.

- [ ] **[MUST]** Does the map say "Outline missing: the walls could not be traced" near the bottom right?
- [ ] **[MUST]** Does it still show the District areas and names, the race colours, the gold and blue links between
      Districts, and the room names?
- [ ] **[MUST]** Is there no "wall" or "ledge" in the key?
- [ ] **[SHOULD]** (On the page, once a real build's trace fails) Does the Map's layer list still offer Districts,
      Races, Links and drops and Room IDs, with no "EQ export view"?

## Known, not this step

- Labels of two Districts can sit close to each other when their tops line up; nothing here moves one label away from
  another.
- The 3D view is unchanged by this step: the map only draws ([S-45-Req-2](../pillars/P-4-true-layout/slices/S-45-map-labels/requirements.md#s-45-req-2)).

<details>
<summary>Reference</summary>

The Districts' shapes come from `generators.mapgeom.district_regions`: each District's rooms grown 4 u, plus its
own corridors, minus every cell another District's room touches, except where one stacks over its own; traced on a
grid of about 400 cells across the zone (2 to 16 u a cell, about 1 to 2 px on the map).

| Test | Request (controls, seed) | Built through the server (`agent/s45`) | Old hull over the other District's rooms |
|---|---|---|---|
| 45.1 | graph 24, factional, corrupted_sanctum + sunken_ruin, 2001 | `gen_1796056448_e538e9`, 3 Districts (a lava forge joins) | — |
| 45.2 | classic 24, intrusion, fortress:giant + warren:goblin, 2000 | `gen_1796056484_04325a` | 16 rooms |
| 45.3 | graph 24, intrusion, corrupted_sanctum + sunken_ruin + tomb, 2002 | not built | 3 rooms (by centre, stacked ones too) |

The server's layouts match `plan_to_spec` for these requests, so the cases in
`tests/test_mapview_layers.py::test_a_district_region_covers_only_its_own_rooms` are these maps.

Scan (layout only, `_outline` box): graph and classic, 12/16/24/30 rooms, intrusion/factional/rivals, 2 and 3
Districts, seeds 2000-2009: 480 builds. Before: 58 of the first 108 had a hull over another District's room (by
room centre). After, judged by the region test (floor points, to within one grid cell): 0 of 480, and no District
label in the legend's box.

A map with the walls missing, for 45.4 (writes `output/s45_outline_missing.map.svg`; open it in a browser):

```
python -c "from ai.expand import plan_to_spec; from ai.rule_planner import RulePlanner; from generators.mapview import render_map_svg; s = plan_to_spec(RulePlanner().plan('a towering giant fortress the goblins tunnelled into, with 16 rooms').validate(), seed=2020); open('output/s45_outline_missing.map.svg', 'w', encoding='utf-8').write(render_map_svg(s, outline_missing=True))"
```

A build whose trace fails writes this map itself: the pipeline passes `outline_missing` when the trace raises.

</details>

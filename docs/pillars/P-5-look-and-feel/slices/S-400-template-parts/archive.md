# Archive — S-400 Template parts

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A hewn room cut from its template's parts (`facet.outline`, default `parts`; today's five say `box` and draw as before), the T hewn holding the contract; the topology rules' shapes read from `rules/shapes/`, proven with a temporary rules folder | `190b135d`, `d818af84` |

## Decisions

1. **Template parts is step 400** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A hewn room is cut from its template's parts unless the template says `box`** (task 1, `rules/shapes/templates.toml` `facet.outline`): `"parts"` is the default, so a new template needs only data; today's five say `"box"` and keep step 398's shares, drawing every room as before (`record_rooms --check` all same). Detecting "non-convex parts" instead would have moved the ell and the cross.
3. **How a parts room cuts** (task 1, `outline._facet_parts`): each part's polygon (round parts as octagons, low poly) is cut to the Box; a square corner no other part covers is cut, its legs the `facet` shares of the stretch of each wall no other part covers (at most half of it), with the Box path's door rules (`_door_legs`, `_corner_reach`). The Box is then split into convex pieces along the cut parts and the Core, Throats and collars (floor), and along each door's clear way (`_door_clear`, a side under a body off the Box's moved onto it), so a door on a side the template leaves empty takes only its own way. Four door rules came from contract sweeps (each was a lip): a part's wall leaving the Box's side under 45 degrees where it lies in the lip band within a door's reach is held to 45 (`_steep_by_doors`, as `_door_legs` holds a cut); pieces off the floor that split side by side join again (`_join_convex`) before the ways split them, never across a way; and a notch (one Box side, floor round it, under `PASS_MIN` along the side) is floor.
4. **The topology rules' shapes are read from the rule files' names** (task 1, `topology.graph.SHAPES` = `auto`, `rect` and `shape_templates.names()`): only the names, read with `tomllib`, since the checker that reads the rest imports `graph`. Read as `graph` loads; the test proves a temporary rules folder in a fresh process.

## Follow-ups

1. **A door on a side the template leaves empty gets a straight way to the floor** (a corridor's width and a body across): it holds the contract, but the T reads less as a T. Stage C (a template turned and flipped so its ports face its links) is the fix, not more cutting here.
2. **`min_width_h` is still not read when a room is drawn**: a part is as wide as the Box makes it (the sixth's stem is 4 H at the smallest Box, the contract's `narrow` holding there). Drawing would need the race's H in `draw_outline` (`wall_styles.py`, outside this task's Owns).

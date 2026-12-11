# Archive — S-398 Shape templates

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Room shapes as templates in `rules/shapes/` (parts with minimum widths in H, a turn, a mirror, facet shares) and their loader; the Cell order is the template's field; today's five draw exactly as before (rooms, worlds, 3000-draw identity and step 396's sweep unchanged); a sixth template added from data alone in a test | `9906daf2`, `a6e178c1` |

## Decisions

1. **Shape templates is step 398** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The template format** (task 1, `rules/shapes/templates.toml`, `generators/shape_templates.py`): a template is `description`, `turn` (`none` or `long_side`), `mirror`, `parts` and `facet`. A part is a core (a point, an axis-aligned segment or a rectangle) with a reach along u and v: `ellipse` and `diamond` (`at`, `radii`), `capsule` (`from`, `to`, `radius`), `rect` (`from`, `to`, `reach`), each with `min_width_h` (at least 4 H, the contract's `narrow`). Its field is 0 on the core and 1 a reach off it, round, diamond or square; the template's is the least of its parts'. A `Placement` (a flip across u and v, then quarter turns) lays it on the Box; today's comes from the room's random flip and the Box's long side (`Placement.today`), stage C's will come from ports. Parts stay axis-aligned so a turned template is the same data.
3. **Today's five draw exactly as before** (task 1): each field is the old `_score` to the last bit (the round field is `math.hypot`'s own algorithm over arrays; `np.hypot` differs in the last place at one point in six and would reorder tied grid Cells), and every random draw keeps its order. A hewn room's corner cuts stay the template's drawn `facet` shares (`cut`, an ell's `bite`), not cuts read off the parts' outline, which would move every hewn room.
4. **`outline.SHAPES` is read on first use** (task 1, a module `__getattr__`): the rule checker (`topology.ruleset`) imports `ai`, which imports `zone_spec` and so the Outline, so the templates can't load while `outline` does. `MIN_WIDTH_H` is a number for the same reason (`semantics` imports the Outline); a test holds it at `CORRIDOR_WIDTH_H + CLEAR_H`. An unknown shape name now raises (it drew as a blob).

## Follow-ups

1. **A hewn room ignores a new template's parts** ([P-5-289](../../OPEN.md#p-5-289)): `facet` cuts the Box's corners by drawn shares, so a T drawn hewn is a Box with cut corners. Stage D's first non-convex template wants the facet polygon cut from the parts' outline (today's five keep their shares).
2. **The topology rules' shape list is still code** ([P-5-290](../../OPEN.md#p-5-290)) (`generators/topology/graph.py` `SHAPES`, read by `ruleset.py`), so a rule can't fix a room to a sixth template, and `docs/TOPOLOGY_RULES.md` ("Wall styles", the `shape` field) names the five and doesn't describe `rules/shapes/`. Both are outside task 1's Owns.
3. **A sliver the default profile finds, already on master** (`sliver`, voronoi): `test_every_shape_holds_the_contract` at the default Hypothesis profile (not quick) drew blob, voronoi, h 21, w_h 22.125, aspect 1.8724345396465933, across, height_h 3, finish_t 0, doors N 0 / S 0.90625 / W 0.640625, slot (2.6875, 2, 0, 0), seed 62980: "finger of 4.8 u^2 at (-56.0, -139.8)". Master's code draws the same breaches (step 398 changes no room), so it is step 396's contract meeting a family it hadn't seen; it needs a pin or a fix in `_shave_fingers`, not a looser rule. The same finger as [P-5-288](../../OPEN.md#p-5-288).

# Archive — S-476 The "add one theme" test

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `83e0a9bc` | `tests/test_add_theme.py` and its made-up theme file `tests/fixtures/themes/made_up.toml`: a fresh process builds a zone with a theme that is one file in a folder named by `EQ_S3D_THEMES`; a strict expected failure until phase 4d step 6 |
| 2 | `5baba7e1` | The five walls between today's code and a passing test, each with the step that takes it down (Decisions 4 to 8), and what every table keyed by theme does for a theme with no row (Decisions 9 to 14) |
| 3 | this close | Trackers; P-9's `DESIGN.md` describes the test |

One merge into master: `bb11d627`. No code moved and no build changed. Batch 479, `8fb18a1b`, over `31277bf5`: gate 889 passed; full 8325 passed, 3 failed, all 3 passing alone (two re-pointed to another seed in that commit, one the known timing test). The batch's logs were not kept, so that commit is the record. It gives no xfailed count; the test is a strict expected failure and is not among the three failures, so it was xfailed.

## Decisions

Task 1, where the code differs from [`design.md`](design.md):

1. **The dropped name is not a wall of its own.** `ZonePlan.validate` ([`ai/schema.py`](../../../../../ai/schema.py), line 479) blanks a name that is not in `VALID_DUNGEON_THEMES`. Check 1 stops first on the same list; with the name in the list, check 2 passes with no other change. The design's known wall 1 is wall 1 below.
2. **How the driver reads the code.** `spec.materials` is a dict of `MaterialSpec`; the colour is `color` and the words are `description`. The gates are read as `_gates` in [`scripts/equiv.py`](../../../../../scripts/equiv.py) reads them: `generators.pipeline.judge_walk(result, spec)` and `analyzer.rof2check.check_eqg(result.eqg_path, spec, sidecar_path=...)`, each by its `passed`.
3. **The test does not check the file's `[[surfaces]]` rows.** The design lists five checks and none reads a recipe. Today the rows fall quietly: `made_up_floor` and `made_up_wall` resolve to the `fallback` recipe (`RecipeTable.resolve` in [`generators/textures/recipes.py`](../../../../../generators/textures/recipes.py), which reads [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) only). Step 3 moves the rows into the theme file; it should add a check to the driver that a surface's recipe is the file's (its `source` is not `fallback`), or the test passes with the rows unread.

Task 2, the walls between today's code and the driver exiting 0, in the order a build meets them (one classic dungeon, seed 7, the probe patching in its own process). With the five patches, all five checks pass: the zone builds and passes the walk gate and the format gate with no row in any table keyed by theme.

4. **Wall 1, check 1: "'made_up' is not offered".** `VALID_DUNGEON_THEMES` is a list written out in [`ai/schema.py`](../../../../../ai/schema.py) (line 39); nothing reads `EQ_S3D_THEMES`. The probe appended the name right after `import ai.schema`, before any module that copies the list was loaded (importing `ai.schema` loads `ai.expand` and `generators.semantics`, but not `generators.topology.ruleset`). Check 2 then passes. Taken down by step 6 (the list from the folder, each file's `place`), on step 3's loader.
5. **Wall 2, check 3: "purposes.made_up: found nothing, expected a [purposes.<theme>] table for every dungeon theme".** `parse_purposes` in [`generators/purposes.py`](../../../../../generators/purposes.py) (line 133), reached from `semantics.label_rooms` through `kind_types`, reading [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml). The probe wrapped `parse_purposes` to give the theme a copy of `fortress`'s table. Step 5.
6. **Wall 3, check 3, quiet: "spec.dungeon_theme is 'fortress'".** `ARCHETYPES` in [`generators/semantics.py`](../../../../../generators/semantics.py) (line 235) is a second reader of the purposes file, built when the module loads (`_purpose_tables`). `label_rooms` (line 924) takes the default Archetype for a name it doesn't have and writes that Archetype's name to the spec, so the zone becomes a fortress with no error. The probe added an Archetype under the theme's name, a copy of the default's, and the same for `_THEME_KIND_TYPES`. Step 5, with one thing its words don't say: the default row must keep the theme's own name, and must reach this import-time table as well as `parse_purposes`.
7. **Wall 4, check 3, quiet: "no material has the file's floor colour and words".** `_apply_materials` in [`generators/semantics.py`](../../../../../generators/semantics.py) (line 1197) reads `_THEME_PALETTES`; a theme with no row keeps the base materials. The probe added the file's colours and words to `_THEME_PALETTES` and `PURPOSE_PALETTES`. Step 3.
8. **Wall 5, check 4, quiet: "the water is 'dark_water', the file's is 'mana'".** `water_look` in [`generators/liquid_looks.py`](../../../../../generators/liquid_looks.py) (line 47) reads `WATER_BY_THEME`. The probe added the row. Step 4.

The tables keyed by theme that the plan's step 5 names, for a theme with no row:

9. **Doors:** [`rules/doors/themes.toml`](../../../../../rules/doors/themes.toml). `[themes]` (zones, kin) is read by no build, only by the rule editor's check (`load_door_themes` in [`generators/doors.py`](../../../../../generators/doors.py)) and a survey script: skipped. `[doorways]` falls to its `default` list (`doorway_material` in [`generators/transitions.py`](../../../../../generators/transitions.py)).
10. **Topology:** [`rules/topology/themes.toml`](../../../../../rules/topology/themes.toml) falls to its `default` entry (`ThemeMap` in [`generators/topology/ruleset.py`](../../../../../generators/topology/ruleset.py), line 312).
11. **Decor rooms:** [`rules/decor/rooms.toml`](../../../../../rules/decor/rooms.toml) `[weights.themes.<theme>]` is skipped (`themes.get(theme, ())` in [`generators/decor/rules.py`](../../../../../generators/decor/rules.py), line 181), and the theme takes no decor layer of its own (`layers_for`, same file).
12. **Lights:** [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml) is skipped in a build: `_lean_to_purpose` in [`generators/semantics.py`](../../../../../generators/semantics.py) leaves a room its own light. `purpose_light` (line 3135) indexes the table and would raise `KeyError`; only [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) calls it, so the brief of such a theme stops there (steps 5 and 8), not a build.
13. **Room purposes:** [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml) stops the build (wall 2), and its import-time reader renames the theme (wall 3).
14. **Scales:** [`rules/rooms/scales.toml`](../../../../../rules/rooms/scales.toml) `[themes]` is skipped (`self.themes.get(theme)` in [`generators/room_scales.py`](../../../../../generators/room_scales.py), line 95).

15. **Not in the plan: none found.** Every wall falls under one of steps 3 to 6. Two points the plan's words leave open are in decisions 3 (the surface rows are not checked) and 6 (the default row must keep the theme's name).

## Follow-ups

None. The five walls are the work of phase 4d's steps 3 to 6, not open items.

## Notes

- The `rules/` format at close (2026-12-23): no format change in flight. The newest commits to the format code (`generators/rule_registry.py`, `rule_schema.py`, `rule_refs.py`, `rules/_templates/`) are `8fc4e1bb` (2026-12-21, the stock catalogue leaves the rule editor) and `8c42de8b` (2026-12-20); `rule_registry.py` itself last changed on 2026-12-17 (`3a77600e`). The local copy of `origin/master` is at master's head (not fetched for this check), and the only local branch not merged is step 477's own.

- The probe ran one zone: a classic dungeon at seed 7, and `plan_to_spec` alone for a 24-room graph plan with the made-up theme as a District Purpose, which gave a spec with no error. No districted zone was built.
- Name tests that stop nothing here but still ask which theme it is (step 4's work): `SLIME_BY_THEME`, `ISLAND_THEMES`, `LAVA_THEMES`, and the names in `districts.py` and `ladder.py`.
- The probe's scratch folder was `F:\Dev Projects\eq_s3d-scratch\s476\`, not the card's `s476-2`.

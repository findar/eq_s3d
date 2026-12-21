# Archive — S-465 Props from asset packs

## What landed

## Decisions

1. **Phase 4b is step 465.** Expected merges: 5, one for each of tasks 1 to 5; at 10 the phase stops and reports.
2. **Stock doors go in the same switch as stock Props** (task 4), so the corpus is re-recorded once.
3. **It opened with phase 3's Godot look still waiting.** All of phase 3's code has merged and its fresh check passed; what the look can turn up is in `exporters/gltf`, which this step reads but doesn't rewrite.
4. **What a pack says of a model** ([`packs/__init__.py`](../../../../../packs/__init__.py) has the format): only its `kind` is needed. Its own if it says so, else its kind's from [`rules/packs.toml`](../../../../../rules/packs.toml): `mount`, `solid`. Its own, else the pack's or a plain default: `set`, `front` (which also settles the side to the wall: the one across from it), `condition`, `looks` (stock's `observed.zones`), `upside_down` (`hang`), `column`.
5. **What is measured from the mesh:** width, depth, height, `below`, `walk_in`, `collision` (from its solid share), `outline`, `column.points`, `wall_side.back`; the numbers agree with how the stock catalogue measured them.
6. **What the rules hold for a kind** (`rules/packs.toml`): its Category, a wall model's height (`over`; the rule gives the height of its middle), how deep its foot sinks (`foot`) and the least scale (`scale` p10). The mesh is loaded at its real size, so the usual scale is 1.
7. **What is gone:** `era`, `suits` (nothing read it), `use` (being in the manifest is yes), `confidence`, `why`, `reviewed` and `note`, stock's counts (`placed`: each model of a kind is as likely as the next), `observed.wall` and `wall_side.standoff` (a pack's model hangs with its back on the wall), `archive`, `wld` and `textures`. `animation` is always static: a skinned or animated file is refused.
8. **`open_ground` is `indoors = true` in the manifest**, and `scripts/check_pack.py` refuses a pack whose floor model would trap a player and doesn't say so. It calls `prop_catalogue.open_ground`, so task 5 moves that function before it deletes the script.
9. **`packs` hands out its own `PackModel`, not the decor catalogue's `Model`** (it may import only `model` and `scene`). `as_decor` in `tests/test_packs.py` turns one into the other, and placement runs on it unchanged; task 4 can lift it into `generators/decor`.
10. **The fixture pack is `packs/fixture/`**, written by `scripts/make_fixture_pack.py` and checked against it by a test. Its Sets are `neutral` (every kind and Mount the recipes ask for) and `goblin`; a kind's floor model also fills `raised`, as `MOUNTS_FILLING` has it.
11. **`Pick` and `HALF_TURN` live in `generators/door_model.py`** (task 3); `doors.py` re-exports them until task 5. `exporters.eq.model_ter` is how a build packs a scene model as a `TerFile` and its textures' files.

## Follow-ups

## Notes

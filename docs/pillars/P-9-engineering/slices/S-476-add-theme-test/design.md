# Design — S-476 The "add one theme" test

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `594e46e7` (2026-12-22, step 475 integrated).

## Where the plan and the code differ

The plan's words for this step are in [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), step 2. The code wins where they differ:

1. **A test that only builds would pass today.** The plan reads as if a made-up theme fails to build. It doesn't: `ZonePlan.validate` in [`ai/schema.py`](../../../../../ai/schema.py) (about line 479) blanks a `dungeon_theme` that is not in `VALID_DUNGEON_THEMES`, with no error, and the zone builds with no theme. So the test must check that the name is kept and that the file's own colours, words and water reach the spec.
2. **There is no theme loader to point.** The plan says the test "points the theme loader there". No loader, no `rules/themes/` and no way to name another folder exist until step 3. The test has to name the way now. It uses a setting, as packs do (below).
3. **Modules take the list when they load.** Six modules under `generators/`, [`server/app.py`](../../../../../server/app.py) and [`main.py`](../../../../../main.py) bind `VALID_DUNGEON_THEMES` with a `from ai.schema import` at their top; `_WHEN_TEXT` in [`generators/topology/ruleset.py`](../../../../../generators/topology/ruleset.py) (line 89) copies it into a tuple at import; and readers keep what they parsed (`_PURPOSES` in [`generators/semantics.py`](../../../../../generators/semantics.py)). A patch inside the test's own process would have to reach each of them, and would test the patch, not the loader ([`docs/LESSONS.md`](../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"). So the test builds in a fresh process.
4. **`rules/topology/themes.toml` already exists and is something else:** it maps a theme to its topology rule set. The new folder `rules/themes/` is a different thing with a near name. The test and the fixture say "theme file" for the new one only.
5. **The plan's counts have moved.** It counts a theme's name in quotes on 75 lines of 12 files under `generators/`; today it is 84 lines of 13 files (`semantics.py` 24, `districts.py` 18, `liquid_looks.py` 14, `ladder.py` 12, `layout.py` 4, `zone_spec.py` 3, and seven files with 1 or 2). It says eight files under `rules/` are keyed by theme; nine name a theme today, the template aside. Task 2 lists the ones a build stops at.

## The setting

The test names the temporary folder in the environment setting `EQ_S3D_THEMES`: one or more folders, separated by `os.pathsep`, each holding `<name>.toml` theme files. The loader reads them **as well as** the shipped `rules/themes/`, so the made-up theme joins the 12 shipped ones. This follows `EQ_S3D_PACKS` (`PACKS_SETTING` and `pack_folders` in [`generators/builder.py`](../../../../../generators/builder.py), about line 666).

The test never imports the loader by name: it sets the setting and starts a process. So step 3 is free to put the loader where the part map allows. `ai.schema` is in the `model` part, which may import no other part ([`scripts/parts.toml`](../../../../../scripts/parts.toml), `[parts.model]`), so a loader that `ai/schema.py` reads has to sit in `model` too.

Step 3 owns the loader. If it finds a better way than a setting, it changes the test's one constant and records the Decision.

## The made-up theme file

`tests/fixtures/themes/made_up.toml`, the first example of the format step 3 settles. The theme is `made_up`. Its fields follow what the plan's steps 3, 4 and 6 say a theme file holds, in plain TOML:

| Field | Value in the fixture | Plan step that reads it |
|---|---|---|
| `place` | a number above every shipped theme's, so `made_up` is last in the list | 6 |
| `[colours.floor]`, `[colours.wall]` | `rgb` (three numbers no shipped theme uses, so the test can find them) and `words` | 3 |
| `[liquids]` `water` | a liquid key that is not the default `dark_water` (for example `mana`); no `slime`, so the default holds | 4 |
| flags | none: every flag defaults to false | 4 |
| `[[surfaces]]` | three recipe rows (wall, floor, ceiling), copied from one shipped theme's rows in [`styles/texture_recipes.json`](../../../../../styles/texture_recipes.json) `materials` (each row has `surface`, `family`, `params`) | 3 |

The colour and words shape mirrors `brief.json`'s `colours` ([`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md)), which step 8 must write from these files. The file has no row in any table keyed by theme (doors, topology, decor rooms, lights, room purposes, scales): step 5's defaults carry it.

## What the test checks

`tests/test_add_theme.py` holds one test, marked `slow` (it builds a zone in a new process) and `xfail(strict=True, reason=...)` naming phase 4d step 6. It copies the fixture to `tmp_path / "themes"`, then runs a short driver with `subprocess.run([sys.executable, "-c", DRIVER], env=..., cwd=<repo root>)`. The environment is the test's own plus `EQ_S3D_THEMES`, less `EQ_S3D_PACKS` and `EQ_S3D_TEXTURE_PROVIDER`. The driver runs the checks in this order, prints the first one that fails as `check <n>: <what>` and exits non-zero. The test asserts exit 0 and shows the driver's output.

1. **Offered.** `"made_up"` is in `ai.schema.VALID_DUNGEON_THEMES`, and is its last entry.
2. **Kept.** `ZonePlan(name=..., zone_type="dungeon", layout="classic", dungeon_theme="made_up")`, validated, still has the name.
3. **In the spec.** `plan_to_spec(plan, seed=7).dungeon_theme` is `made_up`; one of `spec.materials` has the file's floor `rgb` and `words`, and one its wall's (`_apply_materials` in [`generators/semantics.py`](../../../../../generators/semantics.py), about line 1195, registers them).
4. **Its water.** `generators.liquid_looks.water_look(spec)` is the file's `water` key.
5. **Builds and passes the gates.** `ZoneBuilder(spec).build(output_dir=<tmp>)` returns, and the walk gate and the format gate pass, read as [`scripts/equiv.py`](../../../../../scripts/equiv.py) reads them (`_walk_verdict`, `_format_verdict`, about lines 417 to 437).

Nothing in the test or the driver patches a module, adds to a list or writes under the repository: that is what "one file, no code" means. Today it stops at check 1.

## The list of work

Task 2 finds every wall between today's code and exit 0. It works in a scratch folder (`F:\Dev Projects\eq_s3d-scratch\s476-2\`), on a copy of the driver that patches past each wall in its own process (never a tracked file), and notes the next one. Two are known from opening the slice:

1. `ZonePlan.validate` blanks the name ([`ai/schema.py`](../../../../../ai/schema.py), about line 479).
2. With the name appended to the list in the process, `plan_to_spec` stops in `parse_purposes` ([`generators/purposes.py`](../../../../../generators/purposes.py), about line 133): [`rules/rooms/purposes.toml`](../../../../../rules/rooms/purposes.toml) must have a `[purposes.<theme>]` table for every theme.

The archive's "Decisions" gets one line per wall: what stops, the file and function, how the probe got past, and which of steps 3 to 6 takes it down. A wall no step of the plan covers is said so, plainly: it is a finding for the lead before step 3 opens.

## Running the tasks

One step branch, `agent/s476`, from master. Task 1 commits the two files in one `Move:` commit. Task 2 commits only the archive. The lead merges the branch once (one merge per step) and the batch runs the gate and full tiers.

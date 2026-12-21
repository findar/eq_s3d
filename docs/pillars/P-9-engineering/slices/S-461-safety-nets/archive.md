# Archive — S-461 Safety nets

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Phase 1 is step 461.** Expected merges: 7, one per working task; at 14 the phase stops and reports.
2. **`server` is mapped too.** The plan names four folders; the server imports all of them, and its checks move into `app` in phase 7.
3. **`core` is a tenth part in the map.** The plan lets only `exporters.eq` import it, so the
   binary readers and writers need a name the checker can hold them to. `app`'s "all of the
   above" doesn't include it.
4. **Not all of `core/` is in `core`.** `core.env` and `core.paths` are `app` (settings, and
   keeping writes in the output folder). `core.eqg` is `exporters.gltf` while most of it is the
   GLB and sidecar writers; phase 3 takes those out, and what stays goes to `exporters.eq`.
5. **Splitting a module needs `--record-new`.** A recorded break is a pair of module names, so
   code moved to a new module brings its old breaks back as new ones. The commit that moves it
   records them and drops the old lines; one old break may become several.
6. **The corpus's lists are data in `scripts/equiv.py`,** each case with its reason (`python scripts/equiv.py list`). Fast: 34 cases, every zone type, both layout engines, the three wall styles, the tints, the four District relationships, a partial rebuild and a replayed edit. Full: those, 5 big zones, a 16-room ogre dungeon, 2 `generate_validated` runs (map files, one SQL export), [step 462](../S-462-client-proof/archive.md)'s 3 client builds with their exports, and 10 twins built with no install. The plan's "about 30" became 55 because a case takes about 5 s.
7. **The fast list's recorded time is 174 s** (the full list's 260 s), one process under the heavy lock. The 15% guard is a warning on the list's total, never a failure.
8. **The `.glb` is hashed by its bytes.** Three builds of every case agreed, as did fresh processes and other orders. Nothing recorded was unstable.
9. **Three things are kept out of the comparison:** the `.eqg` footer, the saved request's `took_ms` and `created`, and the sidecar's `format` block. The format verdict is recorded as passed or failed with the failed checks' names, so a check added to the gate changes no record.
10. **The odd seeds were searched for** by which generator functions a build enters. Still reached by no case: a ladder through a hatch, a corridor dug as a pit ramp (`geometry._layout_dug_ramp`), stepped corridors and corridor junctions. A move that touches those leans on their own tests.
11. **The three client builds are the ones the owner loads.** Each case's exported archive (entry by entry) and SQL equal the files step 462 made, so a result in the client speaks for the corpus.
6. **The push run is on Windows, not Linux, with `OPENBLAS_CORETYPE=Haswell`.** Measured on GitHub's
   machines over the 58 tests of six files that failed there: Windows as it is fails 7, with numpy's
   AVX-512 off 7, with OpenBLAS on its Haswell routines 0; Linux as it is 14, with Haswell 9. The
   Linux case of the card (paths by letter case) stays covered by the Pages build, which runs there.
7. **`requirements.txt` pins the versions the hashes were recorded with.** Its old pins were never
   the ones installed here.

## The gate pass rate (task 4)

Measured 2026-12-21 at `9d5fc909` by `python scripts/heavy.py run -- python scripts/gate_pass_rate.py`:
50 generates per zone type, every page control left alone (16 rooms, no dungeon theme, no Props), one
at a time. Generate `n` (1 to 50) draws its seeds from `random.Random(f"{zone_type}:{n}")`, so a later
run builds the same zones while the planner is unchanged.

| Zone type | Passed first time | Median | Worst |
|---|---|---|---|
| dungeon | 50 of 50 | 2.7 s | 10.2 s |
| city | 50 of 50 | 0.3 s | 0.6 s |
| wilderness | 50 of 50 | 4.6 s | 16.7 s |
| outdoor_dungeon | 50 of 50 | 6.5 s | 9.0 s |

"First time" is the first build; a Draw the quality meter refuses is never built, and isn't counted.
None failing in 50 still allows a true rate of about 1 in 17, and themes, Props and Districts are not in it.

## What the push run skips (task 5)

No EverQuest install is on GitHub, so every test below needs one and runs only here. None has a
fixture that could stand in for it.

116 tests: `test_build_order` 2, `test_climb_slick_survey` 1, `test_decor_bands` 1,
`test_decor_builds` 1, `test_district_decor` 7, `test_door_catalogue` 1, `test_door_models` 1,
`test_edit_route` 26, `test_edits_outdoor` 4, `test_edits_rebuild` 1, `test_edits_rooms` 3,
`test_edits_topology` 1, `test_eqmap` 1, `test_export_grounding` 4, `test_ground_blend` 1,
`test_ladder_survey` 1, `test_pfs` 1, `test_prop_catalogue` 2, `test_prop_import` 30,
`test_quality_route` 3, `test_site_placement` 1, `test_site_survey` 1, `test_survey_sky` 2,
`test_ter` 1, `test_ter_readers` 1, `test_terrain_dat` 1, `test_texture_profile` 1,
`test_texture_transition_survey` 1, `test_wld` 12, `test_zon` 2, `test_zonelist` 1.

## Follow-ups

## Notes

- **Shapes the corpus does not build.** A ladder through a hatch came up in none of about 4,100
  classic plans, and a corridor with a set number of steps in none of 285, so no case has one. Their
  own tests are the guard when the code that builds them moves. Pit ramps are in `dungeon_warren` and
  `dungeon_ogre` (four each), and two halls crossing in `dungeon_junction` (1 plan in 285). The walk
  gate refuses that zone for a gap in `corr_1`, so a generate would draw again; whether every
  junction does this was not looked at.

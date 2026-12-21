# Archive — S-461 Safety nets

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The part map (`scripts/parts.toml`) and the import checker | `8c42a36e` |
| 2, 9 | The equivalence corpus: 57 builds, 38 of them in the fast list, compared entry by entry and as whole archives | `e480ee0b`, `7903faae`, `135c0513`, `aa814a6b` |
| 3, 9 | The commit check and its hook | `85558663`, `aa814a6b` |
| 4 | The first-build pass rate per zone type: 200 of 200 | `9d5fc909`, `cbc152d5` |
| 5, 6 | The quick tier, the import, commit, lint and type checks on every push | `9d5fc909`, `4b08d56d`, `dafd451b`, `aa814a6b` |
| 7 | A fresh session's check of the phase | `c2c7e60c` |
| found on the way | A goblin tomb's passage wears one wall on both sides of a seam | `7a839af6` |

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
12. **The push run is on Windows, not Linux, with `OPENBLAS_CORETYPE=Haswell`.** Measured on GitHub's
   machines over the 58 tests of six files that failed there: Windows as it is fails 7, with numpy's
   AVX-512 off 7, with OpenBLAS on its Haswell routines 0; Linux as it is 14, with Haswell 9. The
   Linux case of the card (paths by letter case) stays covered by the Pages build, which runs there.
13. **`requirements.txt` pins the versions the hashes were recorded with.** Its old pins were never
   the ones installed here.

14. **What the phase check's holes became (task 9).** Closed: 1 (`generate_dungeon`, `generate_outdoor`
   and a new `server_dungeon` are in the fast list), 3, 5 (each archive's own hash, less its time), 6,
   7 (the push run checks the commits; `--amend` still gets past the hook alone) and 8. Left: 2, 4 and 9.
15. **Before phase 6 moves `layout.py`, the corpus needs cases for the functions no case runs** (hole 2:
   51 of 360, the `branching` topology and a raced District's halls first). Its first card.
16. **A move that touches a gate runs that gate's own tests too** (hole 4): the corpus sees a verdict
   change, not a check that stopped looking. Phases 3 and 7.
17. **The 15% speed guard stays a warning** (hole 9): other work on the machine trips it. The lead reads it.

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

### The phase check (task 7)

Run 2026-12-21 at `0bddd5e0` by a session that did none of the work. Every "Done when" clause passes.

| Clause | Command | Result | |
|---|---|---|---|
| Corpus, fast list, twice | `heavy.py run -- python scripts/equiv.py check --fast` | 35 of 35 the same both times; 177 s and 174 s of builds against 179 s recorded | pass |
| Corpus, full list | `heavy.py run -- python scripts/equiv.py check` | 56 of 56 the same; 267 s against 265 s | pass |
| Corpus can fail | `WALL_CAP` 3.0 to 3.01 in `generators/geometry.py`, then `equiv.py check classic_dramatic` | exit 1, naming the `.ter`, the `.glb`, two sidecar fields and the walk's face count; restored, exit 0. Over the fast list 3 of 35 cases saw it; four cases picked by hand saw nothing, so run the whole list | pass |
| Import checker | `check_parts.py`, clean and with `import generators.pipeline` added to `core/pfs.py` | exit 0; exit 1 with `NEW core.pfs -> generators.pipeline` | pass |
| Commit check | `check_commits.py rearch-phase-1-start..HEAD`, alone and with a throwaway `Move:` commit that changed `city_small.json` | exit 0 over 33 commits; exit 1 naming the commit (removed after). The hook refused the plain commit too | pass |
| Push run green on master | GitHub's public API, `tests.yml` | newest completed run is `e48b75d7`: success, 6177 tests, 0 failed. Only `0bddd5e0` (three docs files) has landed since; its run was still going | pass |
| Lint check | `lint.py`, clean and with an unused import and a wrong return type in `core/pfs.py` | exit 0 (0 new, 163 known); exit 1 naming both | pass |
| Pass-rate table | `gate_pass_rate.py --seeds 5` | 20 of 20 passed first time; medians 3.4, 0.3, 7.4 and 6.2 s, worst 15.8 s, in line with the table | pass |
| Batch gate and full runs | the 4 failures of the full run at `70ca9c78`, with `-n 0` | 4 passed. The two runs themselves were not repeated: `heavy.log` has the gate at exit 0 and the full run at exit 1. Since then only docs, the workflow, re-recorded pins and one corpus case changed, no product code, so no new full run is needed | pass |

**Holes in the checks,** the likeliest to hide a real breakage first. "Seen" means a planted fault passed.

1. **The fast list doesn't run the pipeline, the maps or the export, and no case runs the server.** Seen:
   with `generate_validated` or `export_build` raising at once, the four and two fast cases tried stay
   "same"; the full list's `generate_dungeon_bare` and `cp_city` catch them. `server/app.py` failing to
   import passes too. Lines run: `pipeline.py` 13% fast and 52% full, `server/app.py` 0%. `equiv.py` also
   puts a build together itself (`_factory`, `_build`), so where an old path stays beside a new one it
   can prove the old one while users get the new. Phases 3, 4 and 7 edit these files: run the
   `generate` and `cp_` cases before each of their `Move:` commits.
2. **A fifth of `layout.py` is run by no case:** 51 of its 360 functions, more than decision 10 and the
   note above say. Among them the `branching` topology on the classic engine (`_branched`,
   `_widest_fit`), a raced District's halls (`_apply_district_halls`, `_relax_district_halls`),
   `_last_breach` and `_add_return`. `geometry.py` misses 15 of 421. Phase 6 needs cases for these first.
3. **The import checker doesn't see a folder missing from `folders` in `parts.toml`.** Seen: a new
   top-level `scene/` that imports `server.app`, itself imported by `core`, exits 0. So does an import
   of `scripts`, or one by `importlib`. Phase 3 adds `scene`: list its folder in the same commit.
4. **A gate check that goes soft reads as "same".** Seen: the format gate's `pfs_reads` made to pass
   always. Only failed checks are recorded, by name, and one case in the list fails a gate. Phases 3
   and 7 lean on the gates' own tests for this.
5. **The archive is read back with our own reader, so its container isn't proven.** Seen: a wrong CRC
   polynomial, a wrong version field, entries out of CRC order and a missing `STEVE` footer are all
   "same". The first fails the quick tier; the second fails only a test that needs the install; the
   last two passed `test_pfs`, `test_rof2check` and `test_properties_core`. Comparing `bytes[:-4]` as well would close it.
6. **The checkers can be loosened in a `Move:` commit.** The commit check guards the fixtures only, not
   `equiv.py`'s lists and exclusions, `parts.toml` or `lint_baseline.json`. Seen: an empty fast list
   prints "0 of 0 cases the same" and exits 0.
7. **The commit hook misses two cases the range check catches:** changing a `Behaviour:` subject by
   `--amend`, and renaming a fixture out of the folder. The range check prints nothing on success, and
   a reversed range exits 0 as well. The push run doesn't run it, so it rests on the lead.
8. **`lint.py` exits 0 when mypy isn't installed** (seen: "18 old findings are gone"). mypy also skips
   the body of a function with no annotations. The push run installs mypy, so this is a local risk.
9. **The 15% speed guard only prints a warning;** the exit code stays 0.

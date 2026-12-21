# Archive — S-464 Remove the prompt layer

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The biome comes from the plan's fields; the AI texture provider and the packages it needed are gone | def953db |
| 2 | The generate route takes controls and the edit route takes ops; the page has one way to generate and an Edit section that lists the ops; a described version still builds from its saved plan | 303a6289 |
| 3 | The planners, the text reader for edits and their tests are gone; `ai/` holds the plan, its expansion and the edit ops | f0a70db7 |

## Decisions

1. **Phase 4 is step 464.** Expected merges: 2, the work and the phase check; at 4 the phase stops and reports.
2. **A controls build is always plains, with no tree density of its own** (task 1). A controls request filled only `ZonePlan` fields, and none of them names a biome; `resolve_biome` read the description alone, which was empty, so it answered `plains`, no swap and no trees, and the build's own default density applied. The word lists and both resolvers went. `BiomeSubstitution` and `WildernessIntent` stay: the build writes the sidecar of a saved spec with a swapped biome through them.
3. **The page's Edit section is a list of the ops** (task 2). Only words reached most ops from the page, so taking the box away would have taken the ops too. `/api/controls` `edit_ops` (`ai/edits.py` `listing`) names each op and what it asks for, and the page draws its fields from that. The two rerolls and "Use in zone" go through `/api/rebuild`, as before.
4. **What only words could ask for:** a step instead of a value (`delta`: "flatter", "more loops"; the edit route still takes it), several edits in one sentence (the page sends one op, the route takes a list), and a room named by what it is ("the crypt"; the list shows each room's type and role beside its id, and the route still resolves a role).
5. **A described version is built from its saved plan** (task 2). The trees, a swapped biome, the Sites' source and a substituted zone type aren't in the plan; they come off the version's saved spec into the next request's `landscape`, so planning it again keeps them. Its words stay in its request as a record.
6. **Fields that left the generate answer:** `mode`, `source`, `planner`, and `prompt` inside `plan`. `planner` and `plan.prompt` left the saved request. The edit answer and a sidecar's `edit` block lost `text` and `interpreter`; the versions listing still shows the text of an old edit.
7. **An old described link generates nothing.** It opens the Controls with one line saying why: a build from the defaults would look like the zone it asked for.

## Follow-ups

- **[P-1-59](../../../P-1-web-app/OPEN.md#p-1-59)**: the page has no topology control before a build.

## Notes

- `bark_description` and `leaf_description` in the vegetation kit are read by nothing now.
- `main.py --edit` takes an op since the merge (`9d04885d`): `--edit ZONE VERSION OP [KEY=VALUE ...]`.
- `python -m http.server` on Windows serves `.js` as text, so a Pages build served that way stays blank there; the workflow's Linux run is not affected.

### The phase check (task 4, at `295189c6`)

Every clause holds. The zones compared below are three saved ones, made from a description, copied out of `output/web`.

| Clause | Command | Result |
|---|---|---|
| The four files are gone | `ls ai` | holds: `edits.py`, `expand.py`, `schema.py` |
| The grep finds nothing | the plan's `grep -rnE`, over the whole tree but `docs/` | holds: no line |
| The full corpus passes | `python scripts/heavy.py run -- python scripts/equiv.py check` | holds: 57 of 57 the same, nothing re-recorded |
| Only `server_dungeon` changed | `git diff rearch-phase-4-start..master -- tests/fixtures/equiv` | holds: decision 6's fields, and the recorded seconds |
| The commits keep the rules | `python scripts/check_commits.py rearch-phase-4-start..master` | holds: 25 checked, 0 bad |
| The Pages smoke passes | GitHub's record of the Pages runs at `9d04885d` and `18fb8735` | holds: both succeeded (read, not rerun) |
| Gate and full runs | the batch logs at `18fb8735` | gate 889 passed; full 8227 passed, 1 failed: `test_y7_recipe_textures_add_at_most_2s`, a timing. It passed here run alone, so load is the likely cause |
| [S-464-Req-1](requirements.md#s-464-req-1) | greps for network calls and the three packages; `POST` of a `prompt` and of an edit `text` | holds: no call, no package; both answer 400 and say what to send |
| [S-464-Req-2](requirements.md#s-464-req-2) | the corpus; 56 good and bad requests to the generate and edit routes, before and after the phase | holds: every bound answers as before; only the words' answers changed |
| [S-464-Req-3](requirements.md#s-464-req-3) | the three zones, two rerolls and three edits each, by the code before and after the phase | holds: the same EQG and spec, byte for byte (13 builds), and the same 2 refusals by the gate; the exports answer 200 |
| [S-464-Req-4](requirements.md#s-464-req-4) | the built page in a browser on the local server | holds: a described link shows its line and sends no generate; a controls link builds; an edit applies, a refused one says why, undo works |
| `main.py --edit` | 17 calls on a copy, 15 of them wrong or odd | works; each error names the fault |
| The deleted tests | the diff of the changed tests; seven of the files run (267 passed) | no guard of code that remains was lost, none loosened. 13 plans that tests used to make from words give the same zone from the fields that replaced them (one differs only in its `sites_source` label) |

Holes, worst first. None fails a clause. At the close: 1 is filed (its `regions` and `mood` are left to the Element control, the rule sets and `add_region`), 2, 3, 6 and 7 are fixed, 4 but for `generators/builder.py` (step 463 task 7 holds it), and 5 but for `click`, which uvicorn needs.

1. **The page has no field for the plan's `topology`, `regions` or `mood`**, which words used to set ("a maze" gave looped, "flooded" gave water). `/api/generate` still takes all three, but `/api/controls` doesn't list them, though the 400 for a description sends people there. Decision 4 leaves this out. What softens it: a dungeon can take a rule set, `set_topology` and `add_region` work afterwards, and in the four wordings tried the Element control gave the same regions as the words.
2. **[P-7-Req-2](../../../P-7-engaging/PLAN.md#p-7-req-2) still promises topology "by a control or by words"**, and the page has neither at generate time (only the edit).
3. **Docs that task 5's card doesn't name** still speak of prompts or planners as current: `AGENTS.md` lines 42 and 63, `docs/pillars/README.md` (P-1 and P-6 rows), P-1 `PLAN.md` line 30, P-5 `DESIGN.md` lines 35 and 237, P-7 `PLAN.md` line 34 and `DESIGN.md` line 82, `LOOKS.md` lines 154 and 2240, `docs/DECOR_RULES.md` line 4, `docs/TOPOLOGY_RULES.md` line 5. [P-1-56](../../../P-1-web-app/OPEN.md#p-1-56) is an open item about a prompt.
4. **Comments and help that are wrong now:** `scripts/material_test_zone.py` offers `--textures ai`, which is refused; `rules/topology/linear.toml` line 4 says prompt words pick it and names a deleted file; `generators/builder.py` lines 10 and 107, `generators/wall_styles.py` line 10, `analyzer/extractor.py` line 6, `analyzer/style_builder.py` line 7.
5. **Unused, and older than the phase:** `prompt_toolkit` and `click` in `requirements.txt`, `VIEWER_PORT` in `.env.example`.
6. **`--edit ... widen_room op=remove_room` runs `remove_room`**: a parameter called `op` replaces the op (`main.py` `_edit_op`).
7. `test_web_panel.py`'s described-link test cites S-464-Req-2 and means S-464-Req-4.

Not checked: the live Pages site in a browser, and a saved described zone with its own trees or a swapped biome (none is on disk; a unit test covers it).

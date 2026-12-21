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

## Notes

- `bark_description` and `leaf_description` in the vegetation kit are read by nothing now.
- `main.py --edit ZONE VERSION TEXT` still sends words, so it exits 2 with the route's "send ops". It needs an op argument or to go; `main.py` belongs to S-463.
- `python -m http.server` on Windows serves `.js` as text, so a Pages build served that way stays blank there; the workflow's Linux run is not affected.

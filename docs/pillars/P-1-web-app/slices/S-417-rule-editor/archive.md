# Archive — S-417 Rule editor

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Rule schemas and routes: Rule schemas and the rule routes; Rule saves keep the file's line endings; check returns data | `74478d0c`, `aa830aca` |
| 2 | Rule editor page: The rule editor page | `7b669264` |
| 3 | Acceptance section: Acceptance section for the rule editor | `2735bb86` |
| 6 | A save you can see: Rule editor: a save you can see, and a failed save that says why; S-417 task 6 done: the 417.3 look names the new save sign | `43e20686`, `d146995f` |
| 4 | The look: passed 2026-12-23 | — |

## Decisions

1. **Rule editor is step 417**. Opened from open items whose files no step in flight owns.

2. **A form's edit is written into the file's text in place, not re-serialised** (task 1). There's no
   comment-keeping TOML writer in the environment (no `tomlkit`, and `requirements.txt` isn't this
   step's), so `rule_schema.apply_data` diffs the form's data against the file and rewrites only the
   values that changed, by position: a no-change save is the same bytes, and only a comment inside an
   edited value (a multi-line array) is lost. A text save takes the file's own line endings.
3. **A check stages a copy of the file's folder and runs its own loader there** (task 1), so a
   cross-file loader (decor's layers and tags, the walls with the transitions) checks the edited file
   with its neighbours, and a check never touches `rules/`. Files come from the loaders' own paths.
4. **Forms for the room recipes and the room Scales; every other checked rule file as text** (task 2).
   The recipe's `themes` is a pick of the dungeon themes plus any already written: its loader takes
   any name.

## Follow-ups

1. Forms for the other families (transitions, wall styles, shape templates, topology rule sets,
   decor, sites): they open as text, checked by their loader. Topology files hold arrays of tables
   (`[[...]]`), which the in-place writer refuses, so their form needs that first ([P-1-54](../../OPEN.md#p-1-54)).
2. `rules/doors/themes.toml` and `rules/lights/districts.toml` have no checking loader, so the editor
   doesn't list them; a checker for each would let it ([P-1-55](../../OPEN.md#p-1-55)).

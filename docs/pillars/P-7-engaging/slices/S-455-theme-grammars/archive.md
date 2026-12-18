# Archive — S-455 A grammar per theme

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **A grammar per theme is step 455**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 2, after step 372's graph layer ([step 454](../S-454-graph-tags/tasks.md)). Tomb, mine delve and fortress first ([step 390 decision 3](../S-390-layout-review/archive.md#decisions)); the other themes keep their sets.
2. **A base set per motif, not a layer** ([design](design.md#a-base-set-per-motif-not-a-layer)). A layer only adds rules and weight, and can't change the start graph or the stage shares, so a tomb layer can't grow fewer loops than `classic_eq` and a fortress layer can't start from a courtyard. The sets are named for their motif (`tomb`, `delve`, `fortress`) so other themes can take them later. Every dungeon base set carries the big-race rules, the `swim` and `hidden` chances and `way_in`, held by a test.
3. **Rooms are named by kind and node tag** ([step 372 decision 5](../S-372-rule-features/archive.md#decisions)): no `type` key. The tomb and the mine delve need nothing new; the fortress adds the `courtyard` tag and one purpose entry (a `battle_arena`).
4. **The bands come from the stock zones each motif is read from** ([design](design.md#the-three-motifs-in-graph-terms)), as dry-run means over seeds 0-39 at 30 rooms, with the motif's direction against `classic_eq` at 16 and 30 rooms. The mine delve has no stock mine to read; its bands put the route's Level changes near the top of stock's spread and above the tomb's.
5. **"Branching" words name no rule set** ([S-455-Req-4](requirements.md#s-455-req-4)): since step 432 branching is the engine's fork pass, so a branching prompt keeps its theme's set. This moves branching prompts on the `warren` and `cave` themes, which grew `classic_eq` before.
6. **The band measures live in `scripts/topology_rules.py` (`band_measures`)**, which `dry-run` prints and `tests/test_theme_grammars.py` reads, so an author and the test read one set of numbers. Each grammar task drops its theme from the test's `PENDING` and adds its file to `GRAMMARS`' checks by landing it. The graphs are checked legal as grown, before `deep_to_far_end`: the move can leave a `swim` or `hidden` edge the only way to the new deep end (11 of 80 `classic_eq` graphs, seeds 0-39 at 16 and 30 rooms), which the layout's own guard answers (`layout._choose_shafts`).

7. **The tomb's trunk is 0.14 of the rooms, not a third, and it rings twice** (task 2). The ring's rooms sit on the route, so with a Ring stage of 0.16 (one ring where it fits, two from 22 rooms) the route is 0.405 of 30 rooms from a trunk of 0.14, and the long hall with its two crypts grows in the Crypts stage (a 16-room trunk of that hall alone had no stair down, too little height for the quality gate); one ring left the dead ends past the quality gate's 0.45 at 24-28 rooms. Crypts are two rooms (a medium hall, a small room behind it) and never hang off a crypt (only large halls and chambers take one; the ring's and the crypts' halls are medium, the gallery a lair), and the start graph puts an antechamber before the vault, so no crypt runs past the vault: `deep_to_far_end` moves nothing in seeds 0-39. Task 3's delve must beat the tomb's route Level changes (1.6 at 16 rooms, 3.2 at 30) and, at 30, its farthest off the route (2.0). The fixture of `tests/test_edit_interpreter.py` names `rule_set = "classic_eq"`, which builds its tomb byte for byte as before: a tomb on its own set has an ossuary in every crypt, never the one the fixture reads. Outside the task's Owns: `tests/test_edit_interpreter.py` and `tests/test_rule_preview.py` (a tomb no longer layers onto `classic_eq`), `scripts/record_rooms.py` (the re-recorded seeds) and `tests/test_decor_builds.py` (the TOMB golden).

## Follow-ups

## Notes

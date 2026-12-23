# Archive — S-479 Structure for ribbed and coffered vaults

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `bba97494` | `generators/textures/structure.py` gives a structure for a ribbed and a coffered vault: its pieces, and five arrays saying where its ribs or rails and its bosses are; the format document names them |
| 2 | this close | Trackers; P-9's `DESIGN.md` lists a ribbed and a coffered vault among the textures that have a structure |

One merge into master: `56a33283`. The code commit is a `Move:`; `check_commits` over the merge: 4 checked, 0 bad, and no change under `tests/fixtures/equiv/`. No build changed. The lead's batch over master `f84b49e8` (2026-12-23), which holds the merge: gate 889 passed, 10 xfailed; full 8442 passed, 3 failed, 11 skipped, 19 xfailed. The three failures passed alone on `0fb1bcf1` (3 passed) and none is this slice's: a deadline in `test_eqmap.py::test_parser_tolerance`, the known timing test `test_y7_recipe_textures_add_at_most_2s` ([P-9-46](../../OPEN.md#p-9-46)), and a stale generated table in `test_flow_scripts.py::test_repo_tables_are_current`, which merge `0fb1bcf1` refreshed. The full corpus at `0fb1bcf1`: 47 of 47 cases the same.

## Decisions

- **Where, not how high** (task 1): the brief says where a rib's middle line and a boss's middle are, and three widths. How far a rib stands and its shape are the art tool's.
- **Only a vault of mouldings has the five arrays** (task 1): they are written after the eight every file has, so no other texture's file changes and a reader that knows only the eight still reads every file.
- **A ribbed vault's pieces run under its ribs** (task 1): the web's courses are given across the whole tile, for a tool to draw a ground and raise the ribs over it. A coffer is one piece with no joint.
- **A doorway sheet has no structure** (task 1): it is a pack picture with no recipe, so there is no layout to give. An art tool lays it by its own rule.

## Follow-ups

## Notes

- Over the 12 dungeon themes and no theme (2 seeds), 47 of 92 slots have a structure (counted again at the close), up from 45: the fortress's ribbed vault and the wizard's lair's coffered one. Without one: cave rock 23, liquid 13, doorway sheet 4, trim 2, bones 2, ice 1.
- No file under `tests/fixtures/brief/tomb/` changed: the tomb's ceiling is a barrel vault.
- The art pipeline already raises ribs and bosses from these arrays (procedural-asset-pipeline `167e000`).

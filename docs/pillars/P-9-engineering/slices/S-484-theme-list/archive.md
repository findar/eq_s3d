# Archive — S-484 The list of themes comes from the theme files

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): the list and the test's mark change in one commit, since a strict expected failure that starts passing would fail the full run between two commits; readers keep importing the one list by its name; `tests/conftest.py` drops `EQ_S3D_THEMES` so the suite always tests the shipped themes; `scripts/grid_score.py` keeps its own order; `_SHIPPED` stays as the one written pin of the shipped names and order; comments naming `ai/schema.py` stay; the Pages proof is a test of the bundle's file rules, not a built bundle; a theme file added while a process runs shows after a restart.
2. How the list is built (task 1). `ai/schema.py` imports `themes` from `ai.themes` (as `_theme_files`) and `VALID_DUNGEON_THEMES = [t.name for t in _theme_files()]`: the shipped folder's files, then each folder `EQ_S3D_THEMES` names, by `place` then name. It is a `list`, one object, taken once when `ai/schema.py` loads; no reader was edited, and each gets it through its own import. No theme's name is in quotes in `ai/schema.py`. For the shipped files it is the 12 written names in the written order: the scratch script's 17 sections (the list, `_WHEN_TEXT["theme"]`, the editor's names and pick lists, the server's listing and words, the command line's choices and help, the purposes' themes, `ARCHETYPES`, `PURPOSES`, the two scripts' copies) are the same before and after. No read under `ai/`, `generators/`, `server/` or `main.py` draws from the list by position: each is a membership test, a pick list, a set of allowed names or a message (the commit body lists them).
3. What the mark's removal proved (task 1). `tests/test_add_theme.py` lost its strict expected-failure mark in the commit that built the list, with two docstring sentences reworded and no line of the driver or the test's body changed. It passes as written (1 passed; the driver prints "all 6 checks passed"): a made-up theme that is one file in a folder the setting names is offered, last, kept by a plan, carried by the spec, drawn with its own recipe rows, has its water, slime, wood and neighbour, and builds and passes the walk gate and the format gate, with no patch. `git grep made_up` finds no line outside `tests/`. Wall 1 of the step 476 archive is down, and it was the last.
4. The pin of the shipped themes (task 1). `_SHIPPED` in `tests/test_theme_files.py` moved up, still written once: the test of the shipped files now holds their names, by `place`, to `_SHIPPED` and their places to 10, 20, ... 120, and holds `VALID_DUNGEON_THEMES` (a `list`) to `themes()`'s names. A shipped file whose `place` moves fails there by name.

## Follow-ups

## Notes

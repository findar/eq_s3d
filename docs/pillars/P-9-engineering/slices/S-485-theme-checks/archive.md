# Archive — S-485 Checks that keep themes in their files

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): no theme's name is left in code to move, so the step is three checks. The phase's "no theme name under `generators/`" is read as: the check exits 0 and every recorded line is another thing's name (a style profile, a room type, a typed word) with its reason; the profile tables and the room type `warren` are not renamed. A name is a whole string constant, found with `ast`; example text in error messages, comments, `scripts/`, `tests/` and `web/src/` are not checked. The check covers every module of the part map plus `main.py`, takes the names from the stems of `rules/themes/*.toml`, and its recorded list is hand-written with a required reason and a count that fails both ways. Task 1's commit has a plain subject, since the commit check refuses a `Move:` that changes a checker. The surfaces test pins the 15 fallbacks by name; writing their rows is not this step (P-5-407 does it for four themes). The mesh test reuses the existing pair of builds.

## Follow-ups

## Notes

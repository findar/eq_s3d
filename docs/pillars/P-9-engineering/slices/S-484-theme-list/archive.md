# Archive — S-484 The list of themes comes from the theme files

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): the list and the test's mark change in one commit, since a strict expected failure that starts passing would fail the full run between two commits; readers keep importing the one list by its name; `tests/conftest.py` drops `EQ_S3D_THEMES` so the suite always tests the shipped themes; `scripts/grid_score.py` keeps its own order; `_SHIPPED` stays as the one written pin of the shipped names and order; comments naming `ai/schema.py` stay; the Pages proof is a test of the bundle's file rules, not a built bundle; a theme file added while a process runs shows after a restart.

## Follow-ups

## Notes

# Archive — S-486 The brief reads the theme files

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): `colours` gives every role a theme's file lists; `brief.json` gains nothing else from the file in this step; every look is named from what drawn rooms asked for, with each choice their roles could pick, not from the rules alone (that would name ice and lava in a tomb's brief); an entry no sampled build drew is marked `drawn: false`; a doorway frame is named where a door room was drawn, first candidate only; an undrawn wall's frame and carved tiles are not made; the two new functions are public in `generators/materials.py`; `--seeds` stays 8; task 3 is a `Move:`, as the four earlier commits that changed this fixture without changing a build were. The plan's "the fixture from step 1 comes out the same" is read as: task 1 edits nothing under `tests/fixtures/brief/` and the fixture test passes on it.

## Follow-ups

## Notes

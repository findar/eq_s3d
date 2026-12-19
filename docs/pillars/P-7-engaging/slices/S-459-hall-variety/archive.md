# Archive — S-459 Halls that vary

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Halls that vary is step 459**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 7, the last of the eight.
2. **Hall length and adjoining are per theme, in its `themes.toml` entry** ([design](design.md#hall-length-by-theme)); an unthemed zone is left as it is.
3. **The run's separation floor holds a hall near 5.5 H** (6.6 H for a warren's goblins): a `hall` under about 0.35 shortens nothing more, so wizard_lair (target 3) and warren (target 5) sit at the floor at 0.35, and adjoining (task 2) is what takes them shorter.
4. **The cave keeps `hall` 1 for now.** At 0.4 (10 H), HALL_MAX caves redraw their graph and an angled entry line meets another corridor (`test_hall_length`, seed 473448209): the bearing placement's own fault at a shorter run, which a theme value must not paper over.

## Follow-ups

## Notes

- Medians at seeds 1-16, 30 rooms, moderate (H, before → after): wizard_lair 9.2 → 6.0, tomb 8.8 → 6.2, temple 9.3 → 6.1, corrupted_sanctum 9.3 → 6.0, warren 9.8 → 6.8, fortress 9.1 → 7.4, war_city 9.2 → 7.5, ice_keep 9.1 → 7.5, mine_delve 8.6 → 12.0; sunken_ruin 8.8, lava_forge 9.1, default 8.8 and cave 18.7 as before.

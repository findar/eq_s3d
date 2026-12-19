# Archive — S-459 Halls that vary

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Halls that vary is step 459**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): [step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 7, the last of the eight.
2. **Hall length and adjoining are per theme, in its `themes.toml` entry** ([design](design.md#hall-length-by-theme)); an unthemed zone is left as it is.
3. **The run's separation floor holds a hall near 5.5 H** (6.6 H for a warren's goblins): a `hall` under about 0.35 shortens nothing more, so wizard_lair (target 3) and warren (target 5) sit at the floor at 0.35, and adjoining (task 2) is what takes them shorter.
4. **The cave keeps `hall` 1 for now.** At 0.4 (10 H), HALL_MAX caves redraw their graph and an angled entry line meets another corridor (`test_hall_length`, seed 473448209): the bearing placement's own fault at a shorter run, which a theme value must not paper over.
5. **An adjoining link is a plain one, centred** (task 2): no tag at all (never a Bridge, drop, water column, hidden wall, breach or threshold), `any`/`level` relation, not the entrance's, one Level, its spacing draw in the lowest `adjoin` of its range (`embed.adjoin_pairs`). The far room sits centred on its partner's wall (share 0) and the doors stand on the shared span's line (`_straight_across`), so the throat is the cave's straight short corridor; an Envelope or jittered build reads no `adjoin`.
6. **A type's ceiling mood goes with the type** (task 6): a climax moved after the build (`_climax_to_far_end`, when the relays don't hold) takes the boss type's ceiling over its old type's, and the room it left its new type's (`semantics.retype_ceiling`, inside the band and a slab under what stands over it).
7. **A short-hall build holds its way in and moves a crossing link round** (task 7): a theme with `hall` under 1 (no Envelope) places its entrance's way in as a room of its own, 3 corridor widths square, on no Level, linked to the entrance alone and dropped after the springs (`embed.way_in_room`); Job B then moves a link whose corridor crosses a third room round it before splitting it, as a raced zone does (S-412, `LayoutGenerator._short_halls`). A short run leaves no gap between rooms for a corridor or the entryway to pass. Repelling unjoined rooms at the plain run fixed the links too but lengthened every changed theme's median hall by 1.1-1.8 H. Its card's 0.3 H window on the medians holds for every theme but wizard_lair, 0.45 H shorter than task 1's (0.3 of it from task 2's adjoining): shorter is the slice's way, so it stands.

## Follow-ups

## Notes

- Medians at seeds 1-16, 30 rooms, moderate (H, before → after): wizard_lair 9.2 → 6.0, tomb 8.8 → 6.2, temple 9.3 → 6.1, corrupted_sanctum 9.3 → 6.0, warren 9.8 → 6.8, fortress 9.1 → 7.4, war_city 9.2 → 7.5, ice_keep 9.1 → 7.5, mine_delve 8.6 → 12.0; sunken_ruin 8.8, lava_forge 9.1, default 8.8 and cave 18.7 as before.
- Task 2's walk sweep (seeds 1-16, 16 and 30 rooms, one build each): fortress and warren 32/32, wizard_lair 31/32, temple and tomb 29/32. All seven failures are an open seam at a shaped room's wall corner, none at a throat; adjoining off, tomb, temple and wizard_lair seeds 17-48 fail it 5/96 (2 of them a ZeroDivisionError in `geometry._wrap_reveals`), on 3/96. The gate redraws those builds.
- Goblin seed 1815 has a junction whose corridors leave a gap at the crossing square; the gate rejects it, so `test_junctions` takes 2237, the first seed after 1610 the gate walks.

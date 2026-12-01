# Archive — S-62 District looks

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **District looks is step 62** (the user, 2026-11-30: "Keep on going"). Opened from open items whose files no step in flight owns.
2. **Each Purpose has its own light** (task 1, `902fcdb9`): `rules/lights/districts.toml`. A District room takes its Purpose's hue and saturation at its own level. Two lights read alike under 30° of hue AND under ×1.4 in level (`semantics.lights_alike`). A condition now fades toward grey at its own hue, not toward cold. The layout reruns the Threshold light rule on its final Thresholds.
3. **A District's boss room is its climax** (task 2, `d6de7892`): the climax role takes its Purpose's climax type before the room's kind does. A `deep` room that is not a climax takes the arc at its depth. The rng stream is unchanged.

## Follow-ups

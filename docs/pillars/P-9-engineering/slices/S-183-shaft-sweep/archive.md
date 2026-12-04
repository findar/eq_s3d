# Archive — S-183 Shaft sweep

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The shaft sweep shares each seed as its own result, so the summary never builds a config alone: the file alone with `-n auto` 139 to 106 s | `a653c8ca` |

## Decisions

1. **Shaft sweep is step 183** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The shaft sweep's shared results are one key per seed** (task 1). A piece reads its config's
   20 seed keys; the summary reads all 160, seed by seed, last config first. Run together they
   each take the next seed nobody started, so the summary shares a config with its piece rather
   than building it alone. Same assertions. File alone, `-n auto`, three runs: 133.6 / 143.1 /
   139.4 s → 105.9 / 105.6 / 107.4 s; the summary 122-132 s → 95-98 s, now as long as the
   longest piece (`outdoor_dungeon-30-0`, 93-96 s). The build log counts 0 builds both ways
   (the file calls `plan_to_spec` and `build_mesh`, not `ZoneBuilder.build`).

## Follow-ups
- **The shaft file's floor is its slowest config** (task 1): `outdoor_dungeon-30-0` takes
  about 95 s of the file's 106 s alone. Sharing its seeds didn't shorten it, so its time is
  probably a few slow seeds' `plan_to_spec`. Not measured per seed.

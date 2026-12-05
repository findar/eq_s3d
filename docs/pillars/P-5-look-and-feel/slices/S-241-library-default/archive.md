# Archive — S-241 Library default

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `library` is the default for every zone type: a surface draws its pack texture first, then its recipe, then a Placeholder; only texture entries moved (TER, ZON, models byte-identical), the goldens recaptured | `214d8b62`, `b618e997` |

## Decisions

1. **Library default is step 241** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The default is the `library` rules** (task 1). `factory.get_provider` now tries the library pick first for every surface class unless the mode is `placeholder`, then the recipe, then a Placeholder; so Default and `library` draw the same, and a surface with no pick keeps what it drew (the sky, `city_ceiling`, its recipe; `wild_lava` its Placeholder). `recipe` (`procedural`), `placeholder`, `ai` and the env override are unchanged.
3. **Owns widened to the build goldens the default moves** (task 1), checked first by building each before and after: only room `.dds` entries differ; every TER, ZON and model is byte-identical. Recaptured: `tests/test_layout_engine.py` (dungeon, dungeon_flat, temple_locks, city, outdoor_dungeon; `WITH_INSTALL` temple_locks, outdoor_dungeon; Zone_Specs and wilderness unchanged), `tests/test_door_models.py` (`GATED`), `tests/test_decor_builds.py` (`TOMB`), `tests/test_site_builds.py` (STEP9 od 3, STEP10 od 1001), `tests/test_walls_mixed.py` (`NAMED`, all three). Tests that pinned recipe as the default now pin it under Recipe (`test_texture_conformance.py`, including the Y7 time budget) and Default as library (`test_texture_control.py`, `test_library_textures.py`).

## Follow-ups

- **The Textures labels still say "painted rooms".** `web/index.html` (both Textures boxes' titles and the comment above `group-textures`) and `main.py`'s `--textures` help describe Default as "painted rooms, library ground"; it is now the library wherever it has a pick (the same as Library). Left for after step 238, which owns those files now.

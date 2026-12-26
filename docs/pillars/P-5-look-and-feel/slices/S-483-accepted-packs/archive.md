# Archive — S-483 Accepted art packs, shown on the site

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `32d471a3` | A committed pack is asked for by name in a build (`builder.asked_pack`) and on the command line (`--pack`) |
| 2 | `7b6843a9` | The request's `pack` field, saved with the build and listed by `/api/controls` |
| 3 | `73fa2d19` | The page's Art pack control and the link key `pack` |
| 4 | `10599f90` | [`scripts/pack_ledger.py`](../../../../../scripts/pack_ledger.py): which accepted pictures are stale, held by a test |
| 5 | `2be7f649` | How many of a theme's surfaces a pack paints, and its route |
| 6 | `13875d04` | The page `baseline.html` that shows it, one row a theme |
| 7 | `340972ee`, `7e9331d8` | The deploy's paths, and the smoke run's two pack checks, on by default |
| 8, 9 | `7f7439d6`, `833d17a5` | The look at a painted zone on the site; it passed, and a doorway's two sides became task 11 |
| 11, 12 | `c67809b7` | A stone doorway's two sides step alike; its look passed |

Merged in `7fc1fb30`, `5bc8df59`, `54aec35e`, `f11879fb` and `3f913337`.

## Decisions

1. The lead's rulings at opening (2026-12-23): an asked pack holds for the spec as well as the pictures, since that is what a default pack will do and three themes' bands show only then; one pack name per build (`pack=`); only committed packs with `[textures]` and `may_commit = true` are offered; the asked pack goes before the environment's; the setting is a request field like `textures`, so `ai/schema.py` is untouched; the staleness check draws 16 seeds a theme and makes the pipeline's fingerprint again here, with the recipe in `docs/BRIEF_FORMAT.md`; a deliberate change is cleared by releasing the pack again or taking the stale picture out in the same commit, never by a list of allowed stale pictures; the baseline is counted live from the spec on its own page; the bundle is not trimmed here. The slice opens above Priority 3's look limit on the owner's decision of 2026-12-23 and adds one look.
2. The setting's name is `pack` at every layer. In a build: `builder.asked_pack(name)` (a context manager; None or "" asks for none), with `builder.offered_packs()` the names and `builder.asked_pack_name()` the one asked now. It must wrap the spec (`plan_to_spec`) as well as the build. Inside it `pack_folders()` answers `PACKS_HOME/<name>` first, then what it answered before. On the command line: `main.py generate --pack <name>`.
3. The request field is `pack`, at the top of the `/api/generate` body. It is saved in `<name>.request.json` only when one is asked, and the warm key carries it only then. `/api/controls` lists the names as `pack: {values, default: ""}` (no `zone_types`). The versions listing always has `pack` ("" for none).
4. The answer carries `pack` only when one was asked; an unasked answer has no `pack` key. A plain "" field changed the corpus case `server_dungeon` (the answer is recorded field by field), so the empty value is left out (`Field(exclude_if=...)`). A reader of the answer (tasks 5 and 6, the page) treats a missing `pack` as none.
5. On the page the control is `<select id="pack">` in the Textures group, filled from `/api/controls`; the link key is `pack` (`address.ts` `TOP_KEYS`, `TOP_FIELDS`), and `address.ts` `packField()` gives the request's field. The control applies wherever Textures does (`main.ts` `applies`).
6. Cards 1 to 3 said the older tests pass with no test changed. That was wrong: `tests/test_hygiene.py` holds allowlists of the generate options and the page's control ids, and `tests/test_cli_controls.py` maps every `/api/controls` list to a Controls field. The lead widened Owns: tasks 1 and 3 add one allowlist entry each to `tests/test_hygiene.py`, and task 2 checks the `pack` list against `--pack` in `tests/test_cli_controls.py`.
7. The baseline is counted from the zone's mesh, not from its spec alone (design question 10 said the spec). At seed 1 four themes' builds name materials their spec does not: a covered floor and a drop's sill join the spec while the mesh is laid, and a railed well's clear panel (`rail_clear`) is the mesh's alone. `pack_baseline.row` lays the mesh as `ZoneBuilder.build` does (ladders, liquid looks, texel densities, the backend), with nothing drawn, placed, gated or written: 0.1 to 1.3 s a theme beside a plan of 0.5 to 2.7 s. The slow test holds the row to each build's Texture_Manifest. This is short of "12 builds in the page", so the page's design stands; it is the lead's to overrule.
8. A row counts every Texture_Manifest entry that is not the trees', Structures', Props' or ladders', as card 5 says. So liquids and `rail_clear` count as not painted, though no pack will paint a clear panel. Today: 59 of 76 over the 12 themes.
9. The pinned zones: 12 rooms, seed 1 for every theme (`styles/pack_baseline.json`, `seeds` empty): all 12 build with `painted_all` and pass both gates at it. The route's answers: `{pack, rooms, themes}`, and a row `{theme, controls, seed, pack, painted, not_painted}`. The page's rows are `#rows tr[data-theme]`, a counted row has `data-painted` and `data-surfaces`, its count is `td.count` ("N of M from the pack") and its link `a.build`; the smoke run reads those.
10. Task 7's two smoke checks run by default; `--no-pack-checks` leaves them out. They were first written switched off, so an unrun check could not hold a deploy, and were turned on once both had passed under the script and each had been seen to fail (7e9331d8). Each waits at most 600 s (`PACK_WAIT`), so both running out still leaves the deploy's 40 minutes room to say what failed. The proof was on Windows with the real graphics driver; the first deploy is the first run on Linux.
11. No allowlist in an older test needed an entry for tasks 5 to 8: the quick tier passed with no existing test changed. The viewer's "Art packs" button has no id on purpose.
12. The staleness check (task 4): over 24 seeds the largest seed at which a theme first names a pack picture is 12 (the warren and the corrupted sanctum), and `SEEDS` in `scripts/pack_ledger.py` is 16. Both sides take the keys of `DESCRIBES_ONLY` (`drawn` today) out of a `slots.json` entry before hashing it; a key joins that list only with a line in `docs/BRIEF_FORMAT.md`. One draw (`asked_now`) serves every pack a caller checks.
13. A stone doorway frame's two sides step by one shared amount, measured in from each side's own outer edge (task 11): 2.01 u, more where both sides were widened, moved as little as keeps a short stone's end on a corner of the wall or 0.25 u clear of one. Where that leaves a side less than half a short stone, both sides are straight. The sides may still differ in width. A stone wider than its strip of the picture draws the strip across its whole width, at most 1.35 times as wide.

## Follow-ups

- **A brick doorway frame smears beside the opening.** Where a side of the frame was widened, one row of the picture's pixels is repeated across the last stretch of its bricks; the corpus zones `dungeon_shaft` and `dungeon_looped` have such sides. Fix: draw the strip across the side's whole width, as task 11 does for stone (`long_w` in `_surround_doors`, which today asks for a `quoin` strip), and re-record those two cases. Status: parked (low value), [P-5-408](../../OPEN.md#p-5-408).

## Notes

- `tests/fixtures/rooms/mine_delve_ogre_rough.json` differed from the room stage before task 11 (`corr_8`'s walls); the zone has no stone doorway, so task 11 left it.

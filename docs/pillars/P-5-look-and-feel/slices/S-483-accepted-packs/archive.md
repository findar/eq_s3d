# Archive — S-483 Accepted art packs, shown on the site

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): an asked pack holds for the spec as well as the pictures, since that is what a default pack will do and three themes' bands show only then; one pack name per build (`pack=`); only committed packs with `[textures]` and `may_commit = true` are offered; the asked pack goes before the environment's; the setting is a request field like `textures`, so `ai/schema.py` is untouched; the staleness check draws 16 seeds a theme and makes the pipeline's fingerprint again here, with the recipe in `docs/BRIEF_FORMAT.md`; a deliberate change is cleared by releasing the pack again or taking the stale picture out in the same commit, never by a list of allowed stale pictures; the baseline is counted live from the spec on its own page; the bundle is not trimmed here. The slice opens above Priority 3's look limit on the owner's decision of 2026-12-23 and adds one look.
2. The setting's name is `pack` at every layer. In a build: `builder.asked_pack(name)` (a context manager; None or "" asks for none), with `builder.offered_packs()` the names and `builder.asked_pack_name()` the one asked now. It must wrap the spec (`plan_to_spec`) as well as the build. Inside it `pack_folders()` answers `PACKS_HOME/<name>` first, then what it answered before. On the command line: `main.py generate --pack <name>`.
3. The request field is `pack`, at the top of the `/api/generate` body. It is saved in `<name>.request.json` only when one is asked, and the warm key carries it only then. `/api/controls` lists the names as `pack: {values, default: ""}` (no `zone_types`). The versions listing always has `pack` ("" for none).
4. The answer carries `pack` only when one was asked; an unasked answer has no `pack` key. A plain "" field changed the corpus case `server_dungeon` (the answer is recorded field by field), so the empty value is left out (`Field(exclude_if=...)`). A reader of the answer (tasks 5 and 6, the page) treats a missing `pack` as none.
5. On the page the control is `<select id="pack">` in the Textures group, filled from `/api/controls`; the link key is `pack` (`address.ts` `TOP_KEYS`, `TOP_FIELDS`), and `address.ts` `packField()` gives the request's field. The control applies wherever Textures does (`main.ts` `applies`).
6. Cards 1 to 3 said the older tests pass with no test changed. That was wrong: `tests/test_hygiene.py` holds allowlists of the generate options and the page's control ids, and `tests/test_cli_controls.py` maps every `/api/controls` list to a Controls field. The lead widened Owns: tasks 1 and 3 add one allowlist entry each to `tests/test_hygiene.py`, and task 2 checks the `pack` list against `--pack` in `tests/test_cli_controls.py`.
7. The staleness check (task 4): over 24 seeds the largest seed at which a theme first names a pack picture is 12 (the warren and the corrupted sanctum), and `SEEDS` in `scripts/pack_ledger.py` is 16. Both sides take the keys of `DESCRIBES_ONLY` (`drawn` today) out of a `slots.json` entry before hashing it; a key joins that list only with a line in `docs/BRIEF_FORMAT.md`. One draw (`asked_now`) serves every pack a caller checks.

## Follow-ups

## Notes

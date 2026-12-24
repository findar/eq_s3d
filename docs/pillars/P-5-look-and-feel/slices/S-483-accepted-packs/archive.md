# Archive — S-483 Accepted art packs, shown on the site

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23): an asked pack holds for the spec as well as the pictures, since that is what a default pack will do and three themes' bands show only then; one pack name per build (`pack=`); only committed packs with `[textures]` and `may_commit = true` are offered; the asked pack goes before the environment's; the setting is a request field like `textures`, so `ai/schema.py` is untouched; the staleness check draws 16 seeds a theme and makes the pipeline's fingerprint again here, with the recipe in `docs/BRIEF_FORMAT.md`; a deliberate change is cleared by releasing the pack again or taking the stale picture out in the same commit, never by a list of allowed stale pictures; the baseline is counted live from the spec on its own page; the bundle is not trimmed here. The slice opens above Priority 3's look limit on the owner's decision of 2026-12-23 and adds one look.
2. The staleness check (task 4): over 24 seeds the largest seed at which a theme first names a pack picture is 12 (the warren and the corrupted sanctum), and `SEEDS` in `scripts/pack_ledger.py` is 16. Both sides take the keys of `DESCRIBES_ONLY` (`drawn` today) out of a `slots.json` entry before hashing it; a key joins that list only with a line in `docs/BRIEF_FORMAT.md`. One draw (`asked_now`) serves every pack a caller checks.

## Follow-ups

## Notes

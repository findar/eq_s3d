# 7 — The Controls from the address

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
The user, 2026-11-29: "it would be nice if we could have query strings which coordinated to the attributes filled in the controls and describe block.  that way a test case can be a simple click". The page fills its Controls and Describe fields from the address, keyed by the `/api/generate` body's own names (`mode` controls | describe, `seed`, `prompt`, each `controls` key); an absent key leaves its default, a value that isn't one of the control's options is a warning naming the key; `generate=1` generates once applied (after `/api/controls` fills the lists); after a generate the address bar is replaced (`history.replaceState`) with the link that rebuilds that zone: the mode, the fields that differ from their defaults, the seed used.

## Done when
- [x] `cd web; npx vite build` clean; quick tier.
- [x] One acceptance case in `docs/acceptance/S-41-web-followups.md` is a link that opens, fills and generates (checked in the browser pane on the session's own port).
- [x] `/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1` gives the same plan as posting `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 1}`, apart from fields the page always sends at their defaults (the two builds' specs compared, in the commit body).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md) ("Web viewer"); the lead writes acceptance files against this contract, so keep the key names exact.

## Result

✔ 3a11261 · quick 3385 passed

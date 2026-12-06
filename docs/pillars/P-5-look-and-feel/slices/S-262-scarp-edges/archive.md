# Archive — S-262 Scarp edges

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A scarp's back and ends join step 254's edge wander while every quad within 1.5 quads of its foot holds: straight 3+ quad runs 100 % to 37-69 %, longest 16-32 to 4-8 quads, quad counts and face unchanged, every cliff opening meets its face (16 scarp hosts) | `90dae38c`, `6d026b15` |

## Decisions

1. **Scarp edges is step 262** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The scarp wanders with the other regions, its face held** (task 1): `_fine_source` lets a frozen `cliff` cell (the scarp) trade quads, but every fine quad within `SCARP_FACE_KEEP` = 1.5 of its foot (frozen ground 4-touching it) holds still on both sides, so the face row and each end's corner stay put and `scarp_foot` reads the face where it did. Back-and-ends straight runs 100 % -> 37-69 % over seeds 1-20 (16 scarp hosts); worlds without a scarp unchanged.
3. **Owns widened to the goldens and corpora** (task 1): `tests/test_layout_engine.py` outdoor_dungeon, `tests/test_site_builds.py` STEP9 od 3, `tests/fixtures/worlds/outdoor_e.json`, `tests/fixtures/rooms/outdoor_tomb_goblin.json` recaptured; seed 3's layout sits 12.28 u lower (plains joining the scarp take its frozen top, crown less `SCARP_DROP`, so the Rock_Cover cap falls).

## Follow-ups

1. A plains quad that joins the scarp takes the face's frozen top (crown less `SCARP_DROP`), so the hill behind a wandering back can dip ~10 u in a notch; not yet looked at in 3D.

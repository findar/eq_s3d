# Archive — S-145 Odd room decor

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room's frame follows its dominant wall direction, so a light set mirrors (`_frame_angle`); an altar whose near ring is all walkway is dressed off it (`_dress_off_way`); two odd-room fixtures | `70559759`, `3cc97e34` |

## Decisions

1. **Odd room decor is step 145** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The two rooms are fixtures apart from the recordings** (task 1): `tests/fixtures/rooms/odd/` (no
   `scripts/record_rooms.py` recipe, so `test_room_context` doesn't read them), saved from 72179c30's
   temple_human_hewn; `test_decor_placement.py` reads them into its corpus.
3. **A room's frame follows its main walls, not the mean of main walls and chamfers** (task 1): `_frame_angle`
   keeps the mean of the normals modulo a quarter turn unless one wall direction has more than twice as many
   faces within `FRAME_ALIGN` (8°); then the mean of those. Moves one other corpus frame (corrupted_sanctum_sarnak
   room_4, 11.6° to 0°).
4. **A dressing whose ring spots all fail takes free floor off the walkway** (task 1): `_dress_off_way`, nearest
   first, out to `DRESS_FAR` (12 u) past the rings, a Flank on its own side; no draws from the room's stream.
5. **Owns widened to `tests/test_decor_builds.py`** (task 1) to recapture the TOMB golden: its vault's boss Flank
   now places off the walkway.

## Follow-ups

- **A POI's way in is the mean of its room's door cells** (`_door_xy`), which in a room with doors on opposite
  walls is near the middle, so a Flank's or Behind's direction there is arbitrary (temple_altar_on_spine: 2 u off
  the altar). Its dressing now lands, off the walkway, but the side it takes isn't the room's way in.

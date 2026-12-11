# Archive — S-409 Varied roofs

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Varied roofs is step 409** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A varied race's Box room is panelled** (task 1). `geometry.box_roof`: a ring of `BOX_ROOF_BORDER_H` (1.5 H) by the walls keeps the room's top, so walls, doors, lintels and mouths stand as before; inside it a grid of `BOX_ROOF_PANEL_H` (2.5 H) panels each falls (`BOX_ROOF_FALL`, to the head-room cap), stays, or rises in a bay (`BOX_ROOF_BAY`), joined by upright steps in the ceiling material. Panels within `BOX_ROOF_FEATURE_H` (2 H) of a Feature keep the top (a pillar meets it, a dais keeps its head room). A room a Bridge slots stays flat. Drawn from `Random("<seed>:<room>:panels")`; the fall is `_race_roof`'s.
3. **Bays are built but switched off (`outline.VARIED_BAY = 0`)** pending the lead's call (follow-up 1). As drawn (0.3): a low room rises in bays, only where nothing stands over it. A ceiling rising over the room's top breaks the old rule "ceilings only fall, so a stacked room's Slab stands", so a bay is allowed only as far as `geometry.roof_clearance` says: the full Slab (`embed.SLAB`, 14 u) kept under every room and corridor box over the room in plan (2 u margin), none in an outdoor dungeon. A room rises only by what `MIN_HEAD_H` keeps it from falling of `outline.VARIED_SPAN` (0.5, stock's varied spread) of its height, at most `VARIED_BAY` (0.3) of it; a taller room draws no bay. In an Outline room the bays are a negative `drop` (`add_relief`'s `bay`, own noise, none in Throats or where the ceiling falls, `CEILING_GRADE` kept on the net roof); a pillar to the ceiling runs up into a bay over it (`geometry._bay_over`).
4. **Owns widened** (task 1): `generators/wall_styles.py` (`_draw_rooms` passes the bay allowance, `WallStyle.draw`'s `bay`), and in `generators/geometry.py` the clearance helper and a full-height Feature's top (`_add_features`), besides the Box room ceiling. `semantics.py` (the race roof table) untouched. Flat and domed races, and un-raced zones, build byte-identical (`bay` 0, `box_roof` None).

## Follow-ups

1. **Bays over a room's top fail the walk gate.** `analyzer/traverse._room_mesh_faces` reads only the faces inside the room's Box, so a bay's faces over `z1` leave one-faced edges ("open seam"): gnoll 0/20, froglok 0/20, sarnak 3/20 walked with bays at 0.3. Drawing them needs the gate (and any reader of a room's Box) to read up to the room's roof: outside task 1's Owns, a call for the lead.
2. **Box panels alone don't reach 0.4.** Step 394's mesh measure, seeds 1-20, before -> panels (bays off) -> panels and bays: gnoll .42/.42/.42, froglok .35/.36/.36, sarnak .28/.34/.35 (stock .46/.51/.69); walk 20/20 each with bays off. The gap is the Outline rooms' relief: froglok's rooms at 3 H or more read .42, under 3 H .27 (38 % of its rooms); sarnak's .39 and .23. Bays as drawn moved the low rooms only .01. Reaching 0.4 needs a sharper varied relief (falls drawn to their cap over a share of the room, not a smooth ramp half flat) and/or bays: a design call.

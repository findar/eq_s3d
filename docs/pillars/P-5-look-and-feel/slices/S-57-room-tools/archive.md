# Archive — S-57 Room tools

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room staged as built: A room staged or viewed as built | `0bfc287e` |
| 2 | Schematic stand-ins and a side view: Schematic stand-ins and the inspector's side view | `60515820` |
| 3 | Acceptance section: Acceptance for the room tools | `163a997d` |
| 4 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Room tools is step 57**. Opened from open items whose files no step in flight owns.
2. **Staging reads the build's spec** (task 1): `stage.py decor` takes `<name>.spec.json` beside a rooms file (the rooms stage
   now writes one, equal to the build's) for the layers, room decor seeds and District record, and runs
   `builder.drop_cutting_props` itself on the TER beside it.
3. **The room view takes the build's cut drops from its sidecar** (task 1): as built only, the Props the sidecar records as
   `cuts floor` are left out, not a zone-wide cut check per call; `decor_room.py` runs the real check through `stage.py`.
   Asked-for `decor_layers` go on every District's theme, as a build asking for them takes them.

## Follow-ups

- The page's room list (`web/src/roomview.ts`) lists rooms only, not Sites; the route serves a Site (`site<n>`), outside
  S-57's Owns.
- A reroll in the room view (a `decor_seed`), and `decor_room.py` off "as built", don't run the cut check, so either can
  show a Prop a build would leave out.
- `room_view.decorate_room` could take the build's cut drops and a Site's standing Structures itself: the route
  (`_redrawn`) and `decor_room.py` (`_built_room`) each redraw a room's GLB and report (`generators/decor/room_view.py`
  is outside S-57's Owns).

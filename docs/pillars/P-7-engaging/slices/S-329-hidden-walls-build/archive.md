# Archive — S-329 Hidden walls build

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Hidden wall panels: a passable 2 u slab in the room's wall texture, placed at secret rooms, loop shortcuts, climax back ways and District links; off by default | `72460915` |
| 2 | One-way panels (drawn one side, or over a drop), read by `gate_oneway` and `solvable`; never a trap | `9a5e5d77` |
| 3 | The map line across a panel, the map view's Hidden walls layer, the sidecar's `hidden_walls`, prompt words and a control | `49a5d668`, `888dd16f`, `a9294715` |
| 4 | Acceptance: [step 329](../../../../acceptance/S-329-hidden-walls-build.md) | `0fc05b70` |

## Decisions

1. **Hidden walls build is step 329** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Hidden walls are off by default** (`hidden_walls` "none": no rng draws, bytes unchanged) until the user's look
   ([task 5](cards/05-look.md)). Few: 1/8 secret rooms, 1/10 the other places; many: 1/2 and 1/3; 50 in 120 one way.
3. **Owns widened, minimally:** `generators/ladders.py` `_plain` skips a corridor with a panel (a ladder rebuilds its
   ends); `generators/edits.py` `gate_graph` passes the panels' arcs; `ai/expand.py` (s328's file, two lines) hands
   the share to the layout and runs `unhide_zonelines`; `web/index.html` holds the select. `main.py` gains `--hidden-walls` (every page control has a CLI flag,
   `tests/test_cli_controls.py`), and `tests/test_hygiene.py` allows the `hidden-walls` id, as for every control.
4. **The sidecar's `hidden_walls` is written in `generators/builder.py`**: `generators/eqg.py`, named in task 3's Owns,
   does not exist.
5. **A secret room is recorded in the sidecar's `hidden_walls`** (`gate: "hidden"`, `behind`), not in the `gates`
   list: it is not a lock, and the gating checks skip the rooms behind it.
6. **Kind 3 (Plane of Mischief's pair) is not built**, as the design says, until a client check shows how the game
   collides a one-sided face.
7. **A zone line never sits behind a hidden wall**: `layout.unhide_zonelines` takes the panel off a secret room that holds one.

## Follow-ups

- Outdoor dungeons (`outdoor_dungeon`) get no hidden walls: the control is wired for dungeon and city only.
- Look in 3D at a panel in a rough rock room: the panel is flat at the room's bounds while the rock jambs meet its edges.
- An edit's `add_lock` could put a key behind a secret-room panel; `edits.solvable` reads one-way panels but not
  secret rooms.
- Check in the client on the local EQEmu server that a one-way panel's back is culled (an open doorway from the
  corridor) and that both kinds walk through ([acceptance 329.4](../../../../acceptance/S-329-hidden-walls-build.md#3294-walk-through-a-hidden-wall-in-the-game)).

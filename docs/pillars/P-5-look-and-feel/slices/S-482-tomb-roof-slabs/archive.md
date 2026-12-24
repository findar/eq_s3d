# Archive — S-482 A tomb's ceiling of roof slabs

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `6703e946` | The `vault` family's running bond reads its brick's size from the recipe's `block` (default 64 by 32); the brief's structure uses the same size. A `Move:`: no build changed |
| 2 | `8aca431f` | The tomb's ceiling is a running bond of roof slabs 256 by 128, in (104, 98, 90). A `Behaviour:`: three pinned builds, the material snapshot, the tomb brief's `slots.json` and one Zone_Spec pin recorded again; look TC.1 added |

## Decisions

- **Roof slabs are a vault, not a new family** (task 1): a theme gets a ceiling of its own only from the `vault` family, so the slabs are that family's running bond at a larger `block`.
- **No new sheet slot** (task 1): the size is a recipe setting and a number in the theme's file, a new size of the room surface slot's vault. [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json) is unchanged and its test passes.
- **A step darker than the walls** (task 2): the ceiling's colour in the theme's file is (72, 70, 68) against the wall's (100, 96, 92). The first value, (104, 98, 90), drew lighter than the walls (brightness 77 against 71): big slabs have few dark joints, and the colour pass warms a smooth picture. At (72, 70, 68) the ceiling draws at brightness 62, as a roof in shadow reads.

## Follow-ups

## Notes

- The pinned builds that moved, each a build that draws `tomb_ceiling`: `rebuild_decor`, `classic_dramatic`, `outdoor_dungeon_decor`.
- `tests/test_graph_drops.py` pins a tomb zone's Zone_Spec by hash; the spec holds the ceiling's colour. With the old colour put back in that one field it hashes to the old pin.
- The art pipeline paints the slabs from the new brief (procedural-asset-pipeline `588ccdc`); the owner picked one.
- Not looked at in 3D: TC.1 waits on the owner.

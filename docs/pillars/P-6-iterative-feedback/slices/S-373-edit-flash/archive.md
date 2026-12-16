# Archive — S-373 Edit flash

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The edit tint flashes and fades, on floors only, each pixel once; a hall's tint is trimmed off every box room's floor; a name in the notes flashes it again | `ac33f985` |
| 2 | Acceptance (its look passed 2026-12-15) | `e0b0d4a0` |

## Decisions

1. **Edit flash is step 373**. Opened from open items whose files no step in flight owns.
2. **The flash: full 0.3 s, then fading to nothing over 1.7 s, then dropped** (`scene.ts` `flashLevel`); its clock starts on the first frame drawn after the edit opens, so a page busy opening the version doesn't eat it. A name in the notes' "Changed" line flashes that room or hall again (`flashEdited`).
3. **Floors only, each pixel once.** No traced rings (they drew through walls: the "teal box"); every part depth-tested; a stencil (renderer `stencil: true`) tints each pixel once where strips overlap.
4. **The doorway slabs were the tint's data, so the root fix is in `generators/edit_tint.py`** (Owns widened, with `tests/test_edit_tint.py`): a straight leg grown by half the width ran up to 9 u into both rooms' floors (seed 80's `corr_0` put a square and a bar on room 4's floor). A leg now loses every box room's box on its level (within 2 u of its floor). Graph rooms (traced rings) cut nothing. Also widened: `web/src/main.ts` (the `flash` host hook) and `web/src/style.css` (the name buttons).

## Follow-ups

- A graph layout's hall tint still runs along its full route, up to a few units past a doorway into the room it joins: only box rooms trim it (`edit_tint._room_boxes`). Trim by the traced rings too ([P-6-47](../../OPEN.md#p-6-47)).
- A hall that is only a door in a shared wall (seed 80's `corr_6`, rooms that touch) has no floor of its own, so its name in the notes flashes nothing ([P-6-48](../../OPEN.md#p-6-48)).

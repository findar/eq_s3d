# Step 373: Edit flash

[Step 373](../pillars/P-6-iterative-feedback/slices/S-373-edit-flash/tasks.md) is part of
[P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md), for
[S-373-Req-1](../pillars/P-6-iterative-feedback/slices/S-373-edit-flash/requirements.md#s-373-req-1) and
[S-373-Req-2](../pillars/P-6-iterative-feedback/slices/S-373-edit-flash/requirements.md#s-373-req-2). It comes from
[P-7-157](../pillars/P-7-engaging/OPEN.md#p-7-157): after an edit, a blue color stayed on the rooms it changed, it
was not clear what it meant, and in [80.1](S-80-edit-tint.md#801-a-classic-dungeons-room-and-halls-are-colored-by-their-real-shape)
small teal boxes from a short hall showed through a wall.
Waiting on your look ([task 3](../pillars/P-6-iterative-feedback/slices/S-373-edit-flash/cards/03-look.md)).

## What changed

**The color flashes, then fades.** After **Apply**, the rooms and halls the edit changed light up in blue, then fade
out in about 2 seconds. The color is not left on.

**The notes say what flashed.** Under the edit's notes, a line names each room and hall that changed. Click a name
and that one flashes again.

**A hall's color lies on its floor.** A hall is colored only on its own floor, between the two rooms. It no longer
puts small slabs on the next room's floor, and nothing blue shows through a wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the **Feedback** box and
presses **Apply**. The flash is quick, so watch the 3D view as you press **Apply**.

## 373.1 A classic dungeon's room and halls flash and fade

Make room 3 bigger. Room 3 and the halls at it should flash blue, then fade away within a few seconds.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=8&verticality=dramatic&seed=80&generate=1&focus=room_3)
- Edit to type: `make room 3 bigger`. Untick **Focus** under Overlays first, so the rooms round room 3 show too.

- [ ] **[MUST]** After **Apply**, do room 3's floor and its halls light up blue?
- [ ] **[MUST]** Does the blue fade out and go away within a few seconds?
- [ ] **[MUST]** Do the notes have a line that names room 3 and its halls?
- [ ] **[MUST]** Click `room_3` in that line. Does room 3 flash and fade again?
- [ ] **[MUST]** Look at the doorways between room 3 and the rooms next to it. Is there no small blue slab on the
      next room's floor, and no blue box showing through a wall?
- [ ] **[SHOULD]** Is it now clear what the blue meant?

## 373.2 A plain dungeon's room flashes and fades

The same in a plain dungeon: a bigger room 0 and its halls flash, then fade.

- [Link to test](http://localhost:5180/?mode=controls&seed=1&generate=1&focus=room_0)
- Edit to type: `make room 0 bigger`

- [ ] **[MUST]** After **Apply**, do room 0 and its halls flash blue, then fade away?
- [ ] **[MUST]** Click a hall's name in the notes. Does only that hall flash?
- [ ] **[SHOULD]** After **Undo**, does no blue come back?

## Known, not this step

- A hall that is only a door in a shared wall (two rooms side by side) has no floor of its own, so its name flashes
  nothing; its rooms show where it is.
- A graph dungeon's hall (like 373.2's) is still colored along its full route, which can run a little past a doorway
  into the room it joins: only box rooms (a classic dungeon's, a city's) trim it.

<details>
<summary>Reference</summary>

- The flash: full for 0.3 s, then down to nothing over 1.7 s (`FLASH_HOLD`, `FLASH_FADE`, `flashLevel` in
  [`web/src/scene.ts`](../../web/src/scene.ts)). The clock starts on the first frame drawn after the edit opens.
- Each pixel is colored once (a stencil), so overlapping strips draw no darker patches. Nothing is traced; every
  part is depth-tested.
- A classic or city hall's legs lose every room box on their level
  ([`generators/edit_tint.py`](../../generators/edit_tint.py) `_leg`, within 2 u of the floor).
- Checked headless on the build machine, 2026-12-08: 373.1 tinted `room_3`, `corr_0`, `corr_2`, `corr_5`
  (`corr_6` joins two rooms that touch: no floor). Cyan pixels in the 3D view: 0 before, 83,862 at 0 s, 3 at 1 s,
  0 at 3 s; clicking `corr_5` 6,224, 0 again 2.5 s later. 373.2 tinted `room_0`, `corr_0`, `entry`: 57,685 at 0 s,
  12,903 at 1 s, 0 at 3 s.

</details>

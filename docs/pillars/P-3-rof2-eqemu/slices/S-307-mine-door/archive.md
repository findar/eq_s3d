# Archive — S-307 Mine door

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey: no stock mine (Rujarkian, Gloomingdeep, Vergalid, Underfoot mines, Nurga) has a swinging door wide enough for a giant's or dragon's doorway; `mine_delve` is marked `open` (`doors.leaves_open`), so those Gates are left open, its narrow doors stay `DNDOOR102`; the SQL header says why (lead) | `3230e8b3`, `f6c2a5e5`, `ff69d0aa` |

## Decisions

1. **Mine door is step 307** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No mine door suits a wide doorway, so a mine's wide doorway is left open** (task 1). Stock mine-like zones beyond
   Classic-PoP (LDoN Rujarkian Hills, Gloomingdeep, Vergalid, Steam Factory, Corathus, Dranik's Hollows, the
   Underfoot mines) hold no hinged swinging door that spans a giant's 66 x 55 or a dragon's 63 x 52.5 doorway within
   `MAX_SCALE` and `MAX_SINK`: the nearest, LDoN's `RUJGATELEFT` (8.1 x 18.7), needs `size` 407 or sinks 28%; the
   wide eqg ones (`VM_ENTRANCEDOOR`, `DRAGONDOOR`) are centred, non-swinging and eqg-only (the survey is in
   `3230e8b3`). `mine_delve`'s `kin = ["cave"]` became `open = true` (`doors.leaves_open`); its doorways up to 27
   wide keep `DNDOOR102`.
3. **Owns widened to `rules/doors/themes.toml`** (task 1): the `open` flag lives with `kin`, as theme door data.

## Follow-ups

- The `kin` mechanism has no theme using it now (mine_delve was its only one); kept, generic, for a later theme.
- The SQL header still says "No stock door fits these Gates' doorways" for a mine's open Gates (`generators/sqlexport.py`,
  not this slice's); a mine-specific line would read better.
- A mine door from an eqg zone (Gloomingdeep's `FORTDOORA`, Vergalid's `VM_DOORA`) would need an eqg import path in the
  decor importer, and none is wide enough for a giant's doorway anyway.
- Not checked in 3D or the client: a mine giant's open doorway.

# Archive — S-378 District fill

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **District fill is step 378** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The District fill is a second copy of each room on the Districts layer** (task 1): the base room fill is the plain (`standard`) one on a districted map, and the layer draws each room in its District's key colour at 0.35 over it (lower rooms first), so the layer toggle brings the plain fill back with no web change. Only the layered (viewer) map; the plain schematic and the EQ export view are unchanged.
3. **Labels on a districted map carry a background halo** (task 1): light labels cannot reach 4.5:1 on a visible light-colour fill (room ids at 1.1 to 2.0:1 without it), so every `<text>` on the layers gets `paint-order="stroke"` in `#0f0f16`; the worst label against it is 5.53:1. Role labels are plain `#e8eef2`, and the key's role rows go.

## Follow-ups

1. The role labels sit on the Gates and pacing layer, off by default, so a districted map shows no roles until it is turned on. If the look wants them by default, give the role labels a default-on layer (or show them with Districts).

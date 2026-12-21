# P-1 Web app and controls — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

How the request side works now. Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec).

## One way in, one plan

```
 Controls ──► control values ─► ZonePlan.from_controls ──┐
                                                         ├─► ZonePlan.validate ──► plan_to_spec
 CLI flags ─► control values ─► ZonePlan.from_controls ──┘
```

Zones are made from controls only since [step 464](../P-9-engineering/slices/S-464-no-prompt/tasks.md). A version saved
from a description before it still opens, rebuilds, takes edits and exports, from its saved plan.

- **Page** ([`web/src/main.ts`](../../../web/src/main.ts), [`controls.ts`](../../../web/src/controls.ts), [`api.ts`](../../../web/src/api.ts)): the Controls and one Generate.
- **Controls** come in six collapsible groups (Zone, Layout, Content, Landscape, Decor, Seeds).
  A control shows only when it applies (zone type, Graph layout, Decor not None, Sites not None);
  controls that don't apply are left out of the request.
- **Server** ([`server/app.py`](../../../server/app.py) `/api/generate`): checks every field
  (whole numbers, ranges, known values) and answers HTTP 400 naming the field before anything is
  written. `/api/controls` lists rule sets, wall styles, overlays and decor layers;
  `/api/zone_types` (alias `/api/themes`) lists the zone types with any disabled reason.
- **ZonePlan** ([`ai/schema.py`](../../../ai/schema.py)): the contract. `validate` normalises aliases and legacy keys
  (`theme` → `zone_type`, `outdoor` → `wilderness`), clamps, and appends warnings in words.

A race's home theme is rule data, `rules/topology/themes.toml`
`[races]` (step 48; checked in [step 313](slices/S-313-race-homes-data/tasks.md)).

## The vocabulary today

| Axis | Field in code | Values |
|---|---|---|
| Zone type | `zone_type` | `dungeon`, `city`, `wilderness`, `outdoor_dungeon` |
| Purpose | `dungeon_theme` (legacy name) | 11 Purposes plus `cave` ([`generators/semantics.py`](../../../generators/semantics.py)) |
| Race | `dungeon_race` (legacy name) | the race list, with a body height H per race |
| Element | `elemental_tint` (legacy name) | water, lava, ice |
| Room type | `semantic_type` (legacy name) | per-Purpose lists |
| Layout | `layout`, `rule_set` | `classic`, `graph`; `classic_eq`, `warren` |
| Scalars | `winding` (0–2), `hall_length` (0.5–3), `verticality` (flat, moderate, dramatic), `size`, `rooms`, `locks` | |

[Umbrella decision 19](../../umbrella/design.md#decisions-made-in-this-revision)'s target names (`purpose`, `builder`, `inhabitants`, `element`, `room_type`, and the
new `condition` axis) are not in the code; read the legacy names through the table above.

## The page beyond the request

- 3D view ([`scene.ts`](../../../web/src/scene.ts)): Z-up camera, first-person walk, WASD suppressed while typing in a field; a warm
  light over each lava pool ([step 253](slices/S-253-lava-light/tasks.md)). A focused form field or button holds the
  movement keys (`controls.ts` `holdsMovementKeys`), while the map key and the Room view keep to `typingTarget`, so M
  still toggles the map from a focused Map button ([step 70](slices/S-70-page-followups/tasks.md)); Generate gives up
  its focus once a build loads, so W walks at once ([step 82](slices/S-82-page-words/tasks.md)).
- Side panel: metrics, quality banner ([`quality.ts`](../../../web/src/quality.ts)), warnings, version stepper (◂ v2 ▸).
  The plan readout names the rule set ([step 77](slices/S-77-page-readout/tasks.md)). `api.ts`
  types the plan's fields as the server sends them (`layout`, `rule_set`, `walls`, `features`,
  [step 70](slices/S-70-page-followups/tasks.md)) and the sidecar's `edit` block (`ZoneEditBlock`,
  [step 82](slices/S-82-page-words/tasks.md)), so no file widens them locally.
- The server sends the page's scripts as JavaScript whatever the Windows registry maps `.js` to
  (`serve_scripts_as_javascript`); sent as `text/plain` the browser ran none of it, which is why the page once hung
  in a hidden pane ([step 77](slices/S-77-page-readout/tasks.md)).
- Files panel ([`artifacts.ts`](../../../web/src/artifacts.ts)), Export row ([`exportrow.ts`](../../../web/src/exportrow.ts)), Edit section ([`edits.ts`](../../../web/src/edits.ts)),
  room view ([`roomview.ts`](../../../web/src/roomview.ts)), Socket markers ([`sockets.ts`](../../../web/src/sockets.ts)): see P-3, P-4, P-5, P-6.
- Build identity: `/api/version` gives the server's commit and a source fingerprint; the page
  shows `server <hash> · web <hash>`. Its banner, a row of the top bar with a × that hides it
  until the text changes, fires when the server's Python source has changed since it started
  (the fingerprint, not the commit, so a docs-only merge doesn't flag it) or the page matches
  neither the server's loaded commit nor its current one. The server runs without auto-reload,
  so it serves the code it started with.
- The Controls: open, they are a 344 px column at the left with the 3D view beside them. Rule
  set, Theme, Race and Element fill from `/api/controls`, which reads `rules/topology/` on each
  call, so a new rule-set file needs no page edit. Districts are numbered from 1 and Purposes read
  in plain words on the panel and in warnings ([step 41](slices/S-41-web-followups/tasks.md)).
- The address: the page fills the Controls from its query string, keyed by
  the `/api/generate` body's names (`seed`, each Controls key; `edges` and
  `district_plan` read flat, `edges=N:river,W:zoneline`, `district_plan=theme[:race],...`). An
  absent key keeps the default; an unknown key or bad value warns by name; `generate=1` builds
  at once. After a generate the address becomes the link that rebuilds that zone (the fields off
  their defaults, the seed used, `generate=1`), and ⟳ reproduce copies it, so an acceptance case
  is one link ([step 41](slices/S-41-web-followups/tasks.md) task 7).
- Textures: a control (Default, Recipe, Library) and the `textures` link key choose a build's
  Texture_Mode (labelled as each draws, [step 243](slices/S-243-texture-labels/tasks.md)), saved with its request so a reroll or edit keeps it, the env override still winning
  ([step 223](slices/S-223-texture-control/tasks.md)); the readout names it ([step 229](slices/S-229-texture-reach/tasks.md)), and the mode the env override drew it with
  ([step 238](slices/S-238-texture-record/tasks.md)).

## CLI

`main.py generate` takes `--zone-type` (alias `--theme`), `--rooms`, `--size`, `--verticality`,
`--locks`, `--seed`, `--edges`, `--trees`, `--sites`, `--inhabitant`, `--layout`, `--rule-set`,
`--walls`, `--features`, `--overlay`, `--decor`, `--decor-seed`, `--decor-layer`,
`--rooms-seed`, `--districts`, `--district-theme`, `--district-relationship`, `--textures`, `--no-validate`.
It goes through `ZonePlan.from_controls` and the same pipeline. It has no flags for theme, race,
tint, winding or hall length. `main.py --edit` is covered in P-6, and `main.py export` in P-3.

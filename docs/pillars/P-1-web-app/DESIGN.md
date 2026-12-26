# P-1 Web app and controls — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

This is how the request side works today. It was checked against the code at master `c282884` (2026-12-21, after re-architecture phase 4 removed the prompt layer).

## One way in, one plan

```
 Controls ──► control values ─► ZonePlan.from_controls ──┐
                                                         ├─► ZonePlan.validate ──► plan_to_spec
 CLI flags ─► control values ─► ZonePlan.from_controls ──┘
```

Since [step 464](../P-9-engineering/slices/S-464-no-prompt/tasks.md), every zone is made from controls. A request
that asks for a zone in words gets HTTP 400. A version saved from a description before then still
opens, rebuilds, takes edits and exports, using its saved plan.

- **Page** ([`web/src/main.ts`](../../../web/src/main.ts), [`panel.ts`](../../../web/src/panel.ts), [`api.ts`](../../../web/src/api.ts)): the Controls and one Generate button.
- **Controls** come in eight groups: Zone, Layout, Content, Districts, Landscape, Decor, Seeds
  and Textures. A control shows only when it applies (the zone type, the Graph layout, Decor not
  None, Sites not None, Districts on), and a group with nothing showing hides. Controls that
  don't apply are left out of the request.
- **Server** ([`server/app.py`](../../../server/app.py) `/api/generate`): checks every field
  (whole numbers, ranges, known values) and answers HTTP 400 naming the field before anything is
  written. `/api/controls` lists the values the page's lists offer: rule sets, Purposes, races,
  elements, Decor levels, decor layers, Hidden walls levels and the edits a version takes
  (`edit_ops`), with every name in plain words (`words`, each name through
  `generators.mapview.plain_words`, the one rule the map uses too; the page has no rule of its
  own and shows a name by looking it up, `wordsFor`; [step 48](slices/S-48-names/archive.md)). `/api/zone_types` (alias `/api/themes`) lists
  the zone types, with the reason for any that is turned off.
- **ZonePlan** ([`ai/schema.py`](../../../ai/schema.py)): the contract. `validate` turns aliases and legacy keys into
  current ones (`theme` to `zone_type`, `outdoor` to `wilderness`), clamps values into range, and
  adds warnings in words.

A race's home Purpose is rule data, in `rules/topology/themes.toml` under
`[races]` (step 48; checked in [step 313](slices/S-313-race-homes-data/tasks.md)).

## The vocabulary today

| Axis | Field in code | Values |
|---|---|---|
| Zone type | `zone_type` | `dungeon`, `city`, `wilderness`, `outdoor_dungeon` |
| Purpose | `dungeon_theme` (legacy name) | 11 Purposes plus `cave` ([`generators/semantics.py`](../../../generators/semantics.py)) |
| Race | `dungeon_race` (legacy name) | the race list, with a body height H per race |
| Element | `elemental_tint` (legacy name) | water, lava, ice |
| Room type | `semantic_type` (legacy name) | per-Purpose lists |
| Layout | `layout`, `rule_set` | `graph` (the default), `classic`; rule sets are the files in `rules/topology/` (`classic_eq`, `delve`, `fortress`, `linear`, `tag_showcase`, `tomb`, `warren`) |
| Room leanings | `finish`, `structure`, `clutter`, `overlay` | 0 to 10 each, blank for the rules alone; overlay `fresh_dig`, `natural_cave`, `reclaimed`, `ruined` |
| Scalars | `winding` (0 to 2), `hall_length` (0.5 to 3), `verticality` (flat, moderate, dramatic), `size`, `rooms`, `locks`, `hidden_walls` (none, few, many) | |

[Umbrella decision 19](../../umbrella/design.md#decisions-made-in-this-revision) names the fields `purpose`, `builder`, `inhabitants`, `element` and `room_type`, and adds
a `condition` axis. None of these are in the code yet, so read the legacy names through the table above.

## The page beyond the request

- 3D view ([`scene.ts`](../../../web/src/scene.ts)): a Z-up camera and a first-person walk, with a warm light
  over each lava pool ([step 253](slices/S-253-lava-light/tasks.md)). A focused form field or button keeps the
  movement keys from the camera (`controls.ts` `holdsMovementKeys`), so typing in a field never moves you. The map key and
  the Room view check only `typingTarget`, so M still opens the map from a focused Map button
  ([step 70](slices/S-70-page-followups/tasks.md)). Generate gives up its focus once a build loads, so W walks
  straight away ([step 82](slices/S-82-page-words/tasks.md)).
- Side panel: metrics, the quality banner ([`quality.ts`](../../../web/src/quality.ts)), warnings and the version stepper (◂ v2 ▸).
  The plan readout names the rule set ([step 77](slices/S-77-page-readout/tasks.md)), and has a
  Topology row on the zone types `/api/controls` lists (`topology_zone_types`), "as drawn" when the
  plan names none ([step 89](slices/S-89-planner-followups/tasks.md), [step 98](slices/S-98-page-tidy/tasks.md)). `api.ts`
  types the plan's fields as the server sends them (`layout`, `rule_set`, `walls`, `features`,
  [step 70](slices/S-70-page-followups/tasks.md)) and the sidecar's `edit` block (`ZoneEditBlock`,
  [step 82](slices/S-82-page-words/tasks.md)), so no other file has to widen them.
- A build the gate refuses is told in a player's words ([step 489](../P-2-traversable/slices/S-489-closed-rooms/cards/08-refused.md)):
  `server/app.py` `REFUSAL_FAULTS` names each fault, and `main.ts` `showRefusal` puts the sentence in the middle of
  an empty 3D view, or at its foot while a level is open, until the next request. The status line says what wasn't
  done, and points to the console only when the server gave no words. An edit that is refused answers through its own
  notes instead.
- The server sends the page's scripts as JavaScript, whatever the Windows registry maps `.js` to
  (`serve_scripts_as_javascript`). Sent as `text/plain`, the browser ran none of them, which is why the page once hung
  in a hidden pane ([step 77](slices/S-77-page-readout/tasks.md)).
- Files panel ([`artifacts.ts`](../../../web/src/artifacts.ts)), Export row ([`exportrow.ts`](../../../web/src/exportrow.ts)), Edit section ([`edits.ts`](../../../web/src/edits.ts)),
  room view ([`roomview.ts`](../../../web/src/roomview.ts)), Socket markers ([`sockets.ts`](../../../web/src/sockets.ts)): see P-3, P-4, P-5, P-6.
- Build identity: `/api/version` gives the server's commit and a source fingerprint, and the page
  shows `server <hash> · web <hash>`. A warning row in the top bar appears when the server's
  Python source has changed since it started, or when the page matches neither the server's
  loaded commit nor its current one. It goes by the fingerprint, not the commit, so a docs-only
  merge doesn't set it off. Its × hides it until the text changes. The server runs without
  auto-reload, so it serves the code it started with.
- The Controls: when open, they are a 344 px column at the left with the 3D view beside them. Rule
  set, Theme, Race and Element fill from `/api/controls`, which reads `rules/topology/` on each
  call, so a new rule-set file needs no page edit. Districts are numbered from 1, and Purposes read
  in plain words on the panel and in warnings ([step 41](slices/S-41-web-followups/tasks.md)). The
  panel keeps no copy of a control's value: `syncControls` (`main.ts`) sets what shows and the
  slider readouts from the controls themselves, and a value a script writes with no event reaches
  it too (`panel.ts` `watchControlWrites`; [step 44](slices/S-44-web-polish/tasks.md), [step 63](slices/S-63-page-fixes/tasks.md)).
- The address: the page fills the Controls from its query string, using
  the `/api/generate` body's names (`seed` and each Controls key). `edges` and
  `district_plan` are written flat: `edges=N:river,W:zoneline`, `district_plan=theme[:race],...`. A
  missing key keeps the default, an unknown key or bad value gives a warning that names it, and
  `generate=1` builds straight away. After a generate, the address becomes the link that rebuilds
  that zone (the fields off their defaults, the seed used, `generate=1`), and ⟳ reproduce copies it.
  So an acceptance case is one link ([step 41](slices/S-41-web-followups/tasks.md) task 7). An old
  link that asked for a zone in words opens the page on the Controls, says so, and builds nothing.
- Textures: the Textures control (Default, Recipe, Library) and the `textures` link key choose a build's
  Texture_Mode, each labelled by how it draws ([step 243](slices/S-243-texture-labels/tasks.md)). The mode is saved with the request, so a reroll or edit keeps it,
  and the environment override still wins ([step 223](slices/S-223-texture-control/tasks.md)). The readout names the mode ([step 229](slices/S-229-texture-reach/tasks.md)), and the mode
  the environment override drew it with ([step 238](slices/S-238-texture-record/tasks.md)).
- Other pages: the rule editor ([`web/rules.html`](../../../web/rules.html), [step 417](slices/S-417-rule-editor/tasks.md)), opened from
  Edit rules under the Rule set picker; the texture gallery ([`web/textures.html`](../../../web/textures.html)); and the
  feature gallery at `/?gallery=<name>` ([step 342](../P-6-iterative-feedback/slices/S-342-look-focus/tasks.md)). Each page has a short first-visit tour
  ([`tour.ts`](../../../web/src/tour.ts)).

## CLI

`main.py generate` has one flag per Controls value: `--zone-type` (alias `--theme`), `--rooms`, `--size`,
`--verticality`, `--winding`, `--hall-length`, `--locks`, `--hidden-walls`, `--seed`, `--edges`,
`--trees`, `--sites`, `--inhabitant`, `--layout`, `--rule-set`, `--finish`, `--structure`,
`--clutter`, `--overlay`, `--dungeon-theme`, `--dungeon-race`, `--elemental-tint`, `--decor`,
`--decor-seed`, `--decor-layers` (alias `--decor-layer`), `--rooms-seed`, `--districts`,
`--district-theme`, `--district-relationship` and `--textures`. It also takes `--walls` and
`--features`, which the page doesn't offer, and `--gltf`, `--output`, `--ter-version` and
`--no-validate`. It goes through `ZonePlan.from_controls` and the same pipeline as the page.
`main.py --edit` is covered in P-6, and `main.py export` in P-3.

# S-41 Web follow-ups — acceptance

The manual pass for [step 41](../pillars/P-1-web-app/slices/S-41-web-followups/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 41 — Web follow-ups

> Roadmap step 41, page-side items from P-1. The **stale-code banner** fires only when the
> server's Python source changed since it started (its `source_fingerprint`), not when the
> checkout's commit moved, so a docs-only merge no longer flags it; it is a row of the top bar
> with a **×** that dismisses it (task 1). The open **Controls** are a column at the left of the
> window and the 3D view starts beside them, so they never cover it (task 1). The **Rule set,
> Theme and Race** lists come from `/api/controls`, and a new **Element** select (lava, ice,
> water) sits under Race (task 2). **Districts** are numbered from 1 and their Purposes are in
> plain words ("corrupted sanctum") on the panel and in the warnings alike, and the prompt word
> **"bare"** now means Decor none (task 2). The page fills its Controls and Describe fields from
> its **address**, so a case is one link, and after a generate the address bar becomes the link
> that rebuilds that zone (task 7).
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install),
> rebuild or reload the page, and check no stale-code banner shows. Then walk the steps.

Every build ran from the page (Generate), one at a time: rule planner, no API key, `EQ_PATH` =
`F:\everquest_rof2`, branch `agent/s41` at task 2's commit, backend on port 8050, page on 5190,
window 1024 × 768. Each case is the page's request with only the fields shown changed; every
other control is at its default (graph, moderate, Decor none). The saved `.request.json` bodies,
trimmed to what was set:

Each case also opens as one link (task 7): put it after the page's address (`http://localhost:5180`
on the lead's server, 5173 on yours).

| Case | Link |
|---|---|
| a | `/?mode=controls&zone_type=outdoor_dungeon&elemental_tint=lava&seed=41&generate=1` |
| b | `/?mode=controls&zone_type=dungeon&room_count=12&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,corrupted_sanctum,corrupted_sanctum&seed=41&generate=1` |
| c | `/?mode=describe&prompt=a+bare+tomb&seed=41&generate=1` |
| d | `/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1` |

| Case | Request body (what the page sent) |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "elemental_tint": "lava", ...}, "seed": 41}` |
| b | `{"mode": "controls", "controls": {"zone_type": "dungeon", "room_count": 12, "districts": true, "district_relationship": "factional", "district_plan": [{"purpose": "corrupted_sanctum"}, {"purpose": "corrupted_sanctum"}, {"purpose": "corrupted_sanctum"}], ...}, "seed": 41}` |
| c | `{"mode": "prompt", "prompt": "a bare tomb", "seed": 41}` |

| Case | Build | Time | Polygons | What it shows |
|---|---|---|---|---|
| a | `gen_1795991933_fb1570` | 2.8 s | 6,264 | the plan's `elemental_tint` lava, one **lava** region, the sidecar's content tint lava |
| b | `gen_1795991959_998cc3` | 2.7 s | 7,702 | two Districts, both corrupted sanctum; one warning |
| c | `gen_1795992032_3c49d8` | 1.4 s | 1,828 | the plan's Decor **none** (sparse before) |

Seeds are not swapped. None of the three was looked at in the 3D viewer beyond the page loading
it.

### WF.1 — The stale banner (page steps)

- [ ] **[MUST] A docs-only change doesn't flag the server** — With the Server running, commit
      (or check out) a change that touches only docs. Reload the page: **no banner** shows, and
      the build line at the top of the side panel stays grey.
- [ ] **[MUST] A source change does** — Touch any `.py` file the server imports (for example
      save `server/__init__.py` unchanged) and reload. The banner **"Server code changed since it
      started"** shows as a row across the top bar; the 3D view, the Controls and the side panel
      start below it, so it covers none of them. (Checked in the browser pane: the bar grew from
      52 to 95 px and everything started below it.)
- [ ] **[MUST] The × dismisses it** — Click the **×** at the banner's right end: it goes, and the
      view moves back up. Reload: it stays hidden while its text is the same (per tab). A new
      warning (another text) shows again.
- [ ] **[SHOULD] The frontend line** — "Frontend build doesn't match server" shows only when the
      page was built from neither the commit the server loaded nor the one checked out now: a
      page rebuilt after a docs-only merge doesn't show it.

### WF.2 — The Controls beside the view (page steps)

- [ ] **[MUST] The open Controls never cover the view** — In Controls mode, the six groups are a
      column at the left (344 px wide, scrolling, a dark scrollbar) and the 3D view starts at its
      right edge. Nothing of the view is under the Controls; the hint pill, the degraded-quality
      banner (when it shows) and the Room view start beside them too. (Checked in the browser pane
      at 1024 px: the Controls 0 to 344, the view 344 to 784.)
- [ ] **[MUST] Shut or Describe gives the view the full width** — The chevron (▸) shuts the
      Controls and the view fills the window left of the side panel; open them again and it
      shrinks back, with no stretched picture (the canvas re-fits). Describe mode does the same.
- [ ] **[SHOULD] A narrow window** — At about 1024 px the view is 440 px wide with the Controls
      open. Say whether that's too narrow (the chevron shuts them).

### WF.3 — The lists come from the server (page steps and case a)

- [ ] **[MUST] A new rule set shows with no page edit** — Copy `rules/topology/warren.toml` to a
      new name (for example `probe.toml`), reload the page, and open **Rule set**: the new set is
      listed ("Probe") beside Classic eq and Warren. Delete the file after. (Done in the browser
      pane with `s41_probe.toml`; `tests/test_server.py` pins it too.)
- [ ] **[MUST] Theme, Race and the District lists** — Theme lists the twelve themes and Race the
      ten races in plain words ("Corrupted sanctum", "War city"); each District theme and race
      select lists the same.
- [ ] **[MUST] The Element select builds a lava outdoor dungeon** — Case a: Zone type Outdoor
      dungeon, **Element Lava**, seed 41, Generate. The build has a lava region (Regions 1) and
      the Content row says lava; walk out from the Spawn and find the lava patch in the landscape.
      Not looked at in the 3D viewer.

### WF.4 — Districts and "bare" in plain words (cases b and c)

- [ ] **[MUST] Districts read the same on the panel and in the warnings** — Case b: Dungeon, 12
      rooms, Districts ticked, Relationship Factional, every District theme Corrupted sanctum,
      seed 41. The Plan panel's Districts row reads **"District 1 — corrupted sanctum, District 2
      — corrupted sanctum"** and the warning reads **"Every District is corrupted sanctum."**
      Warnings that name a District number it from 1, as the panel and the map do (for example
      "Unknown District race: 'elf' ignored (District 2), using the zone's race.", which the page
      can't send; checked against the page's own code).
- [ ] **[MUST] "bare" means no decor** — Case c: Describe mode, "a bare tomb", seed 41. The Plan
      panel says **Decor none** and the build has no Props.

### WF.5 — A case is one link (task 7; case d)

- [ ] **[MUST] The link opens, fills and generates** — Open case d's link
      (<http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1>).
      The page switches to Controls, sets Zone type Outdoor dungeon, Race Giant and Rooms 12, and
      generates seed 1 at once (built in the browser pane on port 5190: 62,924 polygons). It is the
      same zone as posting `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon",
      "dungeon_race": "giant", "room_count": 12}, "seed": 1}` to `/api/generate`: the same plan
      but for Decor (the page sends `none`, the body leaves it unset; both build none), and a
      byte-identical `.glb`.
- [ ] **[MUST] The address becomes the case** — After any Generate the address bar is the link
      that rebuilds it: the mode, the controls that differ from their defaults, the seed the build
      used and `generate=1` (a random-seed wilderness with two edges changed read
      `/?mode=controls&zone_type=wilderness&edges=N:river,W:zoneline&seed=625559244&generate=1`).
      **⟳ reproduce** copies it. Paste it in a new tab: the same zone.
- [ ] **[MUST] A bad value says so** — Open
      `/?mode=controls&zone_type=wilderness&trees=jungle&room_count=99&bogus=1`. The page fills
      the wilderness but doesn't generate (no `generate=1`), and the warnings name each refusal:
      `trees="jungle" isn't one of none, sparse, normal, dense`, `room_count="99" isn't a whole
      number from 1 to 30`, `unknown key "bogus"`. Those controls stay at their defaults.
- [ ] **[SHOULD] The flat forms** — Two body fields are nested and read flat here: `edges=N:river,W:zoneline`
      (the sides named; the rest stay mountain) and `district_plan=tomb:goblin,,temple` (one entry per
      District, `theme[:race]`, blank for the relationship's choice). Say whether they read well.

### WF.6 — Known, not this step

- **The map still labels Districts with the raw Purpose** ("District 1 — corrupted_sanctum"):
  `generators/mapview.district_label` numbers from 1 but doesn't plain-word the Purpose. It is
  outside this step's files; a follow-up in the slice's archive.
- **The Element select is sent only when chosen**: "From theme" leaves it out, so the theme's
  element (a lava forge's lava) still applies.

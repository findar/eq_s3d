# Step 41: Web follow-ups

[Step 41](../pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) is part of [P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md). Passed by the
user on 2026-11-29 ("Step 41 passes").

## What changed

The page is easier to use. The orange warning banner only shows when the server's code really
changed, and you can close it. The Controls sit in a column on the left, so they never cover the
3D view. The lists of rule sets, themes and races come from the server, and there is a new
**Element** list (lava, ice, water). Districts are numbered from 1 and named in plain words. The
word "bare" in a description now means no decor. Best of all, a link can fill in the Controls and
build a zone, so every test is one click.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Tests 41.1 and 41.2 are about the page
itself, so they say what to do instead of giving a link.

## 41.1 The warning banner shows only when it should

The orange banner says the server is running old code. It should show when the server's Python
code changed, not when only the docs changed. You can close it.

- No link: these steps need the code changed under a running server, so they are for the lead
  to run.

- [ ] **[MUST]** After a change that touches only docs, reload the page. Is there **no** banner?
- [ ] **[MUST]** After saving a Python file the server uses, reload. Does the banner show as a
      row across the top, with the 3D view, Controls and side panel all starting below it?
- [ ] **[MUST]** Click the **×** on the banner. Does it go away, and stay away after a reload
      while its message is the same?

## 41.2 The Controls sit beside the 3D view

The Controls are a column on the left. The 3D view starts to the right of them, so nothing is
hidden behind them.

- [Link to test](http://localhost:5180/) (just open the page in Controls mode)

- [ ] **[MUST]** With the Controls open, is all of the 3D view visible to their right?
- [ ] **[MUST]** Close the Controls with the **›** button, or switch to Describe. Does the 3D view
      fill the space, without looking stretched?
- [ ] **[SHOULD]** On a small window (about 1024 wide), is the 3D view still wide enough with the
      Controls open?

## 41.3 The lists come from the server, and lava from the Element list

The Rule set, Theme and Race lists come from the server, so a new rule set shows up without
changing the page. Picking **Lava** in the new Element list gives an outdoor dungeon with lava.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&elemental_tint=lava&seed=41&generate=1)

- [ ] **[MUST]** Do Theme and Race list every theme and race in plain words ("Corrupted
      sanctum")? Do the District lists match them?
- [ ] **[MUST]** Does this lava outdoor dungeon have a lava patch in its landscape? Can you find
      it?
- [ ] **[MUST]** (For the lead) Copy a rule set in `rules/topology/` to a new name and reload. Is
      it in the Rule set list, with no page change?

## 41.4 Districts read the same everywhere

A dungeon split into Districts numbers them from 1 and names their themes in plain words, on the
panel and in the warnings.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&districts=1&district_relationship=factional&district_plan=corrupted_sanctum,corrupted_sanctum,corrupted_sanctum&seed=41&generate=1)

- [ ] **[MUST]** Does the Plan panel say "District 1 — corrupted sanctum, District 2 — corrupted
      sanctum"?
- [ ] **[MUST]** Does the warning say "Every District is corrupted sanctum."?

## 41.5 "bare" means no decor

Asking for "a bare tomb" builds a tomb with no decor at all.

- [Link to test](http://localhost:5180/?mode=describe&prompt=a+bare+tomb&seed=41&generate=1)

- [ ] **[MUST]** Does the Plan panel say **Decor none**, with no props in the rooms?

## 41.6 A test is one link

A link fills in the Controls and builds the zone. After every build, the address bar turns into
the link that rebuilds that same zone.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Did the link switch to Controls, set Outdoor dungeon, Giant and 12 rooms, and
      build seed 1 by itself?
- [ ] **[MUST]** After any build, copy the address bar (or click **⟳ reproduce**) and open it in a
      new tab. Is it the same zone?
- [ ] **[SHOULD]** Do the short forms for the two nested settings read well:
      `edges=N:river,W:zoneline` and `district_plan=tomb:goblin,,temple`?

## 41.7 A bad link says what's wrong

A link with a wrong value fills in what it can, keeps the rest at their defaults, and says what
it refused.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&trees=jungle&room_count=99&bogus=1)

- [ ] **[MUST]** Does the page fill in a wilderness but **not** build it (there's no
      `generate=1`)?
- [ ] **[MUST]** Do the warnings name all three problems: `trees` "jungle", `room_count` "99" and
      the unknown key `bogus`?

## Known, not this step

- **The map still shows District themes in code words** ("corrupted_sanctum"). This is open item
  [P-1-21](../pillars/P-1-web-app/OPEN.md#p-1-21).
- **"From theme" in the Element list sends nothing**, so a theme's own element (a lava forge's
  lava) still applies.

## Reference

<details>
<summary>Request bodies and builds</summary>

Tests 41.3, 41.4, 41.5 and 41.6 are cases a, b, c and d below.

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

</details>

# Requirements — S-504 The light of a dungeon (roadmap step 504)

> **STATUS: roadmap step 504, opened 2026-12-25.**
> Serves: Priority 3; G-1, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

Two things are wrong with a dungeon's light.

**The exported file lights the wrong places.** The page shows a zone's lamps where they stand. The game client reads the same file another way, which we had never checked. It takes a lamp's place a quarter turn from the walls, multiplies its colour in as it is stored, and adds the light each corner of a wall has of its own. Our file turns nothing, stores its colours for the page's way of reading, and gives the corners nothing. So in the game a room's lamp stands outside the room, and what it does reach is dark and far too strongly coloured ([design](design.md)).

**A room's lamp paints over its stone.** Each room has one lamp, coloured by the kind of room: orange in a barracks, violet at a shrine, cold blue in a bone room. That was chosen when every wall was grey. Each theme has a stone of its own now. An ice keep's barracks reads as tan sandstone, and a temple's white marble is orange in the hall, lilac at the altar and blue in the bone room. Over seven dungeons the lamp takes a quarter to a third of the stone from warm to cold or back.

The first is put right whatever the owner picks. The second waits for a pick.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-504-req-1"></a>S-504-Req-1 | In the game client a zone's lamps stand where the page shows them, and a dungeon's walls are as light and of the same colour as on the page | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-2"></a>S-504-Req-2 | The glTF gives a lamp the colour the page gives it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-3"></a>S-504-Req-3 | A dungeon's rooms have the light the owner picked, and a theme's stone reads as what it is under it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-4"></a>S-504-Req-4 | Rooms are as bright as the owner picked, and a deeper room is still a little darker | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- A zone with Districts keeps the light that tells one District from the next ([`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml)).
- Cities and outdoor zones, but for where their lamps stand and how a lamp's colour is stored: one function writes every zone's. The corners of their ground are stored white, which by the client's sum is full light by day and by night. The first release is dungeons only.
- The light on Props. A real zone gives each placed object its own; ours have none, and decor is off by default.
- How many lamps the page lights at once (eight).

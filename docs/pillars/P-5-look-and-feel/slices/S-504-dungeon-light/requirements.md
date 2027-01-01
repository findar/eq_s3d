# Requirements — S-504 The light of a dungeon (roadmap step 504)

> **STATUS: roadmap step 504, closed 2026-12-31.** Opened 2026-12-25.
> Serves: Priority 3; G-1, G-4
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillar: [P-5 Look and feel](../../PLAN.md).

## Introduction

Two things are wrong with a dungeon's light.

**In the game our dungeons are dark.** The page works a dungeon's light out as it draws. The game client doesn't: a real zone's file holds the light already worked out, one colour for each corner of its walls, and most lamps light only what moves. Our file holds no such light, so the client gives every wall the same dark grey, and no lamp of ours reaches one. Our lamps also stand a quarter turn from their rooms, by the client's way of reading their places. All this is read from the client's own program and files ([design](design.md)); nobody has compared the two on screen yet.

**A room's lamp paints over its stone.** Each room has one lamp, coloured by the kind of room: orange in a barracks, violet at a shrine, cold blue in a bone room. That was chosen when every wall was grey. Each theme has a stone of its own now. An ice keep's barracks reads as tan sandstone, and a temple's white marble is orange in the hall, lilac at the altar and blue in the bone room. Over seven dungeons the lamp takes a quarter to a third of the stone from warm to cold or back.

The first is put right whatever the owner picks. For the second the owner picked one of five lights on 2026-12-26: each lamp keeps its hue and loses half its colour ([archive](archive.md), decision 4).

The page adds a third. It opens a level with a wire ball round every lamp and every room's name in the air, so nobody sees the light as a player would.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-504-req-1"></a>S-504-Req-1 | In the game client a zone's lamps stand where the page shows them, and a dungeon's walls are as light and of the same colour as on the page | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-2"></a>S-504-Req-2 | The glTF gives a lamp the colour the page gives it | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-3"></a>S-504-Req-3 | A dungeon's rooms have the light the owner picked: a lamp still tells the kind of room by its hue, at half the colour it had, so more of the theme's own stone shows | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-4"></a>S-504-Req-4 | Rooms stay as bright as they are now, which is brighter than most of the client's own dungeons ([measured](design.md#how-bright)), and a deeper room is still a little darker | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-504-req-5"></a>S-504-Req-5 | The page opens a level as a player would see it: no lamp markers and no room names in the air until a switch turns them on. A link to one room still shows that room's name | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

## Not in this step

- A zone with Districts keeps the light that tells one District from the next ([`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml)).
- Cities and outdoor zones, but for their lamps: one function writes every zone's. By the same reading their ground gets no sun in the client ([archive](archive.md), "Follow-ups"). The first release is dungeons only.
- How many lamps the page lights at once (eight).

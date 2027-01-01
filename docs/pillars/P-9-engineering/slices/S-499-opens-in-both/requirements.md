# Requirements — S-499 Opens in both (roadmap step 499)

> **STATUS: roadmap step 499, closed 2026-12-31.** Opened 2026-12-25.
> Serves: Priority 0; G-4, G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

[The first release](../../../../../GOALS.md#first-release) ends with a level open in the EverQuest RoF2 client and in Godot. Little of that has been seen:

- **Godot:** one mine was walked, on 2026-12-21 ([step 463](../S-463-scene/cards/08-godot-look.md)). No other theme has been opened there.
- **The client:** two outdoor zones were loaded, on 2026-11-28 ([step 462](../S-462-client-proof/archive.md#notes)). No dungeon with today's pictures has been.

A program can open and walk a level in Godot with nobody watching, so all twelve themes go through it, now and again on the release's own code. The client needs a person, so there the look is short: three levels that hold between them everything a dungeon export can hold.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-499-req-1"></a>S-499-Req-1 | A level of each of the twelve themes opens in Godot 4.8 with no error or warning, every face in a picture, lit; and a body the player's size gets from the start to every room that needs no ladder and no drop. A script proves it | [P-9-Req-10](../../PLAN.md#p-9-req-10) |
| <a id="s-499-req-2"></a>S-499-Req-2 | Three levels, which hold between them everything a dungeon export can hold, open in the RoF2 client on the local server, and the owner has walked them | [P-3-Req-2](../../../P-3-rof2-eqemu/PLAN.md#p-3-req-2) |

## Not in this step

- Cities, wildernesses and outdoor dungeons: they are early.
- Other game engines, and a plugin for Godot.
- Doors that open, ladders you climb and water that moves in Godot: a game built on the level adds those.
- How fast the client draws a level ([P-3-12](../../../P-3-rof2-eqemu/OPEN.md#p-3-12), parked).

## Held files

None.

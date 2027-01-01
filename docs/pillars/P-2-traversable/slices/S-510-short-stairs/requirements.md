# Requirements — S-510 Shorter stairs (roadmap step 510)

> **STATUS: roadmap step 510, opened 2027-01-01.**
> Serves: Priority 3; G-1
> The owner picked both parts on 2027-01-01.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-2 Traversable](../../PLAN.md).

## Introduction

A stair takes about twelve times as long to walk as a hallway. Over eight themes at seeds 1 to 8 (12 rooms, moderate), a stair's walk is about 580 u (the median) and a level passage's 49 u: a fifth of the passages is 70 % of the walking done in passages.

Two things make it so. The tallest room of a dungeon sets the height between all its floors (`LayoutGenerator._stack_for`), so that one 60 u throne room makes every stair climb 96 u, where real zones' big stairs climb 35 u at the median ([`styles/dungeon.json`](../../../../../styles/dungeon.json), `vertical`). And a flight ends at a landing every 12 u ([step 117](../S-117-stair-shapes/tasks.md)), so that only a quarter of the walk is on steps: the rest crosses landings. Real zones' longest flight is 25 u at the median.

Tried on plans alone (tomb, warren and temple, seeds 1 to 4), floors 40 u apart with flights of 24 u take the median stair from 583 u to 199 u, and 19 of 35 stairs become one straight run.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-510-req-1"></a>S-510-Req-1 | Two floors of a dungeon lie about 40 u apart for a human (in body heights for every race), whatever its tallest room; a room that is taller has none over it that it would meet | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-510-req-2"></a>S-510-Req-2 | A flight climbs up to 24 u for a human, 4 body heights, before a landing | [P-2-Req-1](../../PLAN.md#p-2-req-1) |
| <a id="s-510-req-3"></a>S-510-Req-3 | The median stair's walk is at most 220 u over eight themes, and no dungeon loses a stair, a room or a loop it had for it | [P-2-Req-1](../../PLAN.md#p-2-req-1) |

## Not in this step

- Another shape of stair; the spirals and the dug pits stay, and gain only by the lower climb.
- The Verticality control's meaning: dramatic still has more floors than moderate.

## Held files

`generators/shapes/` is held by [phase 5](../../../../REARCHITECTURE.md): task 1 may edit the flights' numbers there.

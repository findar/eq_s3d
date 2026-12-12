# Requirements — S-428 Doorway frames (roadmap step 428)

> **STATUS: roadmap step 428, ready.** Drafted 2026-12-12 at master `d5f6d439` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user's look at step 414 (2026-12-11, goblin 59 room_1 to room_5, kobold 59 room_1 to room_10): "the entry doorway from room 1 to room 5 should blend in with the wall, unless the goal is to put an actual door here.  if that is the case we need to use distinct materials for doorways, right now it matches the wall." A corridor's **frame** Transition (`generators/transitions.py`, weights in `rules/rooms/transitions.toml`) stands jambs and a lintel at the doorway in the finer room's own wall material (`finish_transitions`), so it reads as a lump of wall, not a doorway ([P-5-336](../../OPEN.md#p-5-336)).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-428-req-1"></a>S-428-Req-1 | A doorway with no door blends into its wall: no frame pieces, the opening a plain cut flush with the wall | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-428-req-2"></a>S-428-Req-2 | A doorway the rules want a door in (a frame kept by a `door = true` rule, such as a vault's; never by a Gate, which leaves geometry alone) is framed in a distinct doorway material per theme (dressed stone, timber or the like, from the texture pack; set in the rules), never the wall's own | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

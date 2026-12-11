# Requirements — S-394 Race homes survey (roadmap step 394)

> **STATUS: roadmap step 394, done 2026-12-10.** Drafted 2026-12-09 at master `f079e010` by the lead, on the user, 2026-12-09 ("yes", to surveying stock race homes as the first step of [P-5-274](../../OPEN.md#p-5-274)).
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

The user, 2026-12-09: "i am mostly considering how a variety of races with different access to tools would otherwise create a home to live in, so how they shape the rooms, how tall, what features, etc. so while goblin shapes would be rough and entryways more crude, a human would use sharp angles and mostly symetry. also some rooms might be long and narrow, others open, and a variety of other possibilities including complex shapes like a dog bone". Today a race reaches a room's shape only through its finish (rough, hewn or built: [`rules/rooms/scales.toml`](../../../../../rules/rooms/scales.toml)); shape weights come from the wall style and room kind ([`rules/walls/`](../../../../../rules/walls/rough.toml)), and five shapes exist (`generators/outline.py` `SHAPES`). Before a race build profile is designed, this step measures how stock Classic to PoP race homes actually differ, over the attributes in [`design.md`](design.md). A survey and a proposal only: no generator code changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-394-req-1"></a>S-394-Req-1 | A measured survey of how stock race homes shape their rooms, by race, over the attributes in the design, and a proposed race build profile (its fields, and values per race from the survey) for the user to pick from | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

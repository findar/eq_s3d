# Requirements — S-395 Race baselines (roadmap step 395)

> **STATUS: roadmap step 395, done 2026-12-10.** Drafted 2026-12-08 at master `984ba57d` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 394 surveyed stock race homes and proposed a race build profile ([design](../S-394-race-homes/design.md)). The user's answers (2026-12-09, [step 394 task 3](../S-394-race-homes/cards/03-pick.md)) name better baselines: "we should look at thurgadin for dwarfs as a good example", "najena might be a good baseline to use" for dark elves (Neriak for colours and features), orcs "between goblins and dwarves", "kobold can use warrens as well", "there are also ice giants in permafrost and fire giants in solb to consider", "troll can use the same baseline as ogre", and for the city races' H, "let's try both and then we can decide". This step measures those zones with step 394's scripts and writes each race's profile values, so the build steps take numbers, not guesses. A survey only: no generator code changes.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-395-req-1"></a>S-395-Req-1 | Every race's profile values (fields 1-3 and 5-10 of step 394's design; mirroring is dropped) come from a named baseline: Thurgadin (dwarf), Najena (dark elf), Kael with Permafrost and Sol B (giant), the warren races (kobold), ogre (troll), between goblin and dwarf (orc); dwarf and dark elf given both ways, by the 6 u player and by their own H | [P-5-Req-1](../../PLAN.md#p-5-req-1) |

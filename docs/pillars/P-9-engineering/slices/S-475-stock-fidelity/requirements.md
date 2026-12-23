# Requirements — S-475 The brief gives the stock game's fidelity (roadmap step 475)

> **STATUS: roadmap step 475, opened 2026-12-22.**
> Serves: Priority 0; G-5
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillar: [P-9 Engineering](../../PLAN.md).

## Introduction

A fourth addition to step 1 of [phase 4d](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief). The owner opened it on 2026-12-22 to run now.

A picture an image model paints is smoother and richer than late-1990s game art, and looks out of place in an old dungeon. The brief already tells an art tool the stock game's brightness, contrast, colour strength and fine detail ([`styles/dungeon.json`](../../../../../styles/dungeon.json), `textures.look`), and the art tool now holds its pictures to them. Two things it still has to guess: how many colours a stock texture uses, and how big its finest detail is. This step measures both on the same stock textures and puts them in the brief.

The numbers are advice for an art tool. The brief's check does not judge them, and no build reads them.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-475-req-1"></a>S-475-Req-1 | Each measured style profile ([`styles/`](../../../../../styles/): dungeon, cave, city, outdoor) gains `textures.fidelity`: the 10th, 50th and 90th percentile, over the same stock textures its look was measured on, of the colours a texture uses and of its finest detail's size | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-475-req-2"></a>S-475-Req-2 | A command measures it from the stock install (`EQ_PATH`) and writes only the new key: every number already in a profile keeps its bytes. A run with no install changes nothing and says so | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-475-req-3"></a>S-475-Req-3 | The brief's `slots.json` gains `fidelity_bands`, by look profile, beside `look_bands`; [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md) says how each number is measured, so an art tool can measure its own picture the same way | [P-9-Req-7](../../PLAN.md#p-9-req-7) |
| <a id="s-475-req-4"></a>S-475-Req-4 | No field that exists changes; no build changes; no held file is edited | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

## Held files

While this step runs, only its task edits these: `analyzer/style_builder.py`, `styles/dungeon.json`, `styles/cave.json`, `styles/city.json`, `styles/outdoor.json`, `scripts/measure_fidelity.py` (new), `generators/textures/brief.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_profile.py`, `tests/fixtures/brief/`.

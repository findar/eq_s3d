# P-6 Iterative feedback — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

## Goal

A user refines the zone they have instead of starting over: "make the boss room bigger",
"reroll the decor", "undo that". An edit changes only what was asked, never leaves a broken zone,
and every version stays reachable.

## Scope

- Versions of a zone (`output/web/<zone>/v<n>/`, parent links) and the version stepper.
- Rerolls and partial rebuilds from saved stages ([`generators/rebuild.py`](../../../generators/rebuild.py)).
- Chat edits: interpretation ([`ai/edits.py`](../../../ai/edits.py), [`ai/llm_edits.py`](../../../ai/llm_edits.py)), application
  ([`generators/edits.py`](../../../generators/edits.py), [`generators/resize.py`](../../../generators/resize.py)), the Feedback box ([`web/src/feedback.ts`](../../../web/src/feedback.ts)).
- Undo and redo.
- Keeping one room's decor from the room view ("Use in zone").

## Non-goals

- Server-side sessions, their expiry times and eviction: dropped by [umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision) (the
  versions on disk are the history).
- Editing rule recipes from the page ([P-6-7](OPEN.md#p-6-7) is a candidate, not in scope yet).

## Requirements

The parents were amended by [umbrella decisions 35](../../umbrella/design.md#decisions-made-in-this-revision) and [37](../../umbrella/design.md#decisions-made-in-this-revision).

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-6-req-1"></a>P-6-Req-1 | Feedback text is turned into edits on the current zone | [ZG-Req-18](../../umbrella/requirements.md#requirement-18-sessions-and-feedback-interpretation) | Built on versions, with no Session store ([umbrella decision 37](../../umbrella/design.md#decisions-made-in-this-revision), part A1): a rule interpreter turns text into edit ops; a language model is optional, with the rules as fallback |
| <a id="p-6-req-2"></a>P-6-Req-2 | An edit changes only what was asked, and an edit that fails is not applied | [ZG-Req-19](../../umbrella/requirements.md#requirement-19-edit-application-and-acceptance) | Built for purpose, locks, room and decor rerolls, decor level, regenerate and four resizes. Six ops answer "not yet supported" ([P-6-1](OPEN.md#p-6-1)) |
| <a id="p-6-req-3"></a>P-6-Req-3 | History, undo and redo | [ZG-Req-20](../../umbrella/requirements.md#requirement-20-history-undo-and-redo) | Built: undo opens the parent version and redo the newest child, on the page with no server call; an edit made from an older version branches from it |

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-6-Req-1](#p-6-req-1) | [step 18](slices/S-18-edits/tasks.md) |
| [P-6-Req-2](#p-6-req-2) | [step 16](slices/S-16-partial-rebuild/tasks.md) (partial rebuild), [step 18](slices/S-18-edits/tasks.md) |
| [P-6-Req-3](#p-6-req-3) | [step 16](slices/S-16-partial-rebuild/tasks.md) (versions), [step 18](slices/S-18-edits/tasks.md) (undo and redo) |

## Slices

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| 16 | [`zone-generator-partial-rebuild`](slices/S-16-partial-rebuild/tasks.md) | done 2026-11-17 | 19 | A reroll is the next version; decor rebuilds from the parent's saved stages, byte-identical to a full build |
| 18 | [`zone-generator-edits`](slices/S-18-edits/tasks.md) | done 2026-11-18, acceptance skipped | 22 | Chat edits on versions; undo and redo along parent links |
| 50 | [`S-50-edit-followups`](slices/S-50-edit-followups/tasks.md) | in flight | — | A rebuild keeps edits; the tint follows the rooms ([P-6-2](OPEN.md#p-6-2), [P-6-3](OPEN.md#p-6-3)) |
| 61 | [`S-61-edit-ops`](slices/S-61-edit-ops/tasks.md) | in flight | — | Verticality, topology and region edits ([P-6-1](OPEN.md#p-6-1), four of six ops) |
| 73 | [`S-73-rebuild-edits`](slices/S-73-rebuild-edits/tasks.md) | done 2026-12-09 | 5 | set_topology; edits and regions through a rebuild (P-6-2, P-6-9, P-2-17, P-2-23) |
| 80 | [`S-80-edit-tint`](slices/S-80-edit-tint/tasks.md) | in flight | — | Tint shape; District ids (P-6-3, P-6-5) |
| 85 | [`S-85-room-edits`](slices/S-85-room-edits/tasks.md) | done 2026-12-09 | 5 | Add and remove rooms; no-op loops (P-6-1, P-6-10, P-6-12) |
| 93 | [`S-93-outdoor-edits`](slices/S-93-outdoor-edits/tasks.md) | in flight | — | Outdoor dungeon edits; depths and drop labels (P-6-11, P-6-14, P-6-15) |
| 99 | [`S-99-hill-edits`](slices/S-99-hill-edits/tasks.md) | done 2026-12-09 | 5 | Depths; resize and loops under a hill (P-6-16, P-6-17, P-6-18) |
| 161 | [`S-161-district-sync`](slices/S-161-district-sync/tasks.md) | done 2026-12-03 | 2 | District and depth records after room edits (P-6-5, P-6-12, P-6-15) |
| 165 | [`S-165-add-room-reach`](slices/S-165-add-room-reach/tasks.md) | done 2026-12-03 | 2 | Rooms added beside crowded or stacked anchors (P-6-13, P-6-1) |
| 175 | [`S-175-outdoor-room-edits`](slices/S-175-outdoor-room-edits/tasks.md) | done 2026-12-03 | 2 | Room edits under a hill (P-6-14, P-6-17) |
| 180 | [`S-180-hill-loops`](slices/S-180-hill-loops/tasks.md) | done 2026-12-04 | 2 | More loops under a hill (P-6-18, P-6-19) |
| 181 | [`S-181-resize-note`](slices/S-181-resize-note/tasks.md) | done 2026-12-04 | 2 | A resize note that reads right (P-6-21) |
| 184 | [`S-184-loop-replay`](slices/S-184-loop-replay/tasks.md) | done 2026-12-04 | 2 | A hill loop kept on a replan (P-6-23) |
| 189 | [`S-189-narrow-clash`](slices/S-189-narrow-clash/tasks.md) | done 2026-12-04 | 2 | A narrow that slides a door (P-6-22) |
| 191 | [`S-191-door-slide`](slices/S-191-door-slide/tasks.md) | done 2026-12-04 | 2 | Narrows slide doors inward (P-6-25) |
| 192 | [`S-192-moved-loop-note`](slices/S-192-moved-loop-note/tasks.md) | done 2026-12-04 | 2 | A moved hill loop is reported (P-6-24) |
| 197 | [`S-197-both-doors`](slices/S-197-both-doors/tasks.md) | done 2026-12-04 | 2 | Narrows slide both ends and every door (P-6-26, P-6-27) |
| 198 | [`S-198-replay-words`](slices/S-198-replay-words/tasks.md) | done 2026-12-04 | 2 | Replay warnings in plain words (P-6-28) |
| 207 | [`S-207-u-hall-doors`](slices/S-207-u-hall-doors/tasks.md) | done 2026-12-04 | 2 | Narrows slide a bent hall's door (P-6-29) |
| 209 | [`S-209-far-doors`](slices/S-209-far-doors/tasks.md) | done 2026-12-04 | 2 | Narrows slide a far door too (P-6-30, P-6-31) |
| 213 | [`S-213-narrow-speed`](slices/S-213-narrow-speed/tasks.md) | done 2026-12-04 | 2 | A narrow's slide search quicker (P-6-33) |
| 220 | [`S-220-last-narrows`](slices/S-220-last-narrows/tasks.md) | done 2026-12-04 | 2 | The last clamped narrows reach their share |
| 250 | [`S-250-resize-regions`](slices/S-250-resize-regions/tasks.md) | done 2026-12-05 | 2 | A resize carries a room's regions |
| 255 | [`S-255-narrow-clamp`](slices/S-255-narrow-clamp/tasks.md) | done 2026-12-05 | 2 | A narrow clamps to its lava pool |
| 293 | [`S-293-rebuild-keeps-edits`](slices/S-293-rebuild-keeps-edits/tasks.md) | done 2026-12-06 | 2 | A seed rebuild keeps an edit |
| 342 | [`S-342-look-focus`](slices/S-342-look-focus/tasks.md) | done 2026-12-09 | 6 | Focus links, a feature gallery and pre-built look links |
| 373 | [`S-373-edit-flash`](slices/S-373-edit-flash/tasks.md) | done 2026-12-16 | 4 | An edit's tint flashes and fades (80.1 and 361.1 looks) |

Also served by: [step 12](../P-8-world/slices/S-12-world-sockets/tasks.md) (the stage hand-offs that make partial rebuild possible; P-8), [step 15](../P-5-look-and-feel/slices/S-15-decor-rules/tasks.md)
(the room view and its "Use in zone"; P-5), [step 19](../P-7-engaging/slices/S-19-quality/tasks.md) (an edit outside the quality bands is built
and marked `edit_outside_bands`; P-7).

Nothing here has been looked at in person: both slices skipped their acceptance pass.

The manual finishing pass that the [project README](../../../README.md) promises (the output is
"a starting point for a manual authoring pass") has no support yet; see [P-6-8](OPEN.md#p-6-8).

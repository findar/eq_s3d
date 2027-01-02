# P-1 Web app and controls — plan

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary); IDs follow
[`docs/STYLE.md`](../../STYLE.md).

## Goal

The browser is the main way to make a zone, and the controls are the only way in. Every
parameter the plan understands is a control, normalised the same way whether the page or the
command line set it.

## Scope

- The page ([`web/`](../../../web)): one Generate button, the Controls groups,
  the 3D view, the side panel, the version stepper, and warnings in words.
- The plan ([`ai/schema.py`](../../../ai/schema.py), [`ai/expand.py`](../../../ai/expand.py)): controls become one `ZonePlan`.
- The CLI ([`main.py`](../../../main.py)), the secondary surface.
- The zone vocabulary ([umbrella decision 19](../../umbrella/design.md#decisions-made-in-this-revision)): field names and value lists.

## Non-goals

- What the zone looks like (P-5) or how it's laid out (P-7). This pillar exposes their levers.
- The map and file downloads (P-4), edits and versions (P-6), and export (P-3).
- Sign-in or many users: the server is local-only (P-9, [ZG-Req-30](../../umbrella/requirements.md#requirement-30-local-server-security-and-session-limits)).

## Requirements

| ID | Requirement | Parent | Status now |
|---|---|---|---|
| <a id="p-1-req-1"></a>P-1-Req-1 | One way to generate, the controls, producing the zone they say | [ZG-Req-1](../../umbrella/requirements.md#requirement-1-explicit-generation-modes) | Built in [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) wave 5. [Step 14](slices/S-14-web-cleanup/tasks.md) turned the two buttons into one switch. **Replaced** by [step 464](../P-9-engineering/slices/S-464-no-prompt/tasks.md): the controls are the one way in |
| <a id="p-1-req-2"></a>P-1-Req-2 | Every plan parameter is a control, and every plan is normalised the same predictable way | [ZG-Req-2](../../umbrella/requirements.md#requirement-2-control-coverage-and-plan-normalisation) | Mostly built: `ZonePlan.from_controls` feeds into `validate`. Gaps: the CLI has no theme, race, winding or hall-length flags ([P-1-8](OPEN.md#p-1-8)), and the rule-set, theme and race lists are hard-coded in [`web/index.html`](../../../web/index.html) ([P-1-4](OPEN.md#p-1-4)) |
| <a id="p-1-req-3"></a>P-1-Req-3 | Only zone types that pass the gate are offered | [ZG-Req-3](../../umbrella/requirements.md#requirement-3-zone-type-availability) | Built: the server route `/api/zone_types`. All four types have been enabled since steps [1](../P-5-look-and-feel/slices/S-1-wilderness/tasks.md) and [5](../P-7-engaging/slices/S-5-outdoor-dungeon/tasks.md) |

Also binding, though it is a design decision rather than a requirement: [umbrella decision 19](../../umbrella/design.md#decisions-made-in-this-revision),
the zone vocabulary (one field per axis, closed value lists). It is half built. The rename of
`theme` to `zone_type` landed in [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md). The content renames (`purpose`, `builder`, `inhabitants`,
`element`, `room_type`, and a new `condition` axis) never landed and are no longer wanted: today's field names stay ([P-1-15](OPEN.md#p-1-15), closed 2026-12-24).

## Traceability

Which slices served each requirement. (Kept by hand; generating it from the slices is [P-9-20](../P-9-engineering/OPEN.md#p-9-20).)

| Requirement | Served by |
|---|---|
| [P-1-Req-1](#p-1-req-1) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) (wave 5), [step 14](slices/S-14-web-cleanup/tasks.md) |
| [P-1-Req-2](#p-1-req-2) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) (wave 5), steps [26](../P-5-look-and-feel/slices/S-26-winding-control/tasks.md), [30](../P-7-engaging/slices/S-30-hall-length/tasks.md) and [31](../P-7-engaging/slices/S-31-district-races/tasks.md) (new sliders and controls) |
| [P-1-Req-3](#p-1-req-3) | [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) (wave 4), steps [1](../P-5-look-and-feel/slices/S-1-wilderness/tasks.md) and [5](../P-7-engaging/slices/S-5-outdoor-dungeon/tasks.md) (enabling `wilderness` and `outdoor_dungeon`) |

## Slices

A slice is one roadmap step (one spec). This pillar's own slices come first, then slices filed
under another pillar that also served this one.

| Step | Spec | Status | Commits | What it did |
|---|---|---|---|---|
| Phase "web" (pre-spec, [Web app](../P-9-engineering/history/ROADMAP-2026-11-28.md#web-app)) | — | done | (before specs) | FastAPI and Three.js app: generate, first-person walk, overlays, seed input |
| Phase 3 (pre-spec, [Prompt-driven generation](../P-9-engineering/history/ROADMAP-2026-11-28.md#prompt-driven-generation)) | — | done | (before specs) | The rule planner (no API) and the LLM drop-in |
| [step 14](slices/S-14-web-cleanup/tasks.md) | [`zone-generator-web-cleanup`](slices/S-14-web-cleanup/tasks.md) | done 2026-11-14 | 11 | Only the controls that apply; six aligned groups; the Describe / Controls switch |
| [step 41](slices/S-41-web-followups/tasks.md) | [`S-41-web-followups`](slices/S-41-web-followups/tasks.md) | done 2026-11-29 | 8 | The stale banner, the Controls' place and lists from the server, an Element select, plain District and Purpose names ([P-1-1](OPEN.md#p-1-1), [P-1-2](OPEN.md#p-1-2), [P-1-4](OPEN.md#p-1-4), [P-1-11](OPEN.md#p-1-11), [P-1-18](OPEN.md#p-1-18), [P-1-19](OPEN.md#p-1-19)) |
| [step 44](slices/S-44-web-polish/tasks.md) | [`S-44-web-polish`](slices/S-44-web-polish/tasks.md) | done 2026-12-23 | 1 merge | The Decor tooltip, control values set by script, keys in sliders ([P-1-5](OPEN.md#p-1-5), [P-1-6](OPEN.md#p-1-6), [P-1-7](OPEN.md#p-1-7)) |
| [step 46](slices/S-46-cli-planner/tasks.md) | [`S-46-cli-planner`](slices/S-46-cli-planner/tasks.md) | done 2026-12-23 | 1 merge | CLI flags for every control, a race with no theme, the cave words ([P-1-8](OPEN.md#p-1-8), [P-1-10](OPEN.md#p-1-10), [P-1-17](OPEN.md#p-1-17)) |
| [step 48](slices/S-48-names/tasks.md) | [`S-48-names`](slices/S-48-names/tasks.md) | done 2026-12-23 | 5 | One plain-word rule, map labels apart, race homes as rule data ([P-1-23](OPEN.md#p-1-23), [P-1-24](OPEN.md#p-1-24), [P-4-6](../P-4-true-layout/OPEN.md#p-4-6)) |
| [step 58](slices/S-58-prompt-words/tasks.md) | [`S-58-prompt-words`](slices/S-58-prompt-words/tasks.md) | retired | — | Prompt words choose the topology ([P-1-9](OPEN.md#p-1-9)) |
| 63 | [`S-63-page-fixes`](slices/S-63-page-fixes/tasks.md) | done 2026-12-23 | 1 merge | Script-set values on the panel, tooltips, WASD on focus, the rule set in the readout ([P-1-5](OPEN.md#p-1-5), [P-1-6](OPEN.md#p-1-6), [P-1-7](OPEN.md#p-1-7), [P-1-22](OPEN.md#p-1-22), [P-1-25](OPEN.md#p-1-25)) |
| 70 | [`S-70-page-followups`](slices/S-70-page-followups/tasks.md) | done 2026-12-09 | 5 | Header focus, plan types, race homes as data (P-1-24, P-1-27, P-1-28) |
| 77 | [`S-77-page-readout`](slices/S-77-page-readout/tasks.md) | done 2026-12-09 | 5 | The rule set in the readout; loading when hidden (P-1-25, P-1-29) |
| 82 | [`S-82-page-words`](slices/S-82-page-words/tasks.md) | done 2026-12-09 | 5 | Page focus and types; topology words (P-1-30, P-1-31, P-1-32, P-1-33) |
| 89 | [`S-89-planner-followups`](slices/S-89-planner-followups/tasks.md) | done 2026-12-23 | 1 merge | Readout and words; planners (P-1-5, P-1-10, P-1-34, P-1-35) |
| 98 | [`S-98-page-tidy`](slices/S-98-page-tidy/tasks.md) | done 2026-12-23 | 1 merge | Outdoor loop words; one list, plain names (P-1-21, P-1-36, P-1-37, P-1-38) |
| 104 | [`S-104-hill-words`](slices/S-104-hill-words/tasks.md) | done 2026-12-02 | 2 | Hill words (P-1-39) |
| 115 | [`S-115-landscape-words`](slices/S-115-landscape-words/tasks.md) | done 2026-12-02 | 2 | Landscape words (P-1-40) |
| 123 | [`S-123-prompt-words`](slices/S-123-prompt-words/tasks.md) | done 2026-12-02 | 3 | Outdoor dungeon words; layout words (P-1-9, P-1-41) |
| 129 | [`S-129-city-words`](slices/S-129-city-words/tasks.md) | done 2026-12-02 | 2 | A city word beside a wilderness word (P-1-42) |
| 223 | [`S-223-texture-control`](slices/S-223-texture-control/tasks.md) | done 2026-12-08 | 4 | The page chooses a build's textures |
| 229 | [`S-229-texture-reach`](slices/S-229-texture-reach/tasks.md) | done 2026-12-04 | 2 | Textures from Describe mode and the CLI, named in the readout |
| 238 | [`S-238-texture-record`](slices/S-238-texture-record/tasks.md) | done 2026-12-05 | 2 | A build records the texture mode that drew it |
| 243 | [`S-243-texture-labels`](slices/S-243-texture-labels/tasks.md) | done 2026-12-05 | 2 | The texture choices described as they draw |
| 253 | [`S-253-lava-light`](slices/S-253-lava-light/tasks.md) | done 2026-12-05 | 2 | A lava pool lights its pit in the preview |
| 312 | [`S-312-village-words`](slices/S-312-village-words/tasks.md) | done 2026-12-07 | 2 | A village in open country plans a wilderness (P-1-43) |
| 313 | [`S-313-race-homes-data`](slices/S-313-race-homes-data/tasks.md) | done 2026-12-07 | 2 | Race homes as rule data (P-1-24) |
| 417 | [`S-417-rule-editor`](slices/S-417-rule-editor/tasks.md) | done 2026-12-23 | 2 merges | A typed rule editor in the browser, its lists taken from the loaders |
| 511 | [`S-511-decoration-gallery`](slices/S-511-decoration-gallery/tasks.md) | in flight | — | A page that shows every decoration in 3D, by style and kind, beside the textures page |

Also served by: [M1](../P-2-traversable/slices/S-M1-controls-traversability/tasks.md) (waves 2 and 5: the `zone_type` rename, the two modes, `from_controls`, the
Controls panel; filed under P-2), [step 19](../P-7-engaging/slices/S-19-quality/tasks.md) (the quality banner; P-7), [step 26](../P-5-look-and-feel/slices/S-26-winding-control/tasks.md) (the Winding slider;
P-5), [step 30](../P-7-engaging/slices/S-30-hall-length/tasks.md) (the Hall length slider; P-7), [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) (the District race and intrusion controls;
P-7).

## Next candidates

From this pillar's [`OPEN.md`](OPEN.md): a stale-code banner that can be dismissed ([P-1-1](OPEN.md#p-1-1)),
controls listed by the server instead of hard-coded ([P-1-4](OPEN.md#p-1-4)), and the CLI catching up with the page
([P-1-8](OPEN.md#p-1-8)).

# Requirements — S-342 Look focus (roadmap step 342)

> **STATUS: roadmap step 342, done 2026-12-09.** Drafted 2026-12-07 at master `bc163e81` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

The user, 2026-12-07, on how they check new room features: "one thing i would be interested in is if we could optimize how we test these new room generated features. similar to how we regenerate rooms, if the purpose is to display a singular room generated item could we display it that way? would there be any real benefit or would it be better to use these kinds of shared generations". The lead's answer: keep the full zone build as the thing approved, since many failed looks were at joins (314's breach hole, 317's seam between rooms, 319's dirt at a door, 323's fed column) that a room built alone would hide; save the time spent finding and seeing the feature instead. The user: "Yes, open it".

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-342-req-1"></a>S-342-Req-1 | A look link can name a room, door or region to focus: the page builds the real zone, flies the camera to it, and hides the rest (labels, other rooms, wireframes) with a toggle to bring the neighbours back | [P-6-Req-1](../../PLAN.md#p-6-req-1) |
| <a id="s-342-req-2"></a>S-342-Req-2 | A feature gallery shows one feature kind across many seeds of the real pipeline, each room cut out of its own build, side by side | [P-6-Req-1](../../PLAN.md#p-6-req-1) |
| <a id="s-342-req-3"></a>S-342-Req-3 | The look links waiting on the user are built ahead, so each opens at once | [P-6-Req-1](../../PLAN.md#p-6-req-1) |

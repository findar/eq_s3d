# Requirements — S-64 Test hygiene (roadmap step 64)

> **STATUS: roadmap step 64, done 2026-12-01.** Drafted 2026-11-30 at master `13d6dbc` by the lead, on the user, 2026-11-30: "Keep on going maximum speed ahead".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md), [P-1 Web app](../../../P-1-web-app/PLAN.md).

## Introduction

Four items that make test runs slow or flaky: [P-9-26](../../OPEN.md#p-9-26) `core/pfs.py` `_read_entry` copies the rest of the archive for every entry (18 s and once a `MemoryError` on a 20 MB `.eqg`); [P-9-27](../../OPEN.md#p-9-27) `test_versions` depends on test order; [P-1-26](../../../P-1-web-app/OPEN.md#p-1-26) `test_zoneplan_normalisation` fails on the thorough profile; [P-1-17](../../../P-1-web-app/OPEN.md#p-1-17) `test_cave_words_mean_dungeon` fails on the thorough profile ("cave outdoor dungeon").

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-64-req-1"></a>S-64-Req-1 | Reading a PFS entry costs that entry, not the archive; every archive read stays byte-identical | [P-9-Req-1](../../PLAN.md#p-9-req-1) |
| <a id="s-64-req-2"></a>S-64-Req-2 | Every test passes in any order and on the thorough profile, each by fixing the code or the test's own wrong claim, never by narrowing what it checks | [P-9-Req-1](../../PLAN.md#p-9-req-1) |

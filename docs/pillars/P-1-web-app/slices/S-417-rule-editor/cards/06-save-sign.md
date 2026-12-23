# 6 — A save you can see

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-417-Req-1](../requirements.md#s-417-req-1). The 417.3 look stopped at its first check on 2026-12-23, on the Pages site: after a click on **Save** nothing on the page made it plain that the file was saved. Either the save failed without a word, or it worked and the sign was too faint. Find which, then make both a save and a failed save plain to see.

What Save does today (`save()` in [`web/src/rules.ts`](../../../../../../web/src/rules.ts), read at master `2fbe13ed`):

- It posts the edit to `POST /api/rules/save` (`save_rule` in [`server/app.py`](../../../../../../server/app.py); on the Pages site the page's own worker answers it and keeps the edit in the browser, `web/src/browser/`).
- On a 200 it changes one line of small text, `#status` under the file bar, from "The loader takes it. Not saved yet." to "Saved rooms/layouts.toml. ..." in the same green, and greys **Revert**. That is the only sign.
- The **Save** button itself never changes: it stays lit after a save, with or without a change to save (`syncButtons` greys it only while the check fails), and shows nothing while the post runs.
- If the post throws (no answer, or an answer that isn't JSON) nothing catches it (`void save()` on the click), so the page shows nothing at all.

Where the sign goes: on the **Save** button (busy while the post runs, then "Saved" for a moment, then greyed until the next change), and in `#status`, set apart from the check's line (a tick and the time, or a short flash) so a save can't be mistaken for the line that was there before. A throw or a refusal shows in `#status` in the bad colour and leaves the button lit.

## Done when
- [x] The commit body says which it was on the Pages build (the save failed, or it worked with too faint a sign) and how it was reproduced: `cd web; npx vite build`, then `python scripts/pages_smoke.py <the built site's address>` with its rule-file save, and the same click by hand on the page.
- [x] After a click on Save with a change the loader takes: the button shows the save and is then greyed until the next change, and `#status` reads "Saved <path>" in a way that differs from the line before the click. A save that fails or throws shows why in `#status`. A check for both in `scripts/pages_smoke.py` (the page's Save button clicked, not the route called), named in the commit.
- [x] `cd web; npx vite build` passes; `python -m pytest tests/test_rule_schema.py -q` green.
- [x] 417.3 in `docs/acceptance/LOOKS.md`: its first check names the new sign, and the "Hold off" note is gone from its section; `python scripts/check_links.py` clean.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md): movement keys suppressed while typing in a field (this page has no 3D view, so none to add).
- "Build in the viewer" calls `save()` too and reads what it returns: keep that.
- The commit-message hook blocks two frontend tool names ([`AGENTS.md`](../../../../../../AGENTS.md), "Commits and branches").

## Result
✔ 43e20686 · quick 6002 passed; gate and full: lead batch

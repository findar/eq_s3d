# 2 — The server and the page work from controls only

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-464-Req-3](../requirements.md#s-464-req-3), [S-464-Req-4](../requirements.md#s-464-req-4). The generate route's prompt mode, the edit route's `text`, the page's Describe tab and the feedback box's free text go.

## Done when
- [x] A request with a `prompt` or `mode: prompt`, and an edit with `text`, get a 400 that says to use controls or ops (a test each).
- [x] A version saved from a description rebuilds and takes an edit from its saved plan (a test with a saved request).
- [x] An old address with `mode=describe` opens the page on Controls with one line saying descriptions are gone.
- [ ] The page builds, the Pages smoke passes, and a generate, a decor reroll and an edit work in the browser (screenshots in the session, no look).
- [x] `python scripts/equiv.py check` (full list, heavy lock): the same, or one `Behaviour:` commit for `server_dungeon`'s answer alone, naming the fields that went.

## Pitfalls
- The feedback box may do more than read text: keep every op the page can send without words ([D-3](../../../../../REARCHITECTURE.md#what-the-owner-decides-first)), and list in the archive any op that only words could ask for.
- `warm_key` separates prompts from controls: a stale warm build must not be served.
- The page also runs without a server, through `server/browser.py`.

## Result
303a6289, e00edbb3 · 549 passed; the Pages build passes and was tried by hand in a browser, but `scripts/pages_smoke.py` has not run: it needs playwright, which this machine lacks. The Pages workflow runs it on the push.

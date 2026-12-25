# 2 — The judges' page and the score

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-498-Req-4](../requirements.md#s-498-req-4).

## Done when
- [ ] `docs/acceptance/BLIND.md` holds, in this order: what the look is for; how to run it, as commands; the judges' instructions, word for word; the form of their answers; how the checker tests each kind of fault; the rule for a pass. The instructions and the forms are the ones used on 2026-12-25: `JUDGED`, `CHECKED` and the two prompts in `C:\Users\andre\.claude\projects\F--Dev-Projects-eq-s3d\c05600f5-638f-4c3b-b434-98cd27e9feba\workflows\scripts\judge-random-dungeons-wf_22a013b4-e17.js`, with the folder paths taken out.
- [ ] The rule, as it stands: a theme passes when its zone's verdict is "pass" and no fault a player would notice at once is confirmed. A look counts only if the judges found at least two thirds of the planted faults.
- [ ] `python scripts/blind_look.py score --name <run> <answers.json>...` prints the table for a results page (theme, mean score, verdict, what gives it away most), the planted faults found and missed, and every "at once" fault left to check. Tried on a made-up answer file of three pictures.
- [ ] [`docs/acceptance/README.md`](../../../../../acceptance/README.md) links the page.
- [ ] `python scripts/check_links.py` is clean; lint exits 0.

## Pitfalls
- The judges must not learn the project, the theme names or that faults are planted: nothing in their instructions may say so.

## Result

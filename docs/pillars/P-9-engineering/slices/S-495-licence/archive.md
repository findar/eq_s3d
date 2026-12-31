# Archive — S-495 One licence, and its notices

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `d6701e1d` | The two pieces of code that followed a GPL program are gone |
| 2 | `c0dc79ba` | PolyForm Noncommercial 1.0.0, with its whole text, named by the README, the package and the credits; the Stay Retro mushrooms removed |
| 3 | `8b02c223` | The licence, the credits and three.js's notice travel with the package and the site |

Merged in `caeaf3f3`.

## Decisions

1. Opening (2026-12-25): the code that follows the GPL server is removed, not written again. Its only users are two surveys that are done, and a second version by someone who knows the first would follow it too. Older commits still hold it: only new versions are clean.
2. The two column tables in `generators/sqlexport.py` stay. They are the names of the database an export loads into; they match the server's in name and order because they must.
3. The owner's answers, 2026-12-25: the licence is PolyForm Noncommercial 1.0.0; the copyright line names Andrew Hodge; no extra permission is given for levels in games that are sold, so making one is a commercial use and needs asking first; the Stay Retro mushrooms go, because their page asks people not to hand them on.
4. An `EQTZ` area's ground is now `EqtzZone.ground_at` at its own point (0 where there is none): 13 of the 121 stock water boxes moved by over 0.5 u, direwind's by 154 u. No recorded number was measured again.
5. The owner's decision, 2026-12-25: the painted pictures in `packs/painted_all/` keep MIT, the ones added later too. Anyone may use or sell a picture; the noncommercial terms cover the code and the levels it makes. Replaced by decision 6.
6. The owner's decision, 2026-12-30: the painted pictures in `packs/painted_all/` are PolyForm Noncommercial 1.0.0 like the code, so that all the art we hand out is non-commercial. Pictures published before stay MIT for whoever has them; the CC0 packs and three.js's notice stay.

## Follow-ups

## Notes

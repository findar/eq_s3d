# 6 — Look: a cave, a mine's gallery and a hewn hall

Index entry: [`tasks.md`](../tasks.md) task 6.

**Type: human. Agents never tick this.** It waits on the owner and blocks only the close; other work goes on meanwhile.

## Goal
The owner says whether natural walls now read as rock: 488.1 to 488.3 in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) (task 5 adds the section). 488.2 also answers 459.3, which [step 459's task 4](../../../../P-7-engaging/slices/S-459-hall-variety/tasks.md) waits on.

## Done when
- [ ] The owner answers 488.1, 488.2 and 488.3.

## Pitfalls
- If the walls lean but still read too smooth, the first thing to try is the rule data (`depth_h`, `knee`), which needs no code. In a corridor it can give little: the 2 H of clear width is nearly spent ([`design.md`](../design.md#what-the-prototype-found)).

## Result


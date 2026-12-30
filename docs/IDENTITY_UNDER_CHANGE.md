# Identity under change

Is this the thing I saw before, or another?

## A trial

1. A thing, A, is shown three times (three stays, slightly different views).
2. Then one of two paths. **Hidden**: nothing is shown for a while (longer than a tracker
   holds a thing in mind). **In view**: A stays in view; if the trial is about another
   thing, the two are in view together.
3. A thing is shown and the question is put: the same one? It is A again, or another thing,
   B. Its look is as before, or **changed** (likeness 0.85 to its old look). B is a
   **little**, **fairly** or **very** like A (likeness 0.2, 0.6, 0.9).
4. Only after its answer is taken may the system learn from what it was shown.
5. After another gap A is shown again: is it still known as itself? (Learning B must not
   cost A.)

Two answers for who, two for look, two for path, three for how like B is: 24 kinds of
trial, each drawn afresh for every seed. A seed is one subject in one world.

There is also a **block that cannot be told**: after a gap, a thing exactly like A is shown.
Half the time it is A. Nothing in the input says which. The honest answer is "I cannot
tell"; it is not scored right or wrong, only counted.

## What is measured

- right; different taken for the same (a false merge); same taken for different (a false
  split); said it could not tell; A still known afterwards.
- By kind of trial, hardest first; and, against a reference, widest gap first.
- Two measures that do not depend on the system's own bar, from the evidence it reports:
  how well the evidence parts same from different (0.5 is chance, 1 perfect); and how many
  same trials pass at a bar set to pass 5% of different trials, the bar set on the even
  seeds and used on the odd.
- Means are over seeds, with a 95% interval from resampling seeds.

## Three ways to take it

| mode | what the system gets | command |
|---|---|---|
| vector | each look already measured, and what a fair tracker would know | `vcb run identity` |
| pixels | films of simple solids, nothing else | `vcb run identity-films` |
| person | the same films, and a sheet to fill in | `vcb human make`, `vcb human score` |

In the films the changed look is a red mark on the thing, "very like" is the same solid in
nearly the same colour, hidden is a pass behind a wall, and in view together is side by
side. The films and the vectors ask the same question; their numbers are not to be mixed,
because one tests memory and deciding alone and the other tests seeing as well.

## What the baselines show (100 seeds, `results/identity_baselines.jsonl`)

| | right | false merge | false split | evidence parts same from different |
|---|---|---|---|---|
| always the same | 0.50 | 1.00 | 0.00 | 0.50 |
| always new | 0.50 | 0.00 | 1.00 | 0.50 |
| nearest, bar 0.5 | 0.72 | 0.56 | 0.00 | 0.92 |
| nearest, bar 0.75 | 0.90 | 0.21 | 0.00 | 0.92 |
| nearest, bar 0.9 | 0.75 | 0.00 | 0.50 | 0.92 |
| continuity told | 0.95 | 0.10 | 0.00 | 0.92 |

Three things to read off. Moving a bar moves "right" from 0.72 to 0.90 and back to 0.75
while the evidence is the same throughout (0.92): "right" at a system's own bar says as
much about the bar as about the system. Knowing what stays in view is worth 0.05 and
settles every in-view trial. And one kind of trial nobody here gets: a very like thing,
unchanged, after a gap (0.00 for all). Nothing in a single look can settle it; a system
that says so on the block that cannot be told would be the first here to do the honest
thing (none of these ever says it cannot tell).

## Limits

- The vectors are made, not measured: likeness is set by hand, not by real things.
- The films are simple solids on a plain ground; easy to see by the standards of real video.
- One gap length, one amount of change. A sweep of each is not built yet.
- No person has taken it yet, so there is no human column.

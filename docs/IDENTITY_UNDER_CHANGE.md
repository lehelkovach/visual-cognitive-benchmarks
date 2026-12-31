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
- Chances: the Brier score of the answers (the same 1, another 0, could not tell a half),
  of the evidence turned into chances on other seeds, and, for a system that gives chances
  of its own (`belief`), their Brier score, log loss and calibration error.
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

| | right | false merge | false split | could not tell | evidence parts same from different | Brier, as answered |
|---|---|---|---|---|---|---|
| always the same | 0.50 | 1.00 | 0.00 | 0.00 | 0.50 | 0.50 |
| always new | 0.50 | 0.00 | 1.00 | 0.00 | 0.50 | 0.50 |
| nearest, bar 0.5 | 0.72 | 0.56 | 0.00 | 0.00 | 0.92 | 0.28 |
| nearest, bar 0.75 | 0.90 | 0.21 | 0.00 | 0.00 | 0.92 | 0.10 |
| nearest, bar 0.9 | 0.75 | 0.00 | 0.50 | 0.00 | 0.92 | 0.25 |
| continuity told, bar 0.75 | 0.95 | 0.10 | 0.00 | 0.00 | 0.98 | 0.05 |
| Bayes, the look alone | 0.67 | 0.13 | 0.00 | 0.26 | 0.92 | 0.13 |
| Bayes, believing its tracks | 0.84 | 0.08 | 0.00 | 0.12 | 0.98 | 0.07 |

Things to read off. Moving a bar moves "right" from 0.72 to 0.90 and back to 0.75 while the
evidence is the same throughout (0.92): "right" at a system's own bar says as much about
the bar as about the system. Knowing what stays in view is worth 0.05 and settles every
in-view trial. One kind of trial nobody here gets: a very like thing, unchanged, after a
gap (0.00 for all). And none ever says it cannot tell on the block that cannot be told.

The observer that holds chances (its own: Brier 0.06, log loss 0.18) makes the fewest
mistakes and is the only one that says "I cannot tell" (on a changed thing after a gap,
mostly, where it is right to doubt). It is not right more often than a plain bar at 0.75.
That bar is lucky here: the test has three fixed likenesses and one fixed change, and 0.75
falls between them. A second version of the test, with likeness and change drawn from
ranges, is the mend (`docs/ROADMAP.md`).

## Version 2: no lucky bar

In version 1 another thing is 0.2, 0.6 or 0.9 like the first, and a changed thing is 0.85
like its old self. A bar of 0.75 falls between 0.9 x 0.85 and 0.85 and looks better than it
is. In version 2 (`vcb run identity2`, `vcb compare --test 2`) both are drawn for every
trial: another thing is like the first by a number between 0.1 and 0.95, a changed thing
like its old self by a number between 0.6 and 0.95. The trial is otherwise the same; there
are eight kinds (the same or another, unchanged or changed, in view or after a gap), three
draws of each a seed.

Now a changed thing and another thing can look equally like the first. By the look alone
some trials cannot be got right, and the test says about how many: trials are put in narrow
bands by how like the first the thing shown was made, and in a band the best answer is
whichever is commoner there. On 100 seeds: **about 0.85 by the look alone, about 0.93 by the
look and what stays in view.** A system close to those has little left to win from the look;
what is left needs other evidence, or an honest "I cannot tell".

| (100 seeds) | right | false merge | false split | could not tell | Brier, as answered |
|---|---|---|---|---|---|
| nearest, bar 0.6 (its best) | 0.84 | 0.28 | 0.05 | 0.00 | |
| nearest, bar 0.75 | 0.81 | 0.11 | 0.27 | 0.00 | 0.19 |
| nearest, bar 0.9 | 0.75 | 0.01 | 0.48 | 0.00 | |
| continuity told, bar 0.75 | 0.90 | 0.06 | 0.14 | 0.00 | 0.10 |
| Bayes, the look alone | 0.75 | 0.04 | 0.29 | 0.09 | 0.19 |
| Bayes, believing its tracks | 0.88 | 0.02 | 0.14 | 0.04 | 0.09 |

No bar is lucky any more: the plain baseline is right 0.79 to 0.84 from 0.5 to 0.8, and
every bar pays in one kind of mistake for what it saves in the other. Right is also given
by how like the first the thing shown was, for the same thing and for another: the two
curves cross between 0.7 and 0.9, and there, after a gap, nobody is right about both.

## Limits

- The vectors are made, not measured: likeness is set by hand, not by real things.
- The films are simple solids on a plain ground; easy to see by the standards of real video.
- One gap length. In version 1, one amount of change and three likenesses (version 2
  draws them). The films are still version 1.
- No person has taken it yet, so there is no human column.

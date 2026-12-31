# The catalogue

What a seeing, learning system should be able to do, in thirteen families; what is tested
here for each today; and what is not. "Built" means it runs from this package with no
network. Nothing is called a result about people or about a learner unless it was measured
here on the same stimuli.

| | family | here today |
|---|---|---|
| B01 | Elementary visual perception | Not built. (The legacy child panel touches contours, as picture matching only.) |
| B02 | Perceptual organisation | Not built. The shape world can make the stimuli (things that move together, things that overlap). |
| B03 | Habituation and novelty | Part: every identity trial asks whether a thing is new; "always new" and "always the same" are the floors. No looking-time measure. |
| B04 | Attention | Not built. Needs the system to say where it is looking; the answer format has room (`extra`). |
| B05 | Object formation and individuation | **Built**: identity under change, the in-view trials (two things in view together are two things), and the block that cannot be told. |
| B06 | Object tracking | Part: the legacy crossing-paths probe (boxes only). Films with true tracks exist (`vcb/shapes.py`: crowd, swap); not yet scored here. |
| B07 | Object permanence and prediction | Part: identity under change, the hidden trials; legacy gap probe. No prediction of where a hidden thing comes out. |
| B08 | Visual working memory | Not built. |
| B09 | Individual identity and recognition | **Built**: identity under change, versions 1 and 2 (vectors), and version 1 as films and for a person. Legacy: memory probes. |
| B10 | Long-term visual memory | Part: "the first one still known afterwards"; legacy savings and delayed-pair probes. No long delays, no interference sweep. |
| B11 | Concept formation and categorisation | Not built. (Things met with no names, then met again among strangers, on Toybox, is the first candidate.) |
| B12 | Continual and developmental learning | Part: legacy change probe (a shift in what is seen). No forgetting curve over many things. |
| B13 | Relational and predictive visual cognition | Not built: containment, support, collision, order in time. |

## What makes a trial hard

The table a run prints lists kinds of trial hardest first, and with `--reference` the
widest gap first. On identity under change the hard ones are, in order:

1. A very like thing after a gap, unchanged look. Nothing in one look settles it: 0.00 for
   every baseline. Only other evidence can (where it was, what it was with, a mark, being
   told), or saying "I cannot tell".
2. A very like thing in view beside the first. Settled at once by knowing that two things
   in view are two things; a system without that gets 0.00.
3. A changed thing after a gap, at a strict bar: the first thing is taken for a new one.
4. A fairly like thing, at a loose bar: taken for the first.

3 and 4 pull against each other: no single bar gets both. That is the place a learner has
to earn its keep, by better evidence and not by a better bar.

## The legacy suite (`vcb run legacy`)

The shared perception suite as first run on 2026-12-29, kept so that its first results can
be had again exactly (`results/legacy_v1`). It is not to be mended, only kept running. Its
faults, which the newer tests are built to avoid:

- **Its headline compared two bars, not two learners.** One learner ran at 0.45 and the
  other at 0.75 on vectors whose likeness was fixed by hand, so "passes" and "fails" follow
  from the bar. Run both at 0.75 and most differences go.
- **Its child panel gives the answers away.** The system is shown the answer images
  themselves and matches a picture to a picture. That is template matching, not knowing a
  thing. The children's figures beside it are real; the comparison is not.
- **Its one film has nobody else in it.** A face goes behind a book and comes back; with
  no other face, "always the same" scores full marks.

## Ways of being tested

| mode | given | tests |
|---|---|---|
| vector | each look already measured | memory and deciding alone |
| boxes | where things are, not what they look like | following |
| pixels | pictures only | seeing, following, memory and deciding together |
| person | the films and a sheet | the reference |

A result always says its mode. A system told true boxes or true tracks is said to be.

Films can be shown with nothing told, with true boxes, or with true boxes and tracks
(`vcb run identity-films --told boxes|tracks`). The three together say where a system
that sees goes wrong: finding things, following them, or knowing them.

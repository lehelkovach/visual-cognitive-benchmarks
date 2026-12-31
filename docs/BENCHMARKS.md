# The catalogue

What a seeing, learning system should be able to do, in fourteen families; what is tested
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
| B14 | Words and taught association | Not built. A name told once and known the next time; a rule told once ("stop when you see this") and kept to later. A test has no way yet to say a word to a system: see "B14, set out" below. |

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

## How a test is made here

Every test in this package is made the same way, so that a number from one can be set
beside a number from another.

1. **It starts from a question a child could be asked.** "Is this the one I saw?" "Is this
   a new kind of thing?" "What did I say to do when you see this?"
2. **The trials are made by a script that knows the answers.** Nothing is found footage.
   Every system and every person gets the same input from the same seed, and a trial can
   be made as hard as is wanted.
3. **The answer is taken before anything may be learned from it** (`learn=False`), or the
   test is of remembering the answer.
4. **It has floors and a ceiling.** The floors are systems that cannot be doing the task
   (always the same, always new; for B14, one that says the last thing it was told). The
   ceiling is a person filling in the same sheet. A test is worth having when the floors
   fail it and the person passes.
5. **How hard a trial is is drawn from a range**, not fixed. A system that learns can
   learn three fixed numbers (version 1 of identity under change has three; version 2 is
   the mend).
6. **"I cannot tell" is an answer of its own**, and some trials are made so that it is the
   right one.
7. **Seeds are held back.** A system is developed on some and reported on others that
   nothing was chosen on.

A system passes a test when, on held-back seeds, it is within a distance of the person set
beforehand. Until a person has taken a test there is no such mark, only the baselines.

## The order of the tests is an infant's

What a seeing, learning system is wanted for comes in an order, and it is roughly the order
in which infants come to it: things are told apart by where they are and how they move
before they are told apart by how they look (Xu and Carey 1996; Wilcox and Baillargeon
1998), and words come after both. The tests are to be built, and taken, in that order. A
system that passes a later one and fails an earlier one is worth a second look.

| level | the question | families | a trial | here today |
|---|---|---|---|---|
| 1 | Are these one thing or two? | B02, B05 | two things in view together | built (identity under change, the in-view trials) |
| 2 | Where did it go? | B06 | paths that cross; a crowd | part (boxes only; films made, not scored) |
| 3 | Is it still there? Where will it come out? | B07 | behind a wall and out; in, and none out | part (the hidden trials; no prediction, no surprise) |
| 4 | One or two, by where they were? | B05, B07 | one goes behind a screen on the left, one comes out on the right with no path between | not built |
| 5 | Is this the one I saw? | B09 | identity under change, versions 1 and 2 | **built** |
| 6 | Have I seen this before at all? | B03, B09 | a stranger among known things | part |
| 7 | Is this one of those? | B11 | things met with no names; a new one of a kind | not built |
| 8 | What is it called? | B14 | a name told once | not built |
| 9 | What did you say to do? | B14 | a rule told once, asked for later | not built |
| 10 | Do I still know the first ones? | B10, B12 | the first things again after a hundred more | part |
| 11 | What is it doing to that? | B13 | in, on, behind, hits | not built |

Each level is to be taken three ways where it can be: on vectors (memory and deciding
alone), on films made by a script (the whole system; with nothing told, with true boxes,
or with true boxes and tracks, which says whether a miss is in finding, following or
knowing), and on real video. Their numbers are not mixed.

**Infants answer by looking.** They cannot be asked; they look longer at what surprises
them. A system may give its surprise at each thing shown (a number, in
`Response.extra["surprise"]`), and a test may then be scored as an infant study is: is the
surprise greater at what cannot happen (one thing went behind the screen and two came out)
than at what can? That is how levels 3 and 4 are to be scored, beside the answers. What is
to be matched to infants is the order and the pattern of passes and failures, not numbers:
infant findings are looking times in small studies, and some are disputed.

## One film, five numbers

The shortest test of what a detector with a fixed list of kinds cannot do, for a person to
watch and for a system to take: things come into view with no names; some are named, once
or twice, by pointing and a word; they change, go out of sight, and come back among
look-alikes and strangers. Five numbers:

1. a named thing known again after a few looks;
2. a look-alike not given its name;
3. a stranger called new;
4. "I cannot tell" said where nothing can tell;
5. the first things still known after many more.

A detector trained once can be given no name and keeps nothing of a particular thing; it
is a floor here by what it is, not by how good it is. Not built: it needs B14's way of
way of saying a word, and real things.

## B14, set out

**What is missing first.** A test can show a system things, and tell it where they are; it
cannot say a word to it. So:
a stimulus may carry `said` (a word said while the thing is shown: a name, a kind, or what
follows from it, such as "stop"), and a response may carry `says` (what the system has to
say of the thing shown: its name, or what it expects to follow) with the same statuses as
now. (`told` is taken: it names what a test tells a system of boxes and tracks.) A system that is not taught says `unsupported` and is left out, as with any kind of
test it does not take. This is a proposal; nothing in `vcb/core.py` is changed by it yet.

**Names** (level 8).

| trial | shown | right |
|---|---|---|
| told once | a thing, with its name; later the thing again | says the name |
| changed | the same, with a changed look | says the name |
| a look-alike | another thing very like it, never named | does not say the name |
| one of its kind | told "a ball" of three balls; then a fourth | says "a ball" of the fourth, and not the name of any one of them |
| told twice | the same name again of the same thing | still one thing, not two |

**Rules** (level 9). Five trials from the study of conditioning, each with its finding in
animals and people to set a system beside:

| trial | shown | right |
|---|---|---|
| learned | a sign, and "stop", a few times; later the sign alone | says "stop" |
| unlearned | then the sign many times with nothing said | "stop" fades |
| blocked | a sign that already means "stop", then that sign with a second one beside it, and "stop"; later the second alone | says little or nothing of the second: the first already foretold it |
| carried to the kind | another sign of the same kind, never paired | says "stop" |
| not carried to a look-alike | a thing that looks like the sign and is of another kind, never paired | does not |

Floors: a system that says nothing; one that says the last thing it was told; one that
links everything shown together with everything said (it passes "learned" and fails
"unlearned" and "blocked"). Reference: an observer that changes a link by how wrong its
guess was (Rescorla and Wagner 1972), as `vcb/bayes.py` is the reference for identity.

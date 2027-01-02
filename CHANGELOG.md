# Changelog

## 0.5.1 (2027-01-02)

- **Corrected: the tracks told with films gave away who was who.** They were named after the
  true thing (`a1`, then `a2` after it was hidden), so a system that read the first letter,
  and never looked at a picture, got 24 of 24 films right and was sure where nothing can be
  told. A track's name now says nothing, and boxes are told left to right and not in the
  order of the things. A system that only asks whether two tracks are the same one is given
  what it was given before.
- **A picture with nothing in view now says so** when boxes or tracks are told: `boxes` is an
  empty tuple. It is `None`, no longer empty, when nothing is told, so that an adapter can
  tell the two apart.
- Both were found in a review by another system.

## Documents only (2026-12-31), after 0.5.0

- `docs/BENCHMARKS.md`: a fourteenth family, words and taught association (B14), with its
  trials, floors and the change to the interface it needs (`said`, `says`), set out and not
  built; how a test is made here (seven rules, and what "passes" means); the order of the
  tests as an infant's, in eleven levels; surprise as an answer; one film and five numbers.
- `docs/ROADMAP.md`: the same, under what is not done and what is next. No code is changed.

## 0.5.0 (2026-12-31)

- Films can be shown three ways, to find where a system that sees goes wrong: the pictures
  alone; the pictures and where each thing is (`--told boxes`); the pictures, where each
  thing is, and which box is which thing while it stays in view (`--told tracks`). A track
  ends when its thing is wholly out of sight and it comes back on a new one, so what is
  told never says who a thing is. A picture stimulus carries them as `boxes`. Rows say
  what was told (`told`).
- `films.run(..., records=[])` keeps what a system made of each thing, picture by picture:
  the tokens of its boxes over it. From that: how soon a thing is given a place, how many
  boxes lie on it, and whether it keeps one token while it stays in view.

## 0.4.0 (2026-12-31)

- Identity under change, version 2 (`vcb/identity2.py`; `vcb run identity2`, `--test 2` for
  `compare` and `sweep`): how like another thing is, and how changed a thing is, are drawn
  from ranges for every trial. A changed thing and another thing can now look equally like
  the first, so no bar parts them and none can be lucky. The test says about how much can
  be got right at all: by the look alone, and by the look and what stays in view. Right is
  reported by kind of trial (8) and by how like the first the thing shown was.
- Version 1 is unchanged, and its rows come out as before.

## 0.3.0 (2026-12-31)

- Chances. An answer may carry `belief`: for each individual the system knows, the chance
  that this is it, and the chance that it is a new one. Identity under change then also
  reports the Brier score, the log loss and the calibration error of those chances. For
  every system, with chances or without, it reports the Brier score of its answers (could
  not tell counts as a half) and of its evidence turned into chances on other seeds.
- `bayes` and `bayes-flat` (`vcb/bayes.py`): a reference observer that holds chances by
  Bayes' rule over who this is, with and without believing the tracks it is told. Its
  priors are written down and not fitted to any test.
- The `continuity` baseline now reports what it knows as evidence (sure on a track; not the
  one that is in view elsewhere), so its evidence measure rises from 0.92 to 0.98. Its
  answers are unchanged.

## 0.2.0 (2026-12-30)

- MIT licence.
- `vcb sweep`: identity under change at one bar after another, for each system, so that
  systems are compared over the whole range of bars and not at the one each happens to use.
- `--first-seed` for `vcb run` (vectors and films): report on seeds nothing was chosen on.

## 0.1.0 (2026-12-30)

First version.

- The interface a system joins by (`vcb/core.py`): `reset`, `observe`, `snapshot`,
  `restore`; stimuli as vectors, boxes, pictures and gaps; answers with a status (`ok`,
  `abstain`, `unsupported`, `failed`).
- Baselines: always the same, always new, nearest token at a bar, continuity told.
- Identity under change (`vcb/identity.py`): 24 kinds of trial (same or different thing,
  look unchanged or changed, in view throughout or hidden, the other one a little, fairly
  or very like it), and a block that cannot be told. Answers are taken before the system
  may learn from the trial. Measures that do not depend on the system's bar: how well its
  evidence parts same from different, and how many same trials pass at a bar set, on other
  seeds, to pass 5% of different ones.
- The same test as films of simple solids (`vcb/films.py`, on the shape world moved here
  from the learner it was first written for), with a sheet a person fills in (`vcb human make`, `vcb human
  score`).
- The shared perception suite of 2026-12-29 (`vcb/legacy_v1.py`), for any system, unchanged
  in what it shows and how it scores. The plain nearest-token baseline gives that suite's
  first results for plain tokens exactly (`results/legacy_v1`).
- A register of outside data with licences and checksums; data goes to a cache
  (`VCB_DATA_DIR`, `VCB_CACHE_DIR`, `VCB_MODEL_DIR`, `VCB_RESULTS_DIR`), never into git.
- `vcb list`, `vcb run`, `vcb compare` (with `--reference`: the widest gap first, and
  `--first-seed`: report on seeds nothing was chosen on), `vcb datasets`, `vcb human`.

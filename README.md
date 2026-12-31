# Visual Cognitive Benchmarks (VCB)

Tests of visual cognition that any system can take, and that a person can take too, scored
the same way. They are here to answer three questions about a system that learns to see:

1. What does it do when the answer is hard: look-alikes, a thing that has changed, a thing
   that went out of sight, two things that cannot be told apart?
2. Where does it fall short of a reference (a simple baseline, another system, a person),
   and by how much? The kinds of trial are listed hardest first, and widest gap first.
3. Did a change to it help? The same seeds give the same trials, so two versions, or two
   different systems, are set side by side on exactly the same input.

The package holds no learner. A system joins by a small adapter in its own repository.

## Start

    pip install -e .            # numpy only
    pip install -e ".[video]"   # and OpenCV, for the films
    scripts/ci.sh               # ruff and the tests

    vcb list benchmarks
    vcb compare --systems nearest:0.5,nearest,nearest:0.9,continuity,always-same \
        --seeds 100 --reference continuity
    vcb sweep --systems nearest,continuity --bars 0.3,0.5,0.7,0.9
    vcb run identity --system mypackage.adapter:System
    vcb human make results/human/me && vcb human score results/human/me --who me

## What a system has to do

Four calls (`vcb/core.py`): `reset(seed, **options)`, `observe(stimulus) -> response`,
`snapshot() -> str`, `restore(str)`; and a `name` and its `capabilities`.

A stimulus is a look already measured (`vector`), boxes only (`boxes`), a picture and
nothing else (`picture`), or so many pictures of nothing (`gap`). With `learn=False` it is
a question: the system answers and keeps nothing of it. A response says which of the
system's own tokens the thing is (`token`, or none: "nothing I know"), the nearest one and
how strong the evidence was (`best`, `score`), and a `status`: `ok`, `abstain` ("I cannot
tell"), `unsupported` ("I do not take this kind"), or `failed`. A system that does not take
a kind of test is not marked wrong on it; it is left out of it, and that is shown.

See `docs/ADAPTERS.md`.

## What is here

| | |
|---|---|
| `vcb/identity.py` | Identity under change, on vectors: 24 kinds of trial and a block that cannot be told. The first test that decides something. `docs/IDENTITY_UNDER_CHANGE.md` |
| `vcb/identity2.py` | Version 2 of it: likeness and change drawn from ranges, so that no bar can be lucky; says about how much can be got right at all. |
| `vcb/films.py`, `vcb/shapes.py` | The same test as films of simple solids, for systems that see and for people. |
| `vcb/legacy_v1.py` | The shared perception suite as first run on 2026-12-29, kept unchanged so its first results can be had again. Its known faults: `docs/BENCHMARKS.md` |
| `vcb/baselines.py` | Reference systems: always the same, always new, nearest token at a bar, and one that is told what stays in view. |
| `vcb/bayes.py` | A reference observer that holds chances, by Bayes' rule, and says when it cannot tell. |
| `vcb/metrics.py`, `vcb/results.py` | Measures that do not depend on a system's own bar; rows in one format, `vcb.results.v1`. |
| `vcb/datasets.py` | The register of outside data: where from, licence, checksum; fetched into a cache, never committed. `docs/DATASETS.md` |

Results of the baselines: `results/identity_baselines.jsonl`. Results of a learner belong
in that learner's repository.

## Documents

`docs/BENCHMARKS.md` (the catalogue: what is tested, what is not yet), `docs/IDENTITY_UNDER_CHANGE.md`,
`docs/ADAPTERS.md`, `docs/DATASETS.md`, `docs/HUMAN.md` (a person takes the test; what may
be said about people), `docs/ROADMAP.md` (what is done, what is not, and why), `CHANGELOG.md`.

## Licence

MIT; see `LICENSE`.

# What is done, what is not

## Done (0.1.0)

- The package installs by itself (numpy only) and runs with no learner installed and no
  network: `scripts/ci.sh`.
- The interface, four baselines, one results format, measures that do not depend on a bar.
- Identity under change: vectors, films, and a sheet for a person.
- The legacy suite, for any system; the plain baseline gives its first results for plain
  tokens exactly.
- The register of outside data with checksums; fetch, status, verify.
- Two learners (private) join by adapters in their own repositories; each gives its first
  results again under `vcb run legacy`, and both take identity under change from the same
  seeds.

## The first release's checklist

| | |
|---|---|
| Installs independently | yes |
| Runs without either learner | yes |
| Offline synthetic tests run | yes |
| First results reproduce under the legacy protocol | yes, for both systems and both bars |
| Both adapters work against the same version | yes; each pins a commit of this repository |
| Neither learner needs the other's checkout | yes |
| Both get the same stimuli | yes (same seeds, same code) |
| Answers taken before learning | yes |
| One results format | yes, `vcb.results.v1` |
| Register and checksums | yes (two sets fetched and checked; two awaiting their data) |
| Comparison that does not depend on bars | yes (evidence measure; a bar set on other seeds) |
| A test on things that are not faces | yes: identity under change (made vectors and films of solids). On real video of real things: **no**, the Toybox data has to be made again. |
| Documents and changelog current | yes |
| The joined systems' own tests still pass | yes |

## Not done, and why

- **No person has taken a test.** The films and sheet are ready, and a page that plays
  each film once and gives the answers as text.
- **Real things.** Toybox (hand-held things, CC BY 4.0) is the first choice for identity
  under change on real video; its features take some hours to make.
- **Version 2 as films.** Version 2 of identity under change (likeness and change drawn
  from ranges) is built for vectors; the films, and so the test a person takes, are still
  version 1.
- **Putting off a binding.** The reference observer can say it cannot tell, but when it
  must learn from a look it cannot place it goes by the likelier. Holding several
  possibilities until more is seen is not built, and nothing here tests it yet.
- **Attention-gated learning arms** (learn from everything; only from what is attended;
  only from what surprises). Needs a learner that exposes the switch.
- **Families B01, B02, B04, B08, B11, B13**: see `docs/BENCHMARKS.md`.
- **Telling a system something (B14).** A name or a rule told once. A test has no way to
  say a word to a system yet; the family, its trials, its floors and the change to the
  interface it needs are set out in `docs/BENCHMARKS.md` ("B14, set out").
- **Surprise as an answer**, so that the tests by which infants are studied can be taken
  as infants take them (`docs/BENCHMARKS.md`, "The order of the tests is an infant's").
- **One film, five numbers**: the short test of what a detector with a fixed list cannot
  do. Needs B14 and real things.
- **Tiers** (quick, standard, full) and a `vcb report` that writes a page: not built; `vcb
  compare` prints the table.

## Next, in order

1. A person takes identity under change: the first human column.
2. Identity under change on real things (Toybox), vectors from a frozen encoder and pixels.
3. Sweeps of gap, change and likeness; curves.
4. Tracking and permanence from the shape world's crowd, swap and hide films.
5. Category formation with no names (B11).
6. Telling: `told` and `says` in the interface, then names and rules (B14), on vectors
   first.
7. Surprise as an answer; hidden-and-out and one-in-two-out scored by it.

The order within 4 to 7 follows the ladder in `docs/BENCHMARKS.md`: where, before what,
before what it is called.

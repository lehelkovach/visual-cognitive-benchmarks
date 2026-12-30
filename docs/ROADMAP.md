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
- **Sweeps, and a second version of the test.** One gap, one amount of change, three
  likenesses: a bar that happens to fall between them looks better than it is (0.75 does).
  Likeness and change drawn from ranges, and curves over each, would show where a system
  breaks and take the luck out.
- **Putting off a binding.** The reference observer can say it cannot tell, but when it
  must learn from a look it cannot place it goes by the likelier. Holding several
  possibilities until more is seen is not built, and nothing here tests it yet.
- **Attention-gated learning arms** (learn from everything; only from what is attended;
  only from what surprises). Needs a learner that exposes the switch.
- **Families B01, B02, B04, B08, B11, B13**: see `docs/BENCHMARKS.md`.
- **Tiers** (quick, standard, full) and a `vcb report` that writes a page: not built; `vcb
  compare` prints the table.

## Next, in order

1. A person takes identity under change: the first human column.
2. Identity under change on real things (Toybox), vectors from a frozen encoder and pixels.
3. Sweeps of gap, change and likeness; curves.
4. Tracking and permanence from the shape world's crowd, swap and hide films.
5. Category formation with no names (B11).

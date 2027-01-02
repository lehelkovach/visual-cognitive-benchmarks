# Joining a system

A system is tested through an adapter that lives in the system's own repository and
depends on this package. This package never imports a learner.

```python
from vcb.core import Response, Stimulus

class Mine:
    name = "mine"
    capabilities = frozenset({"recognition"})   # also: tracking, continuity, perception

    def reset(self, seed=0, **options): ...      # a new subject; options: dim, bar
    def observe(self, stimulus: Stimulus) -> Response: ...
    def snapshot(self) -> str: ...               # everything remembered, as text
    def restore(self, state: str) -> None: ...
```

    vcb run identity --system mypackage.adapter:Mine

`module:attribute` is imported and the attribute called with no arguments.

## Stimuli

| kind | data | meaning |
|---|---|---|
| `vector` | a unit vector | one stay of one thing, its look already measured |
| `boxes` | a list of boxes | one picture's boxes, no looks: for a follower of things |
| `picture` | an image (height, width, 3; BGR) | one picture and nothing else |
| `gap` | a number | so many pictures with nothing in them |

With a picture, `boxes` may tell where things are: `(box, track)` pairs, the track `None`
if only boxes are told. A track lasts while its thing is in view and is never carried
across a time wholly out of sight; its name says nothing of which thing it is. `boxes` is
`None` if nothing is told, and **an empty tuple if it is told that nothing is in view**: an
adapter that keeps the last picture's boxes then would see what is hidden.

`track` and `visible` say what a fair tracker would know: which track this thing is on,
and which tracks are in view at this moment. A system may use them (then it is being told
them, and the results say so) or ignore them. With `learn=False` the stimulus is a
question: answer it and keep nothing.

## Answers

`token`: which of your own things this is, or `None` for "nothing I know". `best` and
`score`: your nearest token and how strong the evidence was, whether or not it passed your
bar; give them if you can, because the measures that do not depend on your bar are made
from them. `status`: `ok`; `abstain` if you cannot tell (it is counted apart from right and
wrong, and on the block that cannot be told it is the right answer); `unsupported` if you
do not take this kind of stimulus; `failed` if something broke.

`belief`, if you hold chances: a dict from each of your tokens to the chance that this is
it, with the key `None` for the chance that it is a new one. They are scored as chances
(Brier, log loss, calibration), which no bar can flatter.

For pictures, `extra["things"]` is a list of `{"box": [...], "token": ..., "unsure": bool}`.
For boxes, `extra["tracks"]` is your track number for each box, in order.

## Pinning

An adapter's repository depends on one commit of this one, so that a result can be had
again:

    visual-cognitive-benchmarks @ git+https://github.com/lehelkovach/visual-cognitive-benchmarks@COMMIT

Two learners (both private, both learning online from video) join this way. Each keeps its
own copy of its first results under the legacy suite, and its tests check that
`vcb run legacy` still gives them exactly.

## Fairness

- Every system gets the same stimuli from the same seeds.
- The answer is taken before the system may learn from the trial.
- A system's own bar is its own business; compare systems by the measures that do not
  depend on it, or at one false-acceptance rate, never only by "right" at different bars.
- What a system is told beyond the stimulus (true boxes, true tracks) is stated with its
  results.

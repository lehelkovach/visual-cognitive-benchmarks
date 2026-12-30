"""A reference observer that holds chances: who is this, by Bayes' rule.

It is here to be measured against, not to be clever. Everything it believes is written down
below as a number with a meaning, set beforehand and not fitted to any test.

What it remembers of an individual is the mean of its looks. What it asks of a new look is
how far it is from that mean (1 less the cosine). Then, for each individual it knows that
could be here:

    chance it is that one   is in proportion to   prior  x  how likely that distance is
                                                            if it is that one
                                                            ---------------------------
                                                            how likely if it is another

and the chance that it is a new one is in proportion to its prior alone.

If it is that one, the distance is small in the way its own looks wander (``view``; it
learns how much from looks it knows to be of one thing), or, with chance ``changes``, larger
because the thing has changed (``change``). If it is another, the distance may be anything:
another thing may be as like this one as you please (``reach``).

Priors. After a gap, or with nothing to go by, a known thing is back with chance
``returns``, shared among those it could be. If it ``follows`` (it believes the tracks it is
told): a thing still on its track is that thing (0.99), and a thing in view elsewhere is
not also here. Without ``follows`` it has the look alone.

It answers "that one" or "a new one" when the chance is ``sure`` or more, and otherwise that
it cannot tell. When it must learn from a look it cannot place, it goes by the likelier:
putting off the binding is not built.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from vcb.core import Response, Stimulus, unsupported


def unit(x: np.ndarray) -> np.ndarray:
    return x / max(float(np.linalg.norm(x)), 1e-12)


def _density(d: float, mean: float) -> float:
    return float(np.exp(-d / mean) / mean)


class Bayes:
    def __init__(self, sure: float = 0.6, *, follows: bool = True, view: float = 0.05,
                 change: float = 0.3, changes: float = 0.25, reach: float = 1.4,
                 returns: float = 0.5) -> None:
        self.sure, self.follows = sure, follows
        self.view0, self.change, self.changes = view, change, changes
        self.reach, self.returns = reach, returns
        self.name = "bayes" if follows else "bayes-flat"
        self.capabilities = frozenset({"memory", "continuity"} if follows else {"memory"})
        self.reset()

    def reset(self, seed: int = 0, **options: Any) -> None:
        self.w: list[np.ndarray] = []
        self.n: list[int] = []
        self.of: dict[Any, int] = {}             # track -> individual, while the track lasts
        self.wander = [self.view0, 1.0]          # distances of looks known to be of one thing

    def _view(self) -> float:
        return self.wander[0] / self.wander[1]

    def _belief(self, x: np.ndarray, s: Stimulus) -> dict[int | None, float]:
        on = self.of.get(s.track) if self.follows and s.track is not None else None
        taken = ({self.of[t] for t in s.visible if t in self.of and t != s.track}
                 if self.follows else set())
        could = [k for k in range(len(self.w)) if k not in taken]
        if on is not None:
            prior = {k: 0.0 for k in could} | {on: 0.99, None: 0.01}
        else:
            share = self.returns / len(could) if could else 0.0
            prior = {k: share for k in could} | {None: 1.0 - share * len(could)}
        odds: dict[int | None, float] = {None: prior[None]}
        for k in could:
            d = max(0.0, 1.0 - float(self.w[k] @ x))
            same = ((1 - self.changes) * _density(d, self._view())
                    + self.changes * _density(d, self.change))
            odds[k] = prior[k] * same * self.reach
        whole = sum(odds.values())
        return {k: v / whole for k, v in odds.items()}

    def observe(self, stimulus: Stimulus) -> Response:
        if stimulus.kind == "gap":
            self.of = {}
            return Response()
        if stimulus.kind != "vector":
            return unsupported()
        x = unit(np.asarray(stimulus.data, dtype=float))
        belief = self._belief(x, stimulus)
        who = max(belief, key=lambda k: belief[k])
        known = {k: v for k, v in belief.items() if k is not None}
        best = max(known, key=lambda k: known[k]) if known else None
        score = known[best] if known else 0.0
        if not stimulus.learn:
            if belief[who] < self.sure:
                return Response(None, score, best, "abstain", belief=belief)
            return Response(who, score, best, belief=belief)
        if who is None:
            self.w.append(x.copy())
            self.n.append(1)
            who = len(self.w) - 1
        else:
            d = max(0.0, 1.0 - float(self.w[who] @ x))
            sure_of_it = (self.of.get(stimulus.track) == who if self.follows
                          else belief[who] >= 0.9)
            if sure_of_it and d < self.change:   # how much the looks of one thing wander
                self.wander = [self.wander[0] + d, self.wander[1] + 1.0]
            self.n[who] += 1
            self.w[who] = unit(self.w[who] + (x - self.w[who]) / self.n[who])
        if self.follows and stimulus.track is not None:
            self.of[stimulus.track] = who
        return Response(who, score, best, belief=belief)

    def snapshot(self) -> str:
        return json.dumps({"w": [x.tolist() for x in self.w], "n": self.n,
                           "wander": self.wander}, allow_nan=False)

    def restore(self, state: str) -> None:
        saved = json.loads(state)
        self.w, self.n = [np.asarray(x) for x in saved["w"]], list(saved["n"])
        self.wander, self.of = list(saved["wander"]), {}

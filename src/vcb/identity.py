"""Identity under change: is this the one I saw, changed; another one like it; or can't I tell?

The litmus test of the project. A thing A is shown a few times. Then something is shown and
the question is asked **before anything is learned from it**: the same one, or a different
one? Twenty-four kinds of trial, every combination of

- **who it is**: A itself, or another individual B;
- **how it looks**: as before, or changed (the "red nose": one change, the same whether A
  wears it or B does);
- **what was seen of its path**: continuous (A stays in view the whole time; if it is B, the
  two are in view together), or occluded (a gap, then something appears);
- **how like A the other one is**: low, medium or high. B is at an exact likeness to A,
  set apart from who it is: 0.2, 0.6 or 0.9 (in same trials B is the one not shown).

And a block that **cannot be answered**: B exactly like A, after a gap, unchanged. Nothing
seen tells them apart, so "I cannot tell" is the right answer and a guess is not held
against a system; it is reported by itself.

Here the test is on vectors (memory and deciding alone are tested; nothing is found or
followed). ``vcb.shapes`` draws the same trials as films, for systems that see and for people.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any

import numpy as np

from vcb.core import Stimulus, System
from vcb.metrics import auroc, bar_at, brier, calibrated, interval, log_loss, miscalibration, passed
from vcb.results import row

VERSION = 1
DIM, FAMILIAR, GAP = 64, 3, 30
LIKENESS = {"low": 0.2, "medium": 0.6, "high": 0.9}
CHANGED, VIEW = 0.85, 0.25        # a changed thing is this like itself; a view wanders this far
ACCEPT = 0.05                     # false merges allowed when systems are set side by side
CELLS = list(product(("same", "different"), ("unchanged", "changed"),
                     ("continuous", "occluded"), tuple(LIKENESS)))


@dataclass(frozen=True)
class Trial:
    who: str
    look: str
    path: str
    like: str
    answer: str            # same, different, or unsure (it cannot be told)
    evidence: float        # how much the system held it to be A, whatever it then said
    truth: str
    kept: bool             # afterwards, is A still known as itself
    p: float | None = None  # the chance it gave to "the same", if it holds chances
    alike: float | None = None   # how like the first one's look the thing shown was made

    @property
    def cell(self) -> str:
        return f"{self.who}, {self.look}, {self.path}, {self.like}"


def unit(x: np.ndarray) -> np.ndarray:
    return x / max(float(np.linalg.norm(x)), 1e-12)


def world(seed: int, likeness: float,
          changed: float = CHANGED) -> tuple[np.ndarray, np.ndarray, Any, Any]:
    """A, another at ``likeness`` to it, the change (after which a thing is ``changed`` like
    its old self), and a view of anything."""
    rng = np.random.default_rng(seed)
    a, n, c = np.linalg.qr(rng.normal(size=(DIM, 3)))[0].T
    other = unit(likeness * a + np.sqrt(max(0.0, 1 - likeness ** 2)) * n)
    by = np.sqrt(1 / changed ** 2 - 1)

    def change(x: np.ndarray) -> np.ndarray:
        return unit(x + by * c)

    def view(x: np.ndarray) -> np.ndarray:
        return unit(x + VIEW * rng.normal(size=DIM) / np.sqrt(DIM))
    return a, other, change, view


def trial(system: System, seed: int, who: str, look: str, path: str, like: str,
          likeness: float | None = None, bar: float | None = None,
          changed: float = CHANGED) -> Trial:
    likeness = LIKENESS[like] if likeness is None else likeness
    a, other, change, view = world(seed, likeness, changed)
    system.reset(seed, dim=DIM, bar=bar)
    met = [system.observe(Stimulus("vector", view(a), track="a", visible=("a",))).token
           for _ in range(FAMILIAR)]
    home = max(set(met), key=met.count)
    track, visible = "a", ("a",)
    if path == "occluded":
        system.observe(Stimulus("gap", GAP))
        track, visible = "b", ("b",)
    elif who == "different":                          # the two in view together
        system.observe(Stimulus("vector", view(a), track="a", visible=("a", "b")))
        track, visible = "b", ("a", "b")
    shown = a if who == "same" else other
    shown = view(change(shown) if look == "changed" else shown)
    asked = system.observe(Stimulus("vector", shown, learn=False, track=track, visible=visible))
    if asked.status == "unsupported":
        raise ValueError(f"{system.name} does not take tests on vectors")
    answer = ("unsure" if asked.status == "abstain"
              else "same" if asked.token is not None and asked.token == home else "different")
    p = None if asked.belief is None else float(asked.belief.get(home, 0.0))
    if p is not None:
        evidence = p
    elif asked.score is None:
        evidence = {"same": 1.0, "unsure": 0.0, "different": -1.0}[answer]
    else:
        evidence = float(asked.score) if asked.best == home else -1.0
    system.observe(Stimulus("vector", shown, track=track, visible=visible))    # now it may learn
    system.observe(Stimulus("gap", GAP))
    kept = system.observe(Stimulus("vector", view(a), learn=False)).token == home
    alike = (1.0 if who == "same" else likeness) * (changed if look == "changed" else 1.0)
    return Trial(who, look, path, like, answer, evidence, who, kept, p, alike)


def run(system: System, seeds: int = 100, first: int = 0,
        bar: float | None = None) -> dict[str, list[Trial]]:
    """Every kind of trial for each seed (a seed is one subject in one world), and the
    block that cannot be answered. Seeds run from ``first``: develop on some, and report
    on others that nothing was chosen on. ``bar`` (None: the system's own) is handed to the
    system at every reset, to see what it does at another bar."""
    which = range(first, first + seeds)
    asked = [trial(system, 1000 * s + i, *cell, bar=bar)
             for s in which for i, cell in enumerate(CELLS)]
    cannot = [trial(system, 1000 * s + 500 + i, who, "unchanged", "occluded", "high", 1.0, bar)
              for s in which for i, who in enumerate(("same", "different"))]
    return {"asked": asked, "cannot": cannot}


def _by_seed(trials: list[Trial], per: int, value: Any) -> np.ndarray:
    """A mean for each seed (the independent unit), over its ``per`` trials."""
    v = np.array([value(t) for t in trials], dtype=float).reshape(-1, per)
    return np.nanmean(v, axis=1)


def score(system: str, got: dict[str, list[Trial]], mode: str = "vector",
          version: int = VERSION, conditions: list[tuple[str, Any]] | None = None,
          told: tuple[str, ...] = ()) -> list[dict[str, Any]]:
    """Rows of results. Measures from the system's own answers; and, where it gives its
    evidence, measures that do not depend on its bar: how well the evidence parts same
    from different, and how many same trials pass at a bar that lets through no more than
    ``ACCEPT`` of the different ones (the bar is set on the even seeds and used on the odd).
    ``mode`` says what the system was given: vector, boxes, pixels, or person."""
    asked, cannot = got["asked"], got["cannot"]
    per = len(CELLS)
    rows = []

    def add(metric: str, values: np.ndarray, condition: str | None = None) -> None:
        mean, low, high = interval(values)
        rows.append(row("identity-under-change", version, system, metric, mean, mode=mode,
                        told=told, condition=condition, n=len(values),
                        interval=(low, high)))

    nan = float("nan")
    add("right", _by_seed(asked, per, lambda t: t.answer == t.truth))
    add("different taken for the same (false merge)",
        _by_seed(asked, per, lambda t: t.answer == "same" if t.truth == "different" else nan))
    add("same taken for different (false split)",
        _by_seed(asked, per, lambda t: t.answer == "different" if t.truth == "same" else nan))
    add("said it could not tell", _by_seed(asked, per, lambda t: t.answer == "unsure"))
    add("the first one still known afterwards", _by_seed(asked, per, lambda t: t.kept))
    if conditions is None:                    # version 1: each of its 24 kinds of trial
        conditions = [(", ".join(c), lambda t, c=c: (t.who, t.look, t.path, t.like) == c)
                      for c in CELLS]
    for label, holds in conditions:
        mine = [t for t in asked if holds(t)]
        if mine:
            add("right", np.array([t.answer == t.truth for t in mine], dtype=float), label)
    seeds = len(asked) // per
    even = [t for s in range(0, seeds, 2) for t in asked[s * per:(s + 1) * per]]
    odd = [t for s in range(1, seeds, 2) for t in asked[s * per:(s + 1) * per]]

    def evidence(trials: list[Trial], truth: str) -> np.ndarray:
        return np.array([t.evidence for t in trials if t.truth == truth])

    rows.append(row("identity-under-change", version, system,
                    "evidence parts same from different (0.5 chance, 1 perfect)",
                    auroc(evidence(asked, "same"), evidence(asked, "different")), mode=mode,
                    told=told, n=len(asked)))
    if odd:
        bar = bar_at(evidence(even, "different"), ACCEPT)
        for name, value in (
                (f"same passed, at a bar set to pass {ACCEPT:.0%} of different",
                 passed(evidence(odd, "same"), bar)),
                ("different passed at that bar, on held-out seeds",
                 passed(evidence(odd, "different"), bar))):
            rows.append(row("identity-under-change", version, system, name, value, mode=mode,
                            told=told, n=len(odd)))
    # Chances. As it answered: same 1, different 0, could not tell a half. From its evidence:
    # turned into chances on the even seeds, scored on the odd. And its own, if it gives them.
    said = {"same": 1.0, "unsure": 0.5, "different": 0.0}

    def truth(trials: list[Trial]) -> np.ndarray:
        return np.array([t.truth == "same" for t in trials], dtype=float)

    def one(name: str, value: float, n: int, condition: str | None = None) -> None:
        rows.append(row("identity-under-change", version, system, name, value, mode=mode, told=told,
                        condition=condition, n=n))

    one("Brier, as it answered (0 perfect, 0.25 knows nothing)",
        brier(np.array([said[t.answer] for t in asked]), truth(asked)), len(asked))
    if odd:
        fitted = calibrated(np.array([t.evidence for t in even]), truth(even),
                            np.array([t.evidence for t in odd]))
        one("Brier of its evidence, turned into chances on other seeds",
            brier(fitted, truth(odd)), len(odd))
    for block, name in ((asked, None), (cannot, "cannot be told")):
        if all(t.p is not None for t in block):
            mine = np.array([t.p for t in block])
            one("Brier of the chances it gave", brier(mine, truth(block)), len(block), name)
            one("log loss of the chances it gave", log_loss(mine, truth(block)), len(block), name)
            if name is None:
                one("how far its chances are from what came true (0 perfect)",
                    miscalibration(mine, truth(block)), len(block))
    add("said it could not tell", _by_seed(cannot, 2, lambda t: t.answer == "unsure"),
        "cannot be told")
    add("said same", _by_seed(cannot, 2, lambda t: t.answer == "same"), "cannot be told")
    return rows

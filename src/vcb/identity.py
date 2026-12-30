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
from vcb.metrics import auroc, bar_at, interval, passed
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

    @property
    def cell(self) -> str:
        return f"{self.who}, {self.look}, {self.path}, {self.like}"


def unit(x: np.ndarray) -> np.ndarray:
    return x / max(float(np.linalg.norm(x)), 1e-12)


def world(seed: int, likeness: float) -> tuple[np.ndarray, np.ndarray, Any, Any]:
    """A, another at ``likeness`` to it, the change, and a view of anything."""
    rng = np.random.default_rng(seed)
    a, n, c = np.linalg.qr(rng.normal(size=(DIM, 3)))[0].T
    other = unit(likeness * a + np.sqrt(max(0.0, 1 - likeness ** 2)) * n)
    by = np.sqrt(1 / CHANGED ** 2 - 1)

    def change(x: np.ndarray) -> np.ndarray:
        return unit(x + by * c)

    def view(x: np.ndarray) -> np.ndarray:
        return unit(x + VIEW * rng.normal(size=DIM) / np.sqrt(DIM))
    return a, other, change, view


def trial(system: System, seed: int, who: str, look: str, path: str, like: str,
          likeness: float | None = None, bar: float | None = None) -> Trial:
    a, other, change, view = world(seed, LIKENESS[like] if likeness is None else likeness)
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
    if asked.score is None:
        evidence = {"same": 1.0, "unsure": 0.0, "different": -1.0}[answer]
    else:
        evidence = float(asked.score) if asked.best == home else -1.0
    system.observe(Stimulus("vector", shown, track=track, visible=visible))    # now it may learn
    system.observe(Stimulus("gap", GAP))
    kept = system.observe(Stimulus("vector", view(a), learn=False)).token == home
    return Trial(who, look, path, like, answer, evidence, who, kept)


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


def score(system: str, got: dict[str, list[Trial]], mode: str = "vector") -> list[dict[str, Any]]:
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
        rows.append(row("identity-under-change", VERSION, system, metric, mean, mode=mode,
                        condition=condition, n=len(values), interval=(low, high)))

    nan = float("nan")
    add("right", _by_seed(asked, per, lambda t: t.answer == t.truth))
    add("different taken for the same (false merge)",
        _by_seed(asked, per, lambda t: t.answer == "same" if t.truth == "different" else nan))
    add("same taken for different (false split)",
        _by_seed(asked, per, lambda t: t.answer == "different" if t.truth == "same" else nan))
    add("said it could not tell", _by_seed(asked, per, lambda t: t.answer == "unsure"))
    add("the first one still known afterwards", _by_seed(asked, per, lambda t: t.kept))
    for i, cell in enumerate(CELLS):
        mine = asked[i::per]
        add("right", np.array([t.answer == t.truth for t in mine], dtype=float), ", ".join(cell))
    seeds = len(asked) // per
    even = [t for s in range(0, seeds, 2) for t in asked[s * per:(s + 1) * per]]
    odd = [t for s in range(1, seeds, 2) for t in asked[s * per:(s + 1) * per]]

    def evidence(trials: list[Trial], truth: str) -> np.ndarray:
        return np.array([t.evidence for t in trials if t.truth == truth])

    rows.append(row("identity-under-change", VERSION, system,
                    "evidence parts same from different (0.5 chance, 1 perfect)",
                    auroc(evidence(asked, "same"), evidence(asked, "different")), mode=mode,
                    n=len(asked)))
    if odd:
        bar = bar_at(evidence(even, "different"), ACCEPT)
        for name, value in (
                (f"same passed, at a bar set to pass {ACCEPT:.0%} of different",
                 passed(evidence(odd, "same"), bar)),
                ("different passed at that bar, on held-out seeds",
                 passed(evidence(odd, "different"), bar))):
            rows.append(row("identity-under-change", VERSION, system, name, value, mode=mode,
                            n=len(odd)))
    add("said it could not tell", _by_seed(cannot, 2, lambda t: t.answer == "unsure"),
        "cannot be told")
    add("said same", _by_seed(cannot, 2, lambda t: t.answer == "same"), "cannot be told")
    return rows

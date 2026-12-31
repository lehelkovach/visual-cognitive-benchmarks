"""Identity under change, version 2: how like, and how changed, are drawn from ranges.

Version 1 has three fixed likenesses (0.2, 0.6, 0.9) and one fixed change (0.85). A bar that
happens to fall between them looks better than it is. Here, for every trial, another thing
is like the first by a number drawn from ``LIKE``, and a changed thing is like its old self
by a number drawn from ``CHANGE``. So a changed thing and another thing can look equally
like the first, and no bar parts them: by the look alone some trials cannot be got right,
and the test says how many (``ceilings``).

The trial itself is version 1's (``vcb.identity.trial``): three looks at a thing; then it
stays in view, or everything is out of sight for a while; then a thing is shown and the
question is put before anything may be learned from it. Eight kinds of trial (the same or
another, look unchanged or changed, in view or after a gap), each drawn ``DRAWS`` times a
seed: 24 trials a seed, half of them the same thing.
"""

from __future__ import annotations

from itertools import product
from typing import Any

import numpy as np

from vcb import identity
from vcb.core import System
from vcb.identity import Trial
from vcb.results import row

VERSION = 2
LIKE, CHANGE = (0.1, 0.95), (0.6, 0.95)
DRAWS = 3
KINDS = list(product(("same", "different"), ("unchanged", "changed"),
                     ("continuous", "occluded")))
BANDS = (0.1, 0.4, 0.6, 0.7, 0.8, 0.9, 1.0)       # how like the first the thing shown is


def band(alike: float) -> str:
    for low, high in zip(BANDS, BANDS[1:], strict=False):
        if alike < high or high == BANDS[-1]:
            return f"{low:.1f} to {high:.1f}"
    raise AssertionError


def trial(system: System, seed: int, who: str, look: str, path: str,
          bar: float | None = None) -> Trial:
    rng = np.random.default_rng([seed, VERSION])
    likeness, changed = float(rng.uniform(*LIKE)), float(rng.uniform(*CHANGE))
    alike = (1.0 if who == "same" else likeness) * (changed if look == "changed" else 1.0)
    return identity.trial(system, seed, who, look, path, band(alike), likeness, bar, changed)


def run(system: System, seeds: int = 100, first: int = 0,
        bar: float | None = None) -> dict[str, list[Trial]]:
    """24 trials a seed, and the block that cannot be told (as in version 1)."""
    which = range(first, first + seeds)
    asked = [trial(system, 1000 * s + i, *kind, bar=bar)
             for s in which for i, kind in enumerate(KINDS * DRAWS)]
    cannot = [identity.trial(system, 1000 * s + 500 + i, who, "unchanged", "occluded", "high",
                             1.0, bar)
              for s in which for i, who in enumerate(("same", "different"))]
    return {"asked": asked, "cannot": cannot}


def ceilings(asked: list[Trial], width: float = 0.025) -> tuple[float, float]:
    """About the most that can be got right: by the look alone, and by the look and what
    stays in view. Trials are put in narrow bands by how like the first the thing shown
    was made; in a band the best answer by the look is whichever is commoner there. In view,
    what stays in view settles it; after a gap there is only the look."""
    def by_look(trials: list[Trial]) -> float:
        same: dict[int, int] = {}
        other: dict[int, int] = {}
        for t in trials:
            into = same if t.truth == "same" else other
            into[int(t.alike / width)] = into.get(int(t.alike / width), 0) + 1
        return float(sum(max(same.get(b, 0), other.get(b, 0)) for b in set(same) | set(other)))
    hidden = [t for t in asked if t.path == "occluded"]
    return (by_look(asked) / len(asked),
            (len(asked) - len(hidden) + by_look(hidden)) / len(asked))


def score(system: str, got: dict[str, list[Trial]], mode: str = "vector") -> list[dict[str, Any]]:
    """Version 1's measures; right by kind of trial (8); and right by how like the first
    the thing shown was, for the same thing and for another, in view and after a gap."""
    conditions: list[tuple[str, Any]] = [
        (", ".join(k), lambda t, k=k: (t.who, t.look, t.path) == k) for k in KINDS]
    for who, path in product(("same", "different"), ("continuous", "occluded")):
        for low, high in zip(BANDS, BANDS[1:], strict=False):
            label = f"{low:.1f} to {high:.1f}"
            conditions.append((f"{who}, {path}, {label} like the first",
                               lambda t, w=who, p=path, b=label: (t.who, t.path, t.like)
                               == (w, p, b)))
    rows = identity.score(system, got, mode, VERSION, conditions)
    look, view = ceilings(got["asked"])
    for name, value in (("about the most the look alone allows", look),
                        ("about the most the look and what stays in view allow", view)):
        rows.append(row("identity-under-change", VERSION, system, name, value, mode=mode,
                        n=len(got["asked"])))
    return rows

"""Measures that do not depend on where a system puts its own bar."""

from __future__ import annotations

import numpy as np


def auroc(same: np.ndarray, different: np.ndarray) -> float:
    """How often the evidence for "same" is higher on a same trial than on a different one
    (ties count half). 0.5 is chance, 1 is perfect."""
    same, different = np.asarray(same, float), np.asarray(different, float)
    if not len(same) or not len(different):
        return float("nan")
    more = (same[:, None] > different[None]).mean()
    return float(more + 0.5 * (same[:, None] == different[None]).mean())


def bar_at(different: np.ndarray, accept: float) -> float:
    """The lowest bar at which no more than ``accept`` of different trials pass."""
    different = np.sort(np.asarray(different, float))
    if not len(different):
        return float("-inf")
    allowed = int(np.floor(accept * len(different)))
    return float(np.nextafter(different[len(different) - allowed - 1], np.inf))


def passed(evidence: np.ndarray, bar: float) -> float:
    evidence = np.asarray(evidence, float)
    return float((evidence >= bar).mean()) if len(evidence) else float("nan")


def interval(values: np.ndarray, draws: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """A mean and its 95% interval, resampling the independent units given."""
    values = np.asarray(values, float)
    if not len(values):
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = values[rng.integers(len(values), size=(draws, len(values)))].mean(axis=1)
    return float(values.mean()), float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))

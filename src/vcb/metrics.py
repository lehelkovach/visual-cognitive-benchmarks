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


def brier(p: np.ndarray, came_true: np.ndarray) -> float:
    """The mean squared distance of a chance from what came true: 0 perfect, 0.25 for always
    saying a half, 1 for being sure and wrong every time."""
    p, y = np.asarray(p, float), np.asarray(came_true, float)
    return float(np.mean((p - y) ** 2)) if len(p) else float("nan")


def log_loss(p: np.ndarray, came_true: np.ndarray, least: float = 1e-3) -> float:
    """The mean surprise at what came true (0.69 for always saying a half). Chances are kept
    ``least`` away from 0 and 1, so that one sure mistake does not count for ever."""
    p, y = np.clip(np.asarray(p, float), least, 1 - least), np.asarray(came_true, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))) if len(p) else float("nan")


def miscalibration(p: np.ndarray, came_true: np.ndarray, bins: int = 10) -> float:
    """Of the trials given a chance of about so much, how many came true? The mean gap
    between the two, weighted by how many trials each band holds (expected calibration
    error)."""
    p, y = np.asarray(p, float), np.asarray(came_true, float)
    if not len(p):
        return float("nan")
    band = np.minimum((p * bins).astype(int), bins - 1)
    return float(sum((band == b).mean() * abs(p[band == b].mean() - y[band == b].mean())
                     for b in range(bins) if (band == b).any()))


def calibrated(fit_on: np.ndarray, came_true: np.ndarray, then: np.ndarray,
               steps: int = 200) -> np.ndarray:
    """Evidence turned into chances: a logistic curve fitted to ``fit_on`` and what came
    true there, read off at ``then``. So that a system that gives only evidence can be
    scored as chances are, on trials the curve never saw."""
    x, y = np.asarray(fit_on, float), np.asarray(came_true, float)
    then = np.asarray(then, float)
    if not len(x) or y.min() == y.max():
        return np.full(len(then), float(y.mean()) if len(y) else 0.5)
    middle, spread = x.mean(), max(float(x.std()), 1e-9)
    z = (x - middle) / spread
    a = b = 0.0
    for _ in range(steps):                      # Newton's method, two numbers
        q = 1 / (1 + np.exp(-(a * z + b)))
        w = np.maximum(q * (1 - q), 1e-9)
        g = np.array([np.sum((q - y) * z), np.sum(q - y)]) + 1e-3 * np.array([a, b])
        h = np.array([[np.sum(w * z * z) + 1e-3, np.sum(w * z)], [np.sum(w * z), np.sum(w) + 1e-3]])
        step = np.linalg.solve(h, g)
        a, b = a - step[0], b - step[1]
        if float(np.abs(step).max()) < 1e-9:
            break
    return 1 / (1 + np.exp(-(a * (then - middle) / spread + b)))

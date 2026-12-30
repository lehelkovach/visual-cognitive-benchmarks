"""The baselines, the measures and the format of results."""

from __future__ import annotations

import json

import numpy as np
import pytest

from vcb import metrics, results
from vcb.baselines import AlwaysNew, AlwaysSame, Continuity, Nearest
from vcb.core import Stimulus, load_system


def test_nearest_recruits_binds_and_a_question_keeps_nothing() -> None:
    a, b = np.eye(8)[:2]
    one = Nearest(0.9)
    assert one.observe(Stimulus("vector", a)).token == 0
    assert one.observe(Stimulus("vector", b)).token == 1
    before = one.snapshot()
    asked = one.observe(Stimulus("vector", np.eye(8)[2], learn=False))
    assert asked.token is None and asked.best in (0, 1) and one.snapshot() == before
    again = Nearest(0.9)
    again.restore(before)
    assert again.observe(Stimulus("vector", a, learn=False)).token == 0
    assert one.observe(Stimulus("picture", None)).status == "unsupported"
    one.reset(bar=0.0)                                   # a bar of nothing: all is one thing
    assert [one.observe(Stimulus("vector", x)).token for x in (a, b)] == [0, 0]


def test_continuity_believes_its_tracks_and_the_floors_are_floors() -> None:
    a, b = np.eye(8)[:2]
    eye = Continuity(0.9)
    assert eye.observe(Stimulus("vector", a, track="t", visible=("t",))).token == 0
    kept = eye.observe(Stimulus("vector", b, track="t", visible=("t",)))
    assert kept.token == 0                               # the same track: the same thing
    near = (a + 0.1 * b) / np.linalg.norm(a + 0.1 * b)
    two = eye.observe(Stimulus("vector", near, track="u", visible=("t", "u")))
    assert two.token == 1                                # in view together: two things
    assert AlwaysSame().observe(Stimulus("vector", a)).token == 0
    new = AlwaysNew()
    new.reset()
    assert [new.observe(Stimulus("vector", a)).token for _ in range(2)] == [0, 1]
    assert load_system("nearest:0.5").default == 0.5
    assert load_system("continuity").name == "continuity"
    with pytest.raises(ValueError):
        load_system("nobody")


def test_measures_and_rows() -> None:
    same, different = np.array([0.9, 0.8, 0.7]), np.array([0.6, 0.75, 0.1])
    assert metrics.auroc(same, different) == pytest.approx(8 / 9)
    assert metrics.auroc(same, same) == 0.5
    bar = metrics.bar_at(different, 0.0)
    assert metrics.passed(different, bar) == 0.0
    assert metrics.passed(same, bar) == pytest.approx(2 / 3)
    mean, low, high = metrics.interval(np.array([0.0, 1.0, 1.0, 1.0]))
    assert mean == 0.75 and low <= mean <= high
    r = results.row("b", 1, "s", "right", 0.5, mode="vector", n=4, told=("true boxes",))
    assert r["schema"] == results.SCHEMA and r["told"] == ["true boxes"]
    empty = results.row("b", 1, "s", "m", float("nan"), mode="vector")
    assert json.loads(json.dumps(empty))["value"] is None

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


def test_chances_are_scored_and_evidence_can_be_turned_into_chances() -> None:
    y = np.array([1.0, 1.0, 0.0, 0.0])
    assert metrics.brier(np.array([1.0, 1.0, 0.0, 0.0]), y) == 0.0
    assert metrics.brier(np.full(4, 0.5), y) == 0.25
    assert metrics.log_loss(np.full(4, 0.5), y) == pytest.approx(np.log(2))
    assert metrics.log_loss(np.array([0.0, 1.0, 0.0, 0.0]), y) < 10     # one sure mistake
    assert metrics.miscalibration(np.array([0.75, 0.75, 0.75, 0.75]), np.array([1, 1, 1, 0])) == 0
    assert metrics.miscalibration(np.ones(4), y) == 0.5
    rng = np.random.default_rng(0)
    truth = (rng.random(400) < 0.5).astype(float)
    evidence = truth * 2 + rng.normal(size=400)             # higher when true, and noisy
    chances = metrics.calibrated(evidence[:200], truth[:200], evidence[200:])
    assert 0 <= chances.min() and chances.max() <= 1
    assert metrics.brier(chances, truth[200:]) < 0.2 < 0.25
    assert (metrics.calibrated(evidence[:5], np.ones(5), evidence[200:]) == 1.0).all()


def test_the_reference_observer_holds_chances_and_says_when_it_cannot_tell() -> None:
    from vcb.bayes import Bayes

    a, b = np.eye(16)[:2]
    near = (a + 0.45 * b) / np.linalg.norm(a + 0.45 * b)    # like a, and not much like it
    one = Bayes()
    first = one.observe(Stimulus("vector", a, track="t", visible=("t",)))
    assert first.token == 0 and first.belief == {None: 1.0}
    again = one.observe(Stimulus("vector", near, track="t", visible=("t",)))
    assert again.token == 0 and again.belief[0] > 0.95          # still on its track
    before = one.snapshot()
    beside = one.observe(Stimulus("vector", a, learn=False, track="u", visible=("t", "u")))
    assert beside.token is None and beside.belief == {None: 1.0}   # that one is over there
    one.observe(Stimulus("gap", 30))
    back = one.observe(Stimulus("vector", a, learn=False))
    assert back.token == 0 and back.belief[0] > 0.8 and one.snapshot() == before
    asked = [one.observe(Stimulus("vector", (a + m * b) / np.linalg.norm(a + m * b),
                                  learn=False)) for m in np.linspace(0.25, 3.0, 56)]
    chance = [r.belief[0] for r in asked]
    assert chance == sorted(chance, reverse=True)               # less like it, less likely it
    doubt = [r for r in asked if r.status == "abstain"]         # between the two, it says so
    assert doubt and all(r.token is None and 0.4 < r.belief[0] < 0.6 for r in doubt)
    assert all(sum(r.belief.values()) == pytest.approx(1.0) for r in asked)
    far = one.observe(Stimulus("vector", b, learn=False))
    assert far.token is None and far.status == "ok" and far.belief[None] > 0.6
    flat = load_system("bayes-flat")
    flat.observe(Stimulus("vector", a, track="t", visible=("t",)))
    told = flat.observe(Stimulus("vector", a, learn=False, track="u", visible=("t", "u")))
    assert told.token == 0 and flat.name == "bayes-flat"        # it does not believe tracks
    kept = Bayes()
    kept.restore(before)
    assert kept.observe(Stimulus("vector", a, learn=False)).token == 0

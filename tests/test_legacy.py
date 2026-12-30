"""The first suite still gives its first results, with no learner installed."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vcb import legacy_v1
from vcb.baselines import Nearest

WAS = Path(__file__).parent.parent / "results" / "legacy_v1"


@pytest.mark.parametrize(("file", "bar"), [("plain_tokens.json", None),
                                           ("plain_tokens75.json", 0.75)])
def test_the_plain_baseline_gives_the_first_results_for_plain_tokens(file: str, bar) -> None:
    """One of the two systems of the first run was plain recruit-or-bind tokens at a bar of
    0.75 (named "ofl" there): the ``nearest`` baseline. So its first results must come out
    of this package by itself, exactly."""
    was = json.loads((WAS / file).read_text())
    got = json.loads(json.dumps(legacy_v1.suite(Nearest(0.75, "ofl"), 12, bar)))
    assert {k: was[k] for k in got} == got


def test_the_suite_refuses_nonsense() -> None:
    with pytest.raises(ValueError):
        legacy_v1.suite(Nearest(), 0)
    with pytest.raises(ValueError):
        legacy_v1.suite(Nearest(), 1, 2)

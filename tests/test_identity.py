"""Identity under change, on vectors and as films."""

from __future__ import annotations

import csv
import json

import numpy as np
import pytest

from vcb import identity
from vcb.baselines import AlwaysNew, AlwaysSame, Continuity, Nearest
from vcb.cli import main


def _value(rows: list[dict], metric: str, condition: str | None = None) -> float:
    return next(r["value"] for r in rows if r["metric"].startswith(metric)
                and r["condition"] == condition)


def test_the_other_one_is_exactly_as_like_as_it_is_said_to_be() -> None:
    for like, cos in identity.LIKENESS.items():
        a, other, change, view = identity.world(3, cos)
        assert float(a @ other) == pytest.approx(cos)
        assert float(a @ change(a)) == pytest.approx(identity.CHANGED), like
        assert float(a @ view(a)) > 0.93


def test_the_floors_score_half_and_the_bar_free_measures_do_not_move_with_the_bar() -> None:
    same = identity.score("s", identity.run(AlwaysSame(), 6))
    new = identity.score("n", identity.run(AlwaysNew(), 6))
    assert _value(same, "right") == 0.5 == _value(new, "right")
    assert _value(same, "different taken for the same") == 1.0
    assert _value(new, "same taken for different") == 1.0
    low, high = (identity.score("x", identity.run(Nearest(bar), 20)) for bar in (0.5, 0.9))
    assert _value(low, "right") != _value(high, "right")
    assert _value(low, "evidence parts") == _value(high, "evidence parts") > 0.85
    assert _value(low, "same passed") == _value(high, "same passed")


def test_being_told_the_tracks_helps_where_things_are_in_view_and_not_after_a_gap() -> None:
    plain = identity.score("p", identity.run(Nearest(0.75), 20))
    told = identity.score("c", identity.run(Continuity(0.75), 20))
    assert _value(told, "right") > _value(plain, "right")
    cell = "different, unchanged, continuous, high"
    assert _value(plain, "right", cell) == 0.0 and _value(told, "right", cell) == 1.0
    assert _value(told, "right", "different, unchanged, occluded, high") == 0.0   # nothing to go by
    again = identity.score("p", identity.run(Nearest(0.75), 20))
    assert again == plain                                       # the same every time


def test_the_command_line_compares_and_writes_rows(tmp_path, capsys) -> None:
    out = tmp_path / "rows.jsonl"
    assert main(["compare", "--systems", "nearest:0.5,continuity", "--seeds", "4",
                 "--out", str(out)]) == 0
    shown = capsys.readouterr().out
    assert "nearest:0.5" in shown and "the hardest first" in shown
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert {r["system"] for r in rows} == {"nearest:0.5", "continuity"}
    assert all(r["schema"] == "vcb.results.v1" and r["mode"] == "vector" for r in rows)
    assert main(["list", "benchmarks"]) == 0 and main(["datasets", "status"]) == 0


def test_a_person_can_take_it_from_films_and_is_scored_the_same_way(tmp_path) -> None:
    pytest.importorskip("cv2")
    from vcb import films

    plan = films.trials(1)
    assert len(plan) == 26 and sorted(t["trial"] for t in plan) == list(range(1, 27))
    world = films.film("different", "changed", "occluded", "high", 5)
    assert [t.name for t in world.things] == ["a", "b"] and world.walls
    folder = films.make_sheet(tmp_path / "test", 1)
    assert len(list(folder.glob("trial_*.mp4"))) == 26
    key = {t["trial"]: t for t in json.loads((folder / "key.json").read_text())}
    lines = list(csv.reader((folder / "sheet.csv").open()))
    for line in lines[1:]:                       # somebody who is always right, and sure
        t = key[int(line[0])]
        line[3], line[4] = ("unsure", "1") if t["alike"] else (t["who"], "5")
    with (folder / "sheet.csv").open("w", newline="") as f:
        csv.writer(f).writerows(lines)
    rows = identity.score("me", films.read_sheet(folder / "sheet.csv", folder / "key.json"))
    assert _value(rows, "right") == 1.0 and _value(rows, "evidence parts") == 1.0
    assert _value(rows, "said it could not tell", "cannot be told") == 1.0
    assert main(["human", "score", str(folder), "--who", "me"]) == 0
    pasted = tmp_path / "answers.csv"            # as the test page gives them: no key needed
    pasted.write_text("trial,answer,sure\n" + "\n".join(
        f"{n},{'unsure' if t['alike'] else t['who']},5" for n, t in sorted(key.items())))
    again = identity.score("me", films.read_sheet(pasted, 1))
    assert _value(again, "right") == 1.0 and main(["human", "score", str(pasted)]) == 0


class _SeesTruth:
    """A system that sees every thing where it is and knows each by its true name."""

    name, capabilities = "sees-truth", frozenset({"perception"})

    def reset(self, seed: int = 0, **options) -> None:
        self.t = 0

    def observe(self, stimulus):
        from vcb.core import Response
        from vcb.shapes import picture
        _, truth = picture(self.world, self.t)
        self.t += 1
        return Response(extra={"things": [{"box": x["box"], "token": x["name"]}
                                          for x in truth if x["box"]]})


def test_a_system_that_sees_takes_the_films_from_pictures_alone(monkeypatch) -> None:
    pytest.importorskip("cv2")
    from vcb import films

    system = _SeesTruth()
    real = films.film

    def made(*args, **kw):
        system.world = real(*args, **kw)
        return system.world
    monkeypatch.setattr(films, "film", made)
    got = films.run(system, 1)
    assert np.mean([t.answer == t.truth for t in got["asked"]]) == 1.0


def test_a_sweep_hands_each_bar_to_the_system_and_seeds_can_start_anywhere(capsys) -> None:
    low = identity.score("n", identity.run(Nearest(0.75), 6, bar=0.5))
    assert low == identity.score("n", identity.run(Nearest(0.5), 6))
    assert identity.run(Nearest(), 2, first=7)["asked"] == identity.run(Nearest(), 9)["asked"][-48:]
    assert main(["sweep", "--systems", "nearest", "--bars", "0.5,0.9", "--seeds", "4"]) == 0
    shown = capsys.readouterr().out
    assert "0.50" in shown and "0.90" in shown and "merged" in shown


def test_chances_are_reported_for_a_system_that_gives_them_and_made_for_one_that_does_not() -> None:
    from vcb.core import load_system

    plain = identity.score("n", identity.run(Nearest(0.75), 10))
    holds = identity.score("b", identity.run(load_system("bayes"), 10))
    assert 0.0 < _value(plain, "Brier, as it answered") < 0.25
    assert 0.0 < _value(plain, "Brier of its evidence") < 0.25
    assert not [r for r in plain if r["metric"].startswith("Brier of the chances")]
    assert 0.0 < _value(holds, "Brier of the chances it gave") < 0.15
    assert _value(holds, "said it could not tell") > 0.05
    assert _value(holds, "Brier of the chances it gave", "cannot be told") > 0.25
    told = identity.score("c", identity.run(Continuity(0.75), 10))
    assert _value(told, "evidence parts") > _value(plain, "evidence parts")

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


def test_version_2_draws_likeness_and_change_and_no_bar_is_lucky(capsys) -> None:
    from vcb import identity2

    got = identity2.run(Nearest(0.75), 12)
    asked = got["asked"]
    assert len(asked) == 12 * 24 and len(got["cannot"]) == 24
    assert got == identity2.run(Nearest(0.75), 12)                 # the same every time
    assert sum(t.truth == "same" for t in asked) == len(asked) // 2
    changed = [t.alike for t in asked if t.who == "same" and t.look == "changed"]
    other = [t.alike for t in asked if t.who == "different" and t.look == "unchanged"]
    assert 0.6 <= min(changed) and max(changed) <= 0.95 and len(set(changed)) == len(changed)
    assert 0.1 <= min(other) and max(other) <= 0.95
    assert min(other) < 0.6 < max(other) and max(changed) > min(o for o in other if o > 0.6)
    assert all(t.like == identity2.band(t.alike) for t in asked)
    assert identity2.band(0.1) == "0.1 to 0.4" and identity2.band(1.0) == "0.9 to 1.0"
    look, view = identity2.ceilings(asked)
    assert 0.75 < look < view < 1.0
    rows = identity2.score("n", got)
    assert {r["version"] for r in rows} == {2}
    assert _value(rows, "about the most the look alone allows") == pytest.approx(look, abs=1e-4)
    assert _value(rows, "right", "same, unchanged, occluded") == 1.0
    right = [_value(identity2.score("n", identity2.run(Nearest(), 12, bar=b)), "right")
             for b in (0.5, 0.6, 0.75, 0.9)]
    assert max(right) - min(right) < 0.15 and max(right) <= look + 0.05    # no bar stands out
    told = identity2.score("c", identity2.run(Continuity(0.75), 12))
    assert _value(told, "right") > _value(rows, "right")
    assert _value(told, "right", "different, unchanged, continuous") == 1.0
    assert main(["compare", "--test", "2", "--systems", "nearest,bayes", "--seeds", "4"]) == 0
    assert "about the most the look alone allows" in capsys.readouterr().out
    assert main(["run", "identity2", "--system", "nearest", "--seeds", "2"]) == 0


def test_a_film_can_be_shown_with_its_boxes_or_its_tracks_and_what_is_made_of_it_is_kept() -> None:
    pytest.importorskip("cv2")
    from vcb import films
    from vcb.core import Response

    class Believes:
        """Gives every told box the token of its track; with boxes alone, one token to all."""
        name, capabilities = "believes", frozenset({"perception"})

        def reset(self, seed: int = 0, **options) -> None:
            self.seen = []

        def observe(self, stimulus):
            self.seen.append(stimulus.boxes)
            return Response(extra={"things": [{"box": list(box), "token": track or "one"}
                                              for box, track in stimulus.boxes or ()]})

    hide = next(t for t in films.trials(1) if (t["who"], t["path"], t["alike"])
                == ("same", "occluded", False))
    system, record = Believes(), {}
    alone = films.watch(system, hide, record={})
    assert set(system.seen) == {None} and alone.answer == "different"       # told nothing
    boxes = films.watch(system, hide, told="boxes", record=record)
    assert boxes.answer == "same" and all(track is None for b in system.seen for _, track in b)
    assert {tokens[0] for _, tokens in record["a"]} == {"one"}
    assert () in system.seen and None not in system.seen      # told that nothing is in view
    record = {}
    tracks = films.watch(system, hide, told="tracks", record=record)
    names = [track for b in system.seen for _, track in b]
    assert len(set(names)) == 2 and names[0] != names[-1]     # a new track after being hidden
    assert tracks.answer == "different"                  # so the tracks do not say who it is
    assert [tokens for _, tokens in record["a"]][0] == [names[0]]
    kept: list = []
    got = films.run(system, 1, told="tracks", records=kept)
    assert len(kept) == 26 and len(got["asked"]) == 24 and "things" in kept[0]
    rows = identity.score("b", got, "pixels", told=("true tracks",))
    assert all(r["told"] == ["true tracks"] for r in rows)


def test_what_is_told_with_a_film_does_not_say_who_is_who() -> None:
    """Three that look at no picture, only at what is told: the first letter of a track's name,
    its place among the boxes, and whether anything was ever out of sight."""
    pytest.importorskip("cv2")
    from vcb import films
    from vcb.core import Response

    class Reads:
        name, capabilities = "reads", frozenset({"perception"})

        def __init__(self, how) -> None:
            self.how = how

        def reset(self, seed: int = 0, **options) -> None:
            pass

        def observe(self, stimulus):
            return Response(extra={"things": [{"box": list(box), "token": self.how(i, track)}
                                              for i, (box, track) in enumerate(stimulus.boxes)]})

    for how in (lambda i, track: track[0], lambda i, track: i):
        got = films.run(Reads(how), 1, told="tracks")
        hidden = [t for t in got["asked"] if t.path == "occluded"]
        assert len(hidden) == 12
        assert sum(t.answer == t.who for t in hidden) <= 8         # 6 is one answer to all
        assert len({t.answer for t in got["cannot"]}) == 1         # no telling them apart

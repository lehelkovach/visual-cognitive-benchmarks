"""Identity under change as films: the same twenty-four kinds of trial, for eyes.

A thing is shown turning. Then, in view the whole time or after passing behind a wall,
there is a thing at the end of the film, and the question is the one ``vcb.identity`` asks:
**is the thing in view at the end the one you saw at the start?** Same, different, or
cannot tell; and how sure.

A person takes it from the films and a sheet (``make_sheet``); a system that sees takes it
from the pictures (``run``). Both are scored by ``vcb.identity.score``.

How like the first thing the other one is: low, another kind and other colours; medium, the
same kind in other colours; high, the same kind and colours in another pattern. In the block
that cannot be told the other is exactly alike.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from vcb.core import Stimulus, System
from vcb.identity import CELLS, Trial
from vcb.shapes import KINDS, Scene, Thing, Wall, picture, stream

PICTURES, CHANGE_AT = 64, 34
QUESTION = "Is the thing in view at the end the one you saw at the start?"
PATTERNS = ("plain", "stripes", "halves", "dots")


def film(who: str, look: str, path: str, like: str, seed: int, alike: bool = False) -> Scene:
    """One trial as a scene. The first thing is named "a"; the other "b"."""
    rng = np.random.default_rng(seed)
    colours = sorted({"green", "blue", "yellow", "purple", "white", "teal", "pink", "black"})
    # (no red or orange: the mark is red and must show on anything)
    kind = str(rng.choice(KINDS))
    one, two, three, four = (str(c) for c in rng.choice(colours, size=4, replace=False))
    pattern = str(rng.choice(PATTERNS))
    first: dict[str, Any] = {"kind": kind, "colours": (one, two), "pattern": pattern}
    if alike:
        other = dict(first)
    elif like == "low":
        other = {"kind": str(rng.choice([k for k in KINDS if k != kind])),
                 "colours": (three, four), "pattern": str(rng.choice(PATTERNS))}
    elif like == "medium":
        other = {**first, "colours": (three, two)}
    else:
        other = {**first, "pattern": str(rng.choice([p for p in PATTERNS if p != pattern]))}
    mark = (0.3, 0.2, -1.0)
    changed = look == "changed"
    tumble = (0.012, 0.004)
    if path == "occluded":                              # behind a wall, and something comes out
        wall = [Wall((-0.8, -3, 0.8, 3), depth=5.0)]
        going, start = (0.11, 0.0, 0.0), (-3.5, 0.0, 7.0)
        behind = 32                                     # the picture at which it is hidden
        a = Thing("a", **first, at=start, going=going, tumble=tumble,
                  mark=mark if changed else None, mark_from=behind,
                  leaves=PICTURES if who == "same" else behind)
        things = [a]
        if who == "different":
            things.append(Thing("b", **other, at=start, going=going, tumble=tumble,
                                mark=mark if changed else None, appears=behind))
        return Scene(things, wall, pictures=PICTURES, seed=seed)
    if who == "same":                                   # in view the whole time
        a = Thing("a", **first, at=(-1.2, 0.0, 5.5), going=(0.04, 0.0, 0.0), tumble=tumble,
                  sway=(0.0, 0.15, 0.0), mark=mark if changed else None, mark_from=CHANGE_AT)
        return Scene([a], pictures=PICTURES, seed=seed)
    a = Thing("a", **first, at=(-1.4, 0.0, 5.5), going=(-0.035, 0.0, 0.0), tumble=tumble,
              sway=(0.0, 0.15, 0.0), leaves=PICTURES - 12)
    b = Thing("b", **other, at=(4.2, 0.0, 5.5), going=(-0.06, 0.0, 0.0), tumble=tumble,
              mark=mark if changed else None, appears=24)
    return Scene([a, b], pictures=PICTURES, seed=seed)


def trials(seeds: int, first: int = 0) -> list[dict[str, Any]]:
    """Every trial of the test, in a shuffled order that is the same every time."""
    which = range(first, first + seeds)
    out = [{"who": w, "look": lk, "path": p, "like": s, "seed": 1000 * n + i, "alike": False}
           for n in which for i, (w, lk, p, s) in enumerate(CELLS)]
    out += [{"who": w, "look": "unchanged", "path": "occluded", "like": "high",
             "seed": 1000 * n + 500 + i, "alike": True}
            for n in which for i, w in enumerate(("same", "different"))]
    order = np.random.default_rng(0).permutation(len(out))
    return [{"trial": k + 1, **out[i]} for k, i in enumerate(order)]


def make_sheet(folder: str | Path, seeds: int = 1, fps: float = 8.0) -> Path:
    """Films and an answer sheet for a person: ``trial_001.mp4`` ..., ``sheet.csv`` to fill
    in (same, different or unsure; and how sure, 1 to 5), and ``key.json``, which is not to
    be looked at before answering."""
    import cv2

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    plan = trials(seeds)
    for t in plan:
        world = film(t["who"], t["look"], t["path"], t["like"], t["seed"], t["alike"])
        out = cv2.VideoWriter(str(folder / f"trial_{t['trial']:03d}.mp4"),
                              cv2.VideoWriter_fourcc(*"mp4v"), fps, (640, 360))
        for image, _ in stream(world):
            out.write(image)
        out.release()
    with (folder / "sheet.csv").open("w", newline="", encoding="utf-8") as f:
        sheet = csv.writer(f)
        sheet.writerow(["trial", "film", "question", "answer (same / different / unsure)",
                        "how sure (1 to 5)"])
        sheet.writerows([t["trial"], f"trial_{t['trial']:03d}.mp4", QUESTION, "", ""]
                        for t in plan)
    (folder / "key.json").write_text(json.dumps(plan), encoding="utf-8")
    return folder


def read_sheet(sheet: str | Path, key: str | Path | int = 1) -> dict[str, list[Trial]]:
    """A person's filled-in sheet as trials, to be scored like any system's. The key is
    ``key.json``, or the number of seeds the films were made for (the trials are the same
    every time). The sheet is ``sheet.csv`` as made here, or three columns, ``trial, answer,
    sure``, as the test page gives them."""
    made = trials(key) if isinstance(key, int) else json.loads(Path(key).read_text("utf-8"))
    plan = {t["trial"]: t for t in made}
    asked: dict[int, Trial] = {}
    with Path(sheet).open(newline="", encoding="utf-8") as f:
        lines = [line for line in csv.reader(f) if line]
        at = (1, 2) if len(lines[0]) == 3 else (3, 4)
        for line in lines[1:]:
            t = plan[int(line[0])]
            answer = line[at[0]].strip().lower()
            if answer not in ("same", "different", "unsure"):
                raise ValueError(f"trial {line[0]}: answer same, different or unsure")
            sure = float(line[at[1]]) if len(line) > at[1] and line[at[1]].strip() else 3.0
            evidence = {"same": sure, "unsure": 0.0, "different": -sure}[answer]
            asked[t["trial"]] = Trial(t["who"], t["look"], t["path"], t["like"], answer,
                                      evidence, t["who"], True)
    missing = sorted(set(plan) - set(asked))
    if missing:
        raise ValueError(f"no answer for trials {missing[:5]}")
    by = sorted(plan.values(), key=lambda t: (t["alike"], t["seed"]))
    return {"asked": [asked[t["trial"]] for t in by if not t["alike"]],
            "cannot": [asked[t["trial"]] for t in by if t["alike"]]}


def _overlap(a: list[float], b: list[float]) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    inter = max(0.0, w) * max(0.0, h)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


TOLD = (None, "boxes", "tracks")


def _mark(seed: int, name: str, part: int) -> str:
    """A track's name: another for each time a thing is in view, with nothing in it of which
    thing that is."""
    return hashlib.blake2s(f"{seed} {name} {part}".encode(), digest_size=6).hexdigest()


def watch(system: System, t: dict[str, Any], step: int = 1, last: int = 12,
          told: str | None = None, record: dict[str, Any] | None = None) -> Trial:
    """A system that sees takes one trial from its pictures. With ``told`` None it is given
    the pictures alone; with "boxes", also where each thing is in each picture; with
    "tracks", also which box is which thing while that thing stays in view (never across a
    time wholly out of sight: what comes back is on a new track, whose name says nothing of
    which thing it was). They are told in every picture, left to right; an empty tuple is a
    picture with nothing in view, and None is not being told. The truth is otherwise used
    only to read off which of its things is the one asked about. Its token for the first
    thing is the one it gave it most while that was alone in view; its answer is whether the
    thing at the end has that token.

    ``record``, if given, is filled with what the system made of each thing, picture by
    picture: for each thing's name, a list of (picture, the tokens of its boxes over it)."""
    world = film(t["who"], t["look"], t["path"], t["like"], t["seed"], t["alike"])
    system.reset(t["seed"])
    start: list[Any] = []
    end: list[Any] = []
    unsure = 0
    part: dict[str, int] = {}                 # which time in view each thing is on
    hidden: set[str] = set()
    for i in range(0, world.pictures, step):
        image, truth = picture(world, i)
        boxes = []
        for x in truth:
            if not x["box"]:
                hidden.add(x["name"])
                continue
            if x["name"] in hidden or x["name"] not in part:
                part[x["name"]] = part.get(x["name"], 0) + 1
                hidden.discard(x["name"])
            boxes.append((tuple(float(v) for v in x["box"]),
                          _mark(t["seed"], x["name"], part[x["name"]]) if told == "tracks"
                          else None))
        got = system.observe(Stimulus("picture", image,
                                      boxes=tuple(sorted(boxes)) if told else None))
        if got.status == "unsupported":
            raise ValueError(f"{system.name} does not take tests on pictures")
        things = got.extra.get("things", [])
        if record is not None:
            for x in truth:
                if x["box"] and x["seen"] >= 0.5:
                    record.setdefault(x["name"], []).append(
                        (i, [th.get("token") for th in things
                             if _overlap(th["box"], x["box"]) >= 0.3]))
        final = t["who"] == "same" and "a" or "b"
        for name, into in (("a", start if i < 24 else None),
                           (final, end if i >= world.pictures - step * last else None)):
            one = next((x for x in truth if x["name"] == name and x["box"]
                        and x["seen"] >= 0.5), None)
            if into is None or one is None:
                continue
            hit = max(things, key=lambda th: _overlap(th["box"], one["box"]), default=None)
            if hit is not None and _overlap(hit["box"], one["box"]) >= 0.3:
                into.append(hit.get("token"))
                unsure += bool(hit.get("unsure")) and into is end
    tokens = [x for x in start if x is not None]
    home = max(set(tokens), key=tokens.count) if tokens else None
    said = [x for x in end if x is not None]
    if unsure * 2 > max(len(end), 1):
        answer = "unsure"
    elif home is not None and said and max(set(said), key=said.count) == home:
        answer = "same"
    else:
        answer = "different"
    evidence = {"same": 1.0, "unsure": 0.0, "different": -1.0}[answer]
    return Trial(t["who"], t["look"], t["path"], t["like"], answer, evidence, t["who"], True)


def run(system: System, seeds: int = 1, first: int = 0, told: str | None = None,
        records: list[dict[str, Any]] | None = None) -> dict[str, list[Trial]]:
    """Every film of the seeds. ``records``, if given, gets for each film what the system
    made of each thing, picture by picture (see ``watch``), beside the film's kind."""
    plan = sorted(trials(seeds, first), key=lambda t: (t["alike"], t["seed"]))
    got = []
    for t in plan:
        record: dict[str, Any] = {}
        got.append(watch(system, t, told=told, record=record))
        if records is not None:
            records.append({**t, "things": record})
    return {"asked": [g for g, t in zip(got, plan, strict=True) if not t["alike"]],
            "cannot": [g for g, t in zip(got, plan, strict=True) if t["alike"]]}

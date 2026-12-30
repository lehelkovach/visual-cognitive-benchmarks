"""Plain systems to set others beside. None learns anything but what it is shown.

- ``nearest``: a token for each thing; a showing like no token (under its bar) makes a new
  one, else the likest token takes it and moves towards it. The usual recipe.
- ``always-same``: everything is the first thing. ``always-new``: nothing is anything seen.
  The floor on either side: a test these pass tells nothing.
- ``continuity``: ``nearest``, but it believes what it is told of tracks: the same track is
  the same thing, and two tracks in view at once are two things. What following is worth.
"""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from vcb.core import Response, Stimulus, unsupported


def unit(x: np.ndarray) -> np.ndarray:
    return x / max(float(np.linalg.norm(x)), 1e-12)


class Nearest:
    capabilities = frozenset({"memory"})

    def __init__(self, bar: float = 0.75, name: str = "nearest") -> None:
        self.default, self.name = bar, name
        self.reset()

    def reset(self, seed: int = 0, **options: Any) -> None:
        self.bar = self.default if options.get("bar") is None else float(options["bar"])
        self.w: list[np.ndarray] = []
        self.n: list[int] = []

    def _likest(self, x: np.ndarray) -> tuple[int | None, float]:
        if not self.w:
            return None, -1.0
        like = np.array(self.w) @ x
        k = int(like.argmax())
        return k, float(like[k])

    def observe(self, stimulus: Stimulus) -> Response:
        if stimulus.kind == "gap":
            return Response()
        if stimulus.kind != "vector":
            return unsupported()
        x = unit(np.asarray(stimulus.data, dtype=float))
        k, like = self._likest(x)
        if k is not None and like >= self.bar:
            if stimulus.learn:
                self.n[k] += 1
                self.w[k] = unit(self.w[k] + (x - self.w[k]) / self.n[k])
            return Response(k, like, k)
        if not stimulus.learn:
            return Response(None, like, k)
        self.w.append(x.copy())
        self.n.append(1)
        return Response(len(self.w) - 1, like, k)

    def snapshot(self) -> str:
        return json.dumps({"w": [x.tolist() for x in self.w], "n": self.n}, allow_nan=False)

    def restore(self, state: str) -> None:
        saved = json.loads(state)
        self.w, self.n = [np.asarray(x) for x in saved["w"]], list(saved["n"])


class AlwaysSame:
    name, capabilities = "always-same", frozenset({"memory"})

    def reset(self, seed: int = 0, **options: Any) -> None:
        pass

    def observe(self, stimulus: Stimulus) -> Response:
        return Response(0, 1.0, 0) if stimulus.kind in ("vector", "gap") else unsupported()

    def snapshot(self) -> str:
        return "{}"

    def restore(self, state: str) -> None:
        pass


class AlwaysNew(AlwaysSame):
    name = "always-new"

    def reset(self, seed: int = 0, **options: Any) -> None:
        self.count = 0

    def observe(self, stimulus: Stimulus) -> Response:
        if stimulus.kind not in ("vector", "gap"):
            return unsupported()
        if stimulus.kind == "gap" or not stimulus.learn:
            return Response(None, 0.0, None)
        self.count += 1
        return Response(self.count - 1, 0.0, None)

    def snapshot(self) -> str:
        return json.dumps({"count": self.count})

    def restore(self, state: str) -> None:
        self.count = json.loads(state)["count"]


class Continuity(Nearest):
    """``nearest`` that believes its tracks."""

    def __init__(self, bar: float = 0.75) -> None:
        super().__init__(bar, "continuity")

    def reset(self, seed: int = 0, **options: Any) -> None:
        super().reset(seed, **options)
        self.of: dict[Any, int] = {}          # track -> token, while the track lasts

    def observe(self, stimulus: Stimulus) -> Response:
        if stimulus.kind == "gap":
            self.of = {}                       # nothing is followed through a gap
            return Response()
        if stimulus.kind != "vector" or stimulus.track is None:
            return super().observe(stimulus)
        x = unit(np.asarray(stimulus.data, dtype=float))
        if stimulus.track in self.of:          # the same track: the same thing, whatever it
            k = self.of[stimulus.track]        # looks like now
            if stimulus.learn:
                self.n[k] += 1
                self.w[k] = unit(self.w[k] + (x - self.w[k]) / self.n[k])
            return Response(k, 1.0, k)         # as sure as it can be
        taken = {self.of[t] for t in stimulus.visible if t in self.of}
        like = np.array(self.w) @ x if self.w else np.empty(0)
        for k in np.argsort(-like):            # the likest thing that is not in view already
            if int(k) not in taken and like[k] >= self.bar:
                if stimulus.learn:
                    self.of[stimulus.track] = int(k)
                    self.n[k] += 1
                    self.w[k] = unit(self.w[k] + (x - self.w[k]) / self.n[k])
                return Response(int(k), float(like[k]), int(k))
        free = [int(k) for k in np.argsort(-like) if int(k) not in taken]
        best = free[0] if free else None       # the likest that it could be at all
        most = float(like[best]) if free else -1.0
        if not stimulus.learn:
            return Response(None, most, best)
        self.w.append(x.copy())
        self.n.append(1)
        self.of[stimulus.track] = len(self.w) - 1
        return Response(len(self.w) - 1, most, best)

    def snapshot(self) -> str:
        return json.dumps({"w": [x.tolist() for x in self.w], "n": self.n}, allow_nan=False)


def _bayes(sure: float = 0.6) -> Any:
    from vcb.bayes import Bayes
    return Bayes(sure)


def _bayes_flat(sure: float = 0.6) -> Any:
    from vcb.bayes import Bayes
    return Bayes(sure, follows=False)


BASELINES = {"nearest": Nearest, "always-same": AlwaysSame, "always-new": AlwaysNew,
             "continuity": Continuity, "bayes": _bayes, "bayes-flat": _bayes_flat}

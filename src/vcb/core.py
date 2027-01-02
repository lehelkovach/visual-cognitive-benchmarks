"""What a test shows, what a system answers, and what a system must be to take a test.

A **system** is some code; a **subject** is one instance of it with its own memory and
history (``reset`` makes a new subject). A test shows a subject **stimuli** and reads its
**responses**. Nothing here knows how any system works.

What a system need not do, it says so: its ``capabilities`` name what it takes part in, and
a response may be ``unsupported``. An unsupported test is not a wrong answer.
"""

from __future__ import annotations

import importlib
from collections.abc import Hashable
from dataclasses import dataclass, field
from typing import Any, Protocol

# What a stimulus may be. Each is a mode of testing, and says what the system was given:
#   vector   one showing of a thing, as a vector made beforehand (memory alone is tested)
#   boxes    the boxes of the things in one picture, in no order (following alone)
#   picture  one picture, nothing else (the whole of it: finding, following, memory)
#   gap      time passes with nothing in view; data is how many moments
KINDS = ("vector", "boxes", "picture", "gap")
CAPABILITIES = ("memory", "tracking", "perception")
# ok: an answer. abstain: "I cannot tell" (an answer too, scored as such). unsupported: the
# system does not take this kind of test. failed: it broke.
STATUSES = ("ok", "abstain", "unsupported", "failed")


@dataclass(frozen=True)
class Stimulus:
    kind: str
    data: Any = None
    learn: bool = True                    # False: a question only; nothing may be kept of it
    track: Hashable | None = None         # told continuity, if the test gives it (oracle help)
    visible: tuple[Hashable, ...] = ()    # the tracks in view at this moment, if told
    # With a picture, if the test tells them: where things are, as (box, track) pairs. The
    # track is None if only the boxes are told. A track lasts while its thing is in view;
    # after it has been wholly out of sight it comes back on a new track, so that what is
    # told never says which thing it is. None: not told. An empty tuple: told, and nothing
    # is in view.
    boxes: tuple[tuple[tuple[float, ...], Hashable | None], ...] | None = None


@dataclass(frozen=True)
class Response:
    token: Hashable | None = None         # which remembered individual it is taken for
    score: float | None = None            # how like that one (or the likest one) it is
    best: Hashable | None = None          # the likest remembered individual, taken or not
    status: str = "ok"
    extra: dict[str, Any] = field(default_factory=dict)
    # If the system holds chances and not only an answer: for each of its individuals the
    # chance that this is it, and under the key None the chance that it is a new one.
    belief: dict[Hashable | None, float] | None = None


class System(Protocol):
    """What takes a test. ``reset`` makes a new subject (options: ``dim``, the length of
    vectors to come; ``bar``, its own bar for calling two things one, where it has one)."""

    name: str
    capabilities: frozenset[str]

    def reset(self, seed: int = 0, **options: Any) -> None: ...

    def observe(self, stimulus: Stimulus) -> Response: ...

    def snapshot(self) -> str: ...

    def restore(self, state: str) -> None: ...


def unsupported() -> Response:
    return Response(status="unsupported")


def load_system(spec: str) -> System:
    """A system by name: one of the baselines here (``nearest``, ``always-same``,
    ``always-new``, ``continuity``; ``nearest:0.6`` sets its bar), or ``module:attribute``
    for an adapter in another package (the attribute is called with no arguments)."""
    from vcb import baselines

    name, _, rest = spec.partition(":")
    if name in baselines.BASELINES:
        return baselines.BASELINES[name](float(rest)) if rest else baselines.BASELINES[name]()
    if not rest:
        raise ValueError(f"no such system: {spec!r} (baselines: {', '.join(baselines.BASELINES)}; "
                         "or module:attribute)")
    return getattr(importlib.import_module(name), rest)()

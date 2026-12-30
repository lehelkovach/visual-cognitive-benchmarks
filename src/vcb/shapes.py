"""A small world of solid shapes that turn and move, drawn picture by picture with its truth.

Every picture comes with what is in it: which thing, of which kind, where (the box of its
visible pixels), how much of it can be seen, and whether its mark is on. Nothing is random
but the seed. Things are meshes (ball, box, can, cone, mug, ring) with a look (two colours,
a pattern, and perhaps a mark: a small patch of another colour, the "red nose"). Each has a
path and a tumble. Walls hide what passes behind. The camera may drift.

First written inside one learner and moved here unchanged in what it draws, so that no
learner owns the stimuli. Needs OpenCV
(``pip install visual-cognitive-benchmarks[video]``).
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import numpy as np

SIZE = (640, 360)                 # width, height of a picture
FOCAL = 520.0                     # pixels; the camera looks along +z from the origin
LIGHT = np.array([-0.4, -0.7, -0.6]) / np.linalg.norm([-0.4, -0.7, -0.6])
COLOURS = {"red": (60, 60, 220), "green": (80, 180, 70), "blue": (210, 120, 50),
           "yellow": (60, 210, 230), "purple": (170, 70, 150), "orange": (40, 140, 240),
           "white": (235, 235, 235), "black": (40, 40, 40), "teal": (160, 160, 40),
           "pink": (180, 130, 240), "brown": (50, 90, 140), "grey": (140, 140, 140)}


# ----- meshes: corners (n, 3) in a unit ball, faces (m, 3) wound outward ---------------------
def _grid(point: Any, rows: int, cols: int, wrap: bool) -> tuple[np.ndarray, np.ndarray]:
    """A sheet of rows x cols corners from ``point(u, v)`` (u, v in 0..1), as two triangles
    a cell; ``wrap`` joins its last column to its first."""
    us = np.linspace(0, 1, rows)
    vs = np.linspace(0, 1, cols, endpoint=not wrap)
    corners = np.array([point(u, v) for u in us for v in vs])
    faces = []
    for r in range(rows - 1):
        for c in range(cols if wrap else cols - 1):
            a, b = r * cols + c, r * cols + (c + 1) % cols
            d, e = a + cols, b + cols
            faces += [(a, d, b), (b, d, e)]
    return corners, np.array(faces)


def _join(parts: list[tuple[np.ndarray, np.ndarray]]) -> tuple[np.ndarray, np.ndarray]:
    corners, faces, n = [], [], 0
    for v, f in parts:
        corners.append(v)
        faces.append(f + n)
        n += len(v)
    return np.concatenate(corners), np.concatenate(faces)


def _turn(angle: float) -> np.ndarray:
    return np.array([np.cos(2 * np.pi * angle), 0.0, np.sin(2 * np.pi * angle)])


def _tube(radius: Any, low: float, high: float, rows: int = 5, around: int = 20
          ) -> tuple[np.ndarray, np.ndarray]:
    """A wall about the y axis from ``low`` to ``high``, with its two ends closed."""
    side = _grid(lambda u, v: _turn(v) * radius(u) + [0, low + u * (high - low), 0],
                 rows, around, True)

    def end(y: float, r: float) -> tuple[np.ndarray, np.ndarray]:
        return _grid(lambda u, v: _turn(v if y > 0 else -v) * r * u + [0, y, 0],
                     2, around, True)
    return _join([side, end(low, radius(0.0)), end(high, radius(1.0))])


def _torus(big: float, small: float, share: float = 1.0, rows: int = 10, around: int = 8
           ) -> tuple[np.ndarray, np.ndarray]:
    """A ring in the x-y plane; ``share`` of a whole turn."""
    def point(u: float, v: float) -> np.ndarray:
        a, b = 2 * np.pi * share * (u - 0.5), 2 * np.pi * v
        out = np.array([np.cos(a), np.sin(a), 0.0])
        return out * (big + small * np.cos(b)) + np.array([0, 0, small * np.sin(b)])
    return _grid(point, rows + 1, around, True)


def mesh(kind: str) -> tuple[np.ndarray, np.ndarray]:
    if kind == "ball":
        return _grid(lambda u, v: _turn(v) * np.sin(np.pi * u) + [0, -np.cos(np.pi * u), 0],
                     11, 20, True)
    if kind == "can":
        return _tube(lambda u: 0.6, -0.8, 0.8)
    if kind == "cone":
        return _tube(lambda u: 0.75 * (1 - u) + 0.02, -0.7, 0.8)
    if kind == "box":
        return _tube(lambda u: 0.85, -0.6, 0.6, rows=4, around=4)
    if kind == "ring":
        return _torus(0.62, 0.25, rows=20)
    if kind == "mug":
        handle = _torus(0.34, 0.09, share=0.55)
        return _join([_tube(lambda u: 0.5, -0.65, 0.65), (handle[0] + [0.5, 0, 0], handle[1])])
    raise ValueError(f"no such kind of thing: {kind!r}")


KINDS = ("ball", "box", "can", "cone", "mug", "ring")


# ----- things, walls, scenes ------------------------------------------------------------------
@dataclass
class Thing:
    name: str                                   # its own, never shown to a learner
    kind: str
    colours: tuple[str, str] = ("red", "white")
    pattern: str = "plain"                      # plain, stripes, halves, dots
    size: float = 1.0
    mark: tuple[float, float, float] | None = None      # where on it (a direction), if any
    mark_from: int = 0                          # the pictures in which the mark is on
    mark_to: int = 10 ** 9
    at: tuple[float, float, float] = (0.0, 0.0, 6.0)    # where it starts
    going: tuple[float, float, float] = (0.0, 0.0, 0.0)  # how far it goes a picture
    sway: tuple[float, float, float] = (0.0, 0.0, 0.0)   # and how far it sways
    sway_every: float = 40.0
    tumble: tuple[float, float] = (0.01, 0.004)  # turns a picture about y, then about x
    facing: tuple[float, float] = (0.0, 0.0)
    appears: int = 0                            # the pictures in which it is there
    leaves: int = 10 ** 9


@dataclass
class Wall:
    box: tuple[float, float, float, float]      # x1, y1, x2, y2 in the world, at its depth
    depth: float = 4.0
    colour: str = "grey"


@dataclass
class Scene:
    things: list[Thing]
    walls: list[Wall] = field(default_factory=list)
    pictures: int = 60
    ground: str = "brown"
    drift: tuple[float, float] = (0.0, 0.0)     # the camera's own movement a picture, in x, y
    seed: int = 0


def _rotation(about_y: float, about_x: float) -> np.ndarray:
    a, b = 2 * np.pi * about_y, 2 * np.pi * about_x
    ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return ry @ rx


def _paint(thing: Thing, middles: np.ndarray, t: int) -> np.ndarray:
    """The colour of each face, from where it is on the thing."""
    one, two = (np.array(COLOURS[c], dtype=float) for c in thing.colours)
    if thing.pattern == "stripes":
        first = np.floor(middles[:, 1] * 4) % 2 == 0
    elif thing.pattern == "halves":
        first = middles[:, 0] > 0
    elif thing.pattern == "dots":
        first = (np.floor(middles[:, 0] * 3) + np.floor(middles[:, 1] * 3)
                 + np.floor(middles[:, 2] * 3)) % 2 == 0
    else:
        first = np.ones(len(middles), dtype=bool)
    colours = np.where(first[:, None], one, two)
    if thing.mark is not None and thing.mark_from <= t < thing.mark_to:
        to = np.array(thing.mark) / np.linalg.norm(thing.mark)
        away = middles / np.maximum(np.linalg.norm(middles, axis=1, keepdims=True), 1e-9)
        towards = away @ to                         # the faces nearest that way: a patch
        colours[towards >= np.quantile(towards, 0.93)] = COLOURS["red"]
    return colours


def _place(thing: Thing, t: int, camera: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Its corners in the camera's space at picture ``t``, and its turning."""
    turn = _rotation(thing.facing[0] + thing.tumble[0] * t, thing.facing[1] + thing.tumble[1] * t)
    where = (np.array(thing.at) + np.array(thing.going) * t
             + np.array(thing.sway) * np.sin(2 * np.pi * t / thing.sway_every))
    return (MESHES[thing.kind][0] * thing.size) @ turn.T + where - camera, turn


MESHES = {kind: mesh(kind) for kind in KINDS}


def _project(points: np.ndarray) -> np.ndarray:
    z = np.maximum(points[:, 2:3], 1e-3)
    return points[:, :2] / z * FOCAL + np.array(SIZE) / 2


def picture(world: Scene, t: int) -> tuple[np.ndarray, list[dict[str, Any]]]:
    """Picture ``t`` of the scene (BGR) and its truth."""
    import cv2

    rng = np.random.default_rng(world.seed)
    w, h = SIZE
    shade = np.linspace(0.75, 1.1, h)[:, None, None]
    image = (np.array(COLOURS[world.ground], dtype=float) * shade * np.ones((h, w, 1)))
    image += rng.normal(0, 6, size=(h // 8, w // 8, 3)).repeat(8, axis=0).repeat(8, axis=1)[:h, :w]
    image = np.clip(image, 0, 255).astype(np.uint8)
    owner = np.zeros((h, w), dtype=np.uint8)            # which thing each pixel shows
    camera = np.array([world.drift[0] * t, world.drift[1] * t, 0.0])
    patches: list[tuple[float, np.ndarray, tuple[int, int, int], int]] = []
    alone: dict[int, np.ndarray] = {}
    for k, thing in enumerate(world.things, start=1):
        if not thing.appears <= t < thing.leaves:
            continue
        corners, turn = _place(thing, t, camera)
        if corners[:, 2].min() < 0.5:
            continue
        faces = MESHES[thing.kind][1]
        tri = corners[faces]
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
        facing = (normal * tri.mean(axis=1)).sum(axis=1) < 0
        light = 0.45 + 0.55 * np.clip(normal @ -LIGHT, 0, 1)
        colours = _paint(thing, MESHES[thing.kind][0][faces].mean(axis=1), t) * light[:, None]
        flat = _project(corners)[faces]
        mask = np.zeros((h, w), dtype=np.uint8)
        for i in np.flatnonzero(facing):
            poly = np.round(flat[i]).astype(np.int32)
            patches.append((float(tri[i, :, 2].mean()), poly,
                            tuple(int(c) for c in np.clip(colours[i], 0, 255)), k))
            cv2.fillConvexPoly(mask, poly, 1)
        alone[k] = mask
    for wall in world.walls:
        x1, y1, x2, y2 = wall.box
        quad = _project(np.array([[x1, y1, wall.depth], [x2, y1, wall.depth],
                                  [x2, y2, wall.depth], [x1, y2, wall.depth]]) - camera)
        patches.append((wall.depth, np.round(quad).astype(np.int32), COLOURS[wall.colour], 0))
    for _, poly, colour, k in sorted(patches, key=lambda p: -p[0]):      # far first
        cv2.fillConvexPoly(image, poly, colour)
        cv2.fillConvexPoly(owner, poly, k)
    truth = []
    for k, thing in enumerate(world.things, start=1):
        if k not in alone:
            continue
        whole = int(alone[k].sum())
        ys, xs = np.nonzero(owner == k)
        seen = len(xs) / whole if whole else 0.0
        truth.append({"name": thing.name, "kind": thing.kind, "seen": round(seen, 3),
                      "box": None if len(xs) < 20 else
                      [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                      "marked": thing.mark is not None and thing.mark_from <= t < thing.mark_to})
    return image, truth


def stream(world: Scene) -> Iterator[tuple[np.ndarray, list[dict[str, Any]]]]:
    for t in range(world.pictures):
        yield picture(world, t)


# ----- scenes ------------------------------------------------------------------------------------
def _look(rng: np.random.Generator) -> dict[str, Any]:
    names = sorted(set(COLOURS) - {"brown", "grey"})
    one, two = rng.choice(names, size=2, replace=False)
    return {"colours": (str(one), str(two)),
            "pattern": str(rng.choice(["plain", "stripes", "halves", "dots"]))}


def scene(name: str, seed: int = 0) -> Scene:
    """A scene by name. ``turning``: one thing turns in the middle. ``parade``: six things
    cross one after another. ``hide``: a thing passes behind a wall. ``twins``: two things
    of one look, one with a mark, apart and then side by side. ``red_nose``: one thing whose
    mark comes and goes. ``swap``: two things alike go behind a wall and come out, perhaps
    changed over. ``crowd``: five things moving at once, the camera drifting."""
    rng = np.random.default_rng(seed)
    kind = str(rng.choice(KINDS))
    if name == "turning":
        return Scene([Thing("a", kind, **_look(rng), at=(0, 0, 4.5), tumble=(0.02, 0.006),
                            sway=(0.3, 0.15, 0.4))], seed=seed)
    if name == "parade":
        things = [Thing(f"t{i}", str(rng.choice(KINDS)), **_look(rng), at=(-5.5, 0, 6),
                        going=(0.22, 0, 0), appears=i * 50, leaves=i * 50 + 50,
                        tumble=(0.012, 0.005)) for i in range(6)]
        for i, thing in enumerate(things):
            thing.at = (-5.5 - 0.22 * i * 50, 0.0, 6.0)
        return Scene(things, pictures=300, seed=seed)
    if name == "hide":
        return Scene([Thing("a", kind, **_look(rng), at=(-4.5, 0.2, 7), going=(0.15, 0, 0))],
                     [Wall((-0.9, -3, 0.9, 3), depth=5.0)], pictures=60, seed=seed)
    if name == "twins":
        look = _look(rng)
        return Scene([Thing("plain", kind, **look, at=(-1.6, 0, 5.5), sway=(0.2, 0.1, 0),
                            leaves=40),
                      Thing("marked", kind, **look, mark=(1, 0.2, -0.6), at=(1.6, 0, 5.5),
                            sway=(0.2, 0.1, 0), sway_every=31, appears=40, leaves=80),
                      Thing("plain", kind, **look, at=(-1.6, 0, 5.5), sway=(0.2, 0.1, 0),
                            appears=80),
                      Thing("marked", kind, **look, mark=(1, 0.2, -0.6), at=(1.6, 0, 5.5),
                            sway=(0.2, 0.1, 0), sway_every=31, appears=80)],
                     pictures=120, seed=seed)
    if name == "red_nose":
        return Scene([Thing("a", kind, **_look(rng), mark=(0.2, 0.1, -1), mark_from=30,
                            mark_to=60, at=(0, 0, 4.5), tumble=(0.004, 0.002),
                            sway=(0.25, 0.1, 0.2))], pictures=90, seed=seed)
    if name == "swap":
        look, cross = _look(rng), bool(rng.integers(2))
        up, down = (0.012, -0.012) if cross else (0.0, 0.0)
        return Scene([Thing("upper", kind, **look, at=(-4.2, -0.7, 7), going=(0.14, up, 0)),
                      Thing("lower", kind, **look, at=(-4.2, 0.7, 7), going=(0.14, down, 0))],
                     [Wall((-1.0, -3, 1.0, 3), depth=5.0)], pictures=60, seed=seed)
    if name == "crowd":
        things = [Thing(f"t{i}", str(rng.choice(KINDS)), **_look(rng),
                        at=(float(rng.uniform(-3, 3)), float(rng.uniform(-1.2, 1.2)),
                            float(rng.uniform(6, 9))),
                        going=(float(rng.uniform(-0.04, 0.04)), 0.0, 0.0),
                        sway=(float(rng.uniform(0.3, 1.2)), float(rng.uniform(0, 0.4)), 0.0),
                        sway_every=float(rng.uniform(30, 70)), size=float(rng.uniform(0.7, 1.1)))
                  for i in range(5)]
        return Scene(things, pictures=120, drift=(0.01, 0.0), seed=seed)
    raise ValueError(f"no such scene: {name!r}")


SCENES = ("turning", "parade", "hide", "twins", "red_nose", "swap", "crowd")

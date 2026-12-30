"""The shared perception suite, version 1, as it was first run (2026-12-29), for any system.

Kept as it was: the same stimuli, draws and scoring, so that its first results
(``results/legacy_v1``) can be had again. What is wrong with it is known and written down in
``docs/BENCHMARKS.md``: its two systems were compared at different bars, its child panel gives
the answer images away, and its one film has nobody but the one face in it. Newer tests here
mend those; this one is not to be changed, only kept running.

First written as one script that knew its two engines by name; here they are any
``vcb.core.System``.
"""

import csv
import hashlib
import io
import re
import zipfile
from collections import defaultdict

import numpy as np

from vcb.core import Stimulus


def unit(x):
    return x / max(np.linalg.norm(x), 1e-12)


class Memory:
    """One unlabelled stay per call. A probe keeps nothing."""

    def __init__(self, system, d, bar=None):
        self.system, self.d, self.bar = system, d, bar
        system.reset(0, dim=d, bar=bar)

    def snapshot(self):
        return self.system.snapshot()

    def restore(self, saved):
        self.system.reset(0, dim=self.d, bar=self.bar)
        self.system.restore(saved)
        return self

    def stay(self, x, probe=False):
        return self.system.observe(Stimulus("vector", unit(x), learn=not probe)).token


def memory(system, seed, bar=None):
    rng = np.random.default_rng(seed)
    vectors = [unit(x) for x in rng.normal(size=(18, 24))]
    a, b, foil = vectors[:3]
    b = unit(a + (0.8 if seed % 2 else 2.0) * b)
    m = Memory(system, len(a), bar)
    first, second = m.stay(a), m.stay(b)

    def paired():
        return (
            first is not None
            and second is not None
            and first != second
            and m.stay(a, True) == first
            and m.stay(b, True) == second
        )

    def known(x):
        return first is not None and m.stay(x, True) == first

    changed = unit(a + 0.45 * foil)
    result = dict(
        distinct=paired(),
        changed=known(changed),
        false_far=m.stay(foil, True) in {first, second} - {None},
        false_near=m.stay(unit(a + 0.65 * foil), True) in {first, second} - {None},
    )
    for x in vectors[3:]:
        m.stay(x)
    m = m.restore(m.snapshot())
    result["delayed_pair"] = paired()
    # Require the original two addresses. Never give credit for two missing IDs.
    for n in range(5):
        if paired():
            result["recovery_rounds"] = n
            break
        if n < 4:
            m.stay(a)
            m.stay(b)
    else:
        result["recovery_rounds"] = None
    return result


class Motion:
    """A small one-to-one constant-velocity control, for a system with no following."""

    def __init__(self):
        self.tracks = {}
        self.next_id = self.time = 0

    def step(self, boxes):
        self.time += 1
        active = {i: t for i, t in self.tracks.items() if self.time - t[2] <= 16}
        loc = [np.array(b[:2], float) for b in boxes]
        pairs = sorted(
            (np.linalg.norm(p + v * (self.time - t) - x), i, j)
            for i, (p, v, t) in active.items()
            for j, x in enumerate(loc)
        )
        taken = set()
        ids = {}
        for dist, i, j in pairs:
            if dist <= 8 and i not in taken and j not in ids:
                ids[j] = i
                taken.add(i)
        for j, x in enumerate(loc):
            if j not in ids:
                ids[j] = self.next_id
                self.next_id += 1
            i = ids[j]
            p, _, t = active.get(i, (x, None, self.time - 1))
            active[i] = (x, (x - p) / (self.time - t), self.time)
        self.tracks = active
        return [ids[j] for j in range(len(loc))]


def tracker(system, control):
    """The system's own following, or the constant-velocity control if it has none."""
    if control or "tracking" not in system.capabilities:
        return Motion().step
    system.reset(0)
    return lambda boxes: system.observe(Stimulus("boxes", boxes)).extra["tracks"]


def follow(system, seed, count, gap, control=False):
    """Cue one track. Shuffle detections. Two opposed trajectories cross in x."""
    rng = np.random.default_rng(seed)
    step = tracker(system, control)
    cue = int(rng.integers(count))
    initial = None
    for t in range(32):
        boxes = []
        for i in range(count):
            if i == cue and 9 <= t < 9 + gap:
                continue
            x = 4 + 2 * t if i % 2 == 0 else 68 - 2 * t
            y = 6 + 26 * (i // 2) + 4 * (i % 2)
            boxes.append((i, (x, y, x + 12, y + 12)))
        rng.shuffle(boxes)
        ids = step([b for _, b in boxes])
        result = dict(zip([i for i, _ in boxes], ids, strict=True))
        if t == 0:
            initial = result[cue]
    return result[cue] == initial


def contour(system, archive, bar):
    """Matched-choice subset, child-mean accuracy. Never emit participant records."""
    import cv2

    if (
        hashlib.sha256(archive.read_bytes()).hexdigest()
        != "4b45dfb45725e1d9dd3e299e10501820943ad095da979c1aa3944261e1b9ef48"
    ):
        raise ValueError("expected the original Zenodo v1 archive")
    root = "kid_object_recognition-data_stimuli_code/"
    conditions = ["complete", "perturbed", "deleted"]
    with zipfile.ZipFile(archive) as z:

        def read(name):
            return csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig")))

        features = {}
        for name in z.namelist():
            match = re.search(r"/stim/test/(\w+)/OBJ \((\d+)\).*png$", name)
            if match and name.startswith(root):
                im = cv2.imdecode(np.frombuffer(z.read(name), np.uint8), 0)
                grid = cv2.resize(im, (8, 8), interpolation=cv2.INTER_AREA).astype(float)
                features[match[1], int(match[2])] = unit((grid - grid.mean()).ravel())
        labels = {}
        people = []
        for p in read(root + "data/sub_info.csv"):
            if p["exclude"] == "1":
                continue
            cond = conditions[int(p["cond"]) - 1]
            files = [
                x
                for x in z.namelist()
                if x.startswith(root + "data/" + cond + "/" + p["sub"] + "_") and x.endswith(".csv")
            ]
            if len(files) != 1:
                continue  # exclude ambiguous or absent trial files
            trials = []
            for r in read(files[0]):
                if r.get("pracTrials.ran") == "1" or not r.get("resp.corr") or not r.get("objNum"):
                    continue
                index = int(r["objNum"])
                if labels.setdefault(r["objLabel"], index) != index:
                    raise ValueError("ambiguous label")
                trials.append((index, r["objDistract"], int(r["resp.corr"])))
            people.append((cond, p["age_group"], trials))

    def forced(i, j, cond):
        # Both complete reference images are shown, in both orders. No verbal input.
        key = (cond, i, j)
        if key not in cache:
            answers = []
            for order in [(i, j), (j, i)]:
                m = Memory(system, 64, bar)
                ids = {k: m.stay(features["complete", k]) for k in order}
                guess = m.stay(features[cond, i], True)
                if None in ids.values() or ids[i] == ids[j] or guess not in ids.values():
                    answers.append(0.5)
                else:
                    answers.append(float(guess == ids[i]))
            cache[key] = np.mean(answers)
        return cache[key]

    cache = {}
    groups = defaultdict(list)
    for cond, age, trials in people:
        pairs = [
            (correct, forced(i, labels[d], cond))
            for i, d, correct in trials
            if d in labels and labels[d] != i
        ]
        if pairs:
            groups[cond, age].append((len(pairs), *np.mean(pairs, axis=0)))
    return {
        f"{cond}_{age}": dict(
            children=len(rows),
            choices=sum(x[0] for x in rows),
            child=round(float(np.mean([x[1] for x in rows])), 4),
            model=round(float(np.mean([x[2] for x in rows])), 4),
        )
        for (cond, age), rows in sorted(groups.items())
    }


def video(system, folder, bar):
    """OTB faceocc2: GT crops isolate visual memory. No identity labels in the stream."""
    import cv2

    clip, gt = folder / "faceocc2.webm", folder / "gt.txt"
    for f, digest in [
        (clip, "5ffedeca4fb3acfd65e6f6aa71f016f748628727be1e24914fde2198b42089c5"),
        (gt, "7d7b2dc7251e20fbb2fedfc36356ffbc7146ce59f49c21dfe251b8714b87ab88"),
    ]:
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f"wrong input: {f.name}")
    boxes = np.loadtxt(gt, delimiter=",", dtype=int)
    cap = cv2.VideoCapture(str(clip))
    step = tracker(system, False)
    bank = Memory(system, 64, bar)
    matches = []
    switches = 0
    prior = None
    try:
        for t, (x, y, w, h) in enumerate(boxes):
            ok, image = cap.read()
            if not ok:
                raise ValueError(f"decode stopped at {t}")
            track = step([(x, y, x + w, y + h)])[0]
            switches += int(prior is not None and track != prior)
            prior = track
            if t % 20:
                continue
            patch = cv2.cvtColor(image[y : y + h, x : x + w], cv2.COLOR_BGR2GRAY)
            grid = cv2.resize(patch, (8, 8), interpolation=cv2.INTER_AREA).astype(float)
            vector = unit((grid - grid.mean()).ravel())
            if t == 0:
                home = bank.stay(vector)
            else:
                matches.append(int(home is not None and bank.stay(vector, True) == home))
    finally:
        cap.release()
    return dict(frames=len(boxes), switches=switches, returns=matches)


def savings(system, seed, bar):
    """Count exposures to a stable response before/after interference; probe never teaches."""
    rng = np.random.default_rng(seed + 1000)
    a, other = [unit(x) for x in rng.normal(size=(2, 24))]
    test = unit(a + 0.4 * other)
    m = Memory(system, 24, bar)
    training = [unit(a + noise * other) for noise in (-0.7, -0.35, 0, 0.2, 0.35)]

    def learn(previous=None):
        for t, x in enumerate(training, 1):
            token = m.stay(x)
            if token is not None and m.stay(test, True) == token:
                return t, token, token == previous
        return None, None, False

    t, old, _ = learn()
    if t is None:
        return dict(first=None)
    for _ in range(8):
        m.stay(unit(a + 0.85 * rng.normal() * other + 0.16 * rng.normal(size=24)))
    m = m.restore(m.snapshot())
    if m.stay(test, True) == old:
        return dict(first=t, relearn=0, original=True)
    n, _, same = learn(old)
    return dict(first=t, relearn=n, original=same)


def change(system, seed, n, bar):
    """Old/new recognition control, with a one-coordinate change and a distant lure."""
    rng = np.random.default_rng(2000 + seed)
    inputs = [unit(x) for x in rng.normal(size=(n + 1, 24))]
    m = Memory(system, 24, bar)
    ids = {m.stay(x) for x in inputs[:n]} - {None}
    old = inputs[seed % n]
    altered = old.copy()
    altered[0] += 0.8
    return [int(m.stay(x, True) in ids) for x in (old, altered, inputs[-1])]


def suite(system, seeds=12, bar=None):
    if bar is not None and not 0 <= bar <= 1:
        raise ValueError("bar outside [0,1]")
    if seeds < 1:
        raise ValueError("positive seed count required")
    rows = [memory(system, i, bar) for i in range(seeds)]
    return dict(
        engine=system.name,
        bar=bar,
        seeds=seeds,
        version=1,
        savings=[savings(system, i, bar) for i in range(seeds)],
        old_responses={
            str(n): np.sum([change(system, i, n, bar) for i in range(seeds)], axis=0).tolist()
            for n in (1, 2, 4, 8)
        },
        memory={k: sum(bool(r[k]) for r in rows) for k in rows[0] if k != "recovery_rounds"},
        recovery=[r["recovery_rounds"] for r in rows],
        motion={
            name: {
                f"{n}x{gap}": sum(follow(system, i, n, gap, control) for i in range(seeds))
                for n in (1, 2, 4)
                for gap in (0, 4, 12, 18)
            }
            for name, control in (
                [("control", True), ("tracker", False)]
                if "tracking" in system.capabilities
                else [("control", True)]
            )
        },
    )

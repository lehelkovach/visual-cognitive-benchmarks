"""The command line: ``vcb list``, ``run``, ``compare``, ``sweep``, ``datasets``, ``human``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from vcb import __version__, datasets, identity, identity2, legacy_v1, results
from vcb.baselines import BASELINES
from vcb.core import load_system

BENCHMARKS = {
    "identity": "identity under change, on vectors: 24 kinds of trial and a block that cannot "
                "be told (memory and deciding)",
    "identity2": "identity under change, version 2: likeness and change drawn from ranges, so "
                 "that no bar can be lucky; says about how much can be got right at all",
    "identity-films": "the same as films: for systems that see, and for people (vcb human)",
    "legacy": "the shared perception suite as first run on 2026-12-29, unchanged",
}


def gaps(rows: list[dict[str, Any]], systems: list[str], reference: str) -> str:
    """How far each system falls short of the reference on each kind of trial, the widest
    gap first: where the most is left to be won."""
    right = {(r["system"], r["condition"]): r["value"] for r in rows
             if r["metric"] == "right" and r["condition"]}
    others = [s for s in systems if s != reference]
    kinds = sorted({c for s, c in right if s == reference},
                   key=lambda c: (-max(right[reference, c] - right.get((s, c), 0.0)
                                       for s in others), c))
    widths = [max(6, len(s)) for s in others]
    lines = [f"\nshort of {reference}, by kind of trial, the widest gap first",
             " " * 58 + "  ".join(f"{s:>{w}}" for s, w in zip(others, widths, strict=True))]
    for c in kinds:
        short = [right[reference, c] - right.get((s, c), 0.0) for s in others]
        if max(short) <= 0:
            break
        lines.append(f"  {c:56}" + "  ".join(f"{v:>{w}.2f}" for v, w in
                                              zip(short, widths, strict=True)))
    return "\n".join(lines)


def table(rows: list[dict[str, Any]], systems: list[str]) -> str:
    """Systems side by side, the hardest kind of trial first."""
    def value(system: str, metric: str, condition: str | None) -> float | None:
        return next((r["value"] for r in rows if r["system"] == system
                     and r["metric"] == metric and r["condition"] == condition), None)

    def cells(metric: str, condition: str | None) -> str:
        return "  ".join(f"{'-' if (v := value(s, metric, condition)) is None else f'{v:.2f}':>{w}}"
                         for s, w in zip(systems, widths, strict=True))

    widths = [max(6, len(s)) for s in systems]
    head = " " * 58 + "  ".join(f"{s:>{w}}" for s, w in zip(systems, widths, strict=True))
    lines = [head]
    overall = []
    for r in rows:
        if r["condition"] is None and r["metric"] not in overall:
            overall.append(r["metric"])
    lines += [f"{m[:56]:58}{cells(m, None)}" for m in overall]
    real = [s for s in systems if not s.startswith("always")] or systems
    kinds = sorted({r["condition"] for r in rows if r["condition"] and r["metric"] == "right"},
                   key=lambda c: (sum((value(s, "right", c) or 0.0) for s in real), c))
    lines.append("")
    lines.append("right, by kind of trial, the hardest first")
    lines += [f"  {c[:54]:56}{cells('right', c)}" for c in kinds]
    lines.append("")
    lines += [f"  cannot be told: {m[:38]:40}{cells(m, 'cannot be told')}"
              for m in ("said it could not tell", "said same")]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="vcb", description=__doc__)
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("list").add_argument("what", choices=("systems", "benchmarks", "datasets"))
    run = sub.add_parser("run")
    run.add_argument("benchmark", choices=tuple(BENCHMARKS))
    run.add_argument("--system", required=True, help="a baseline, or module:attribute")
    run.add_argument("--seeds", type=int)
    run.add_argument("--first-seed", type=int, default=0)
    run.add_argument("--told", choices=("boxes", "tracks"),
                     help="films: also tell the system where things are, or which is which "
                          "while each stays in view")
    run.add_argument("--bar", type=float, help="legacy: the system's own bar")
    run.add_argument("--child-zip", type=Path)
    run.add_argument("--video-dir", type=Path)
    run.add_argument("--out", help="write the rows here (.jsonl)")
    compare = sub.add_parser("compare")
    compare.add_argument("--systems", required=True, help="comma-separated")
    compare.add_argument("--test", type=int, choices=(1, 2), default=1,
                         help="which version of identity under change")
    compare.add_argument("--seeds", type=int, default=100)
    compare.add_argument("--first-seed", type=int, default=0,
                         help="report on seeds nothing was chosen on")
    compare.add_argument("--reference", help="one of the systems: show how far the others "
                                               "fall short of it, the widest gap first")
    compare.add_argument("--out")
    sweep = sub.add_parser("sweep", help="identity under change at one bar after another")
    sweep.add_argument("--systems", required=True, help="comma-separated")
    sweep.add_argument("--test", type=int, choices=(1, 2), default=1)
    sweep.add_argument("--bars", default="0.3,0.4,0.5,0.6,0.7,0.8,0.9")
    sweep.add_argument("--seeds", type=int, default=100)
    sweep.add_argument("--first-seed", type=int, default=0)
    sweep.add_argument("--out")
    data = sub.add_parser("datasets")
    data.add_argument("action", choices=("status", "fetch", "verify"))
    data.add_argument("name", nargs="?")
    human = sub.add_parser("human")
    human.add_argument("action", choices=("make", "score"))
    human.add_argument("folder", help="make: where the films and sheet go; score: where they "
                                      "are, or a file of answers (trial, answer, sure)")
    human.add_argument("--seeds", type=int, default=1, help="26 films a seed")
    human.add_argument("--who", default="a person")
    args = ap.parse_args(argv)

    if args.command == "list":
        if args.what == "systems":
            print("\n".join(BASELINES) + "\n(or module:attribute for an adapter)")
        elif args.what == "benchmarks":
            print("\n".join(f"{k:16} {v}" for k, v in BENCHMARKS.items()))
        else:
            print("\n".join(f"{k:24} {v['status']}" for k, v in datasets.registry().items()))
    elif args.command == "run":
        system = load_system(args.system)
        if args.benchmark == "legacy":
            got = legacy_v1.suite(system, args.seeds or 12, args.bar)
            if args.video_dir:
                got["faceocc2"] = legacy_v1.video(system, args.video_dir, args.bar)
            if args.child_zip:
                got["contours"] = legacy_v1.contour(system, args.child_zip, args.bar)
            print(json.dumps(got, indent=2, sort_keys=True))
            return 0
        if args.benchmark in ("identity", "identity2"):
            test = identity if args.benchmark == "identity" else identity2
            rows = test.score(system.name, test.run(system, args.seeds or 100, args.first_seed))
        else:
            from vcb import films
            rows = identity.score(
                system.name, films.run(system, args.seeds or 1, args.first_seed, args.told),
                "pixels", told=(f"true {args.told}",) if args.told else ())
        print(table(rows, [system.name]))
        if args.out:
            results.write(args.out, rows)
    elif args.command == "compare":
        rows, names = [], []
        for spec in args.systems.split(","):
            system = load_system(spec)
            name = spec if spec.split(":")[0] in BASELINES else system.name
            names.append(name)
            test = identity if args.test == 1 else identity2
            rows += test.score(name, test.run(system, args.seeds, args.first_seed))
        print(table(rows, names))
        if args.reference:
            if args.reference not in names:
                ap.error(f"--reference must be one of {', '.join(names)}")
            print(gaps(rows, names, args.reference))
        if args.out:
            results.write(args.out, rows)
    elif args.command == "sweep":
        rows = []
        short = {"right": "right", "different taken for the same (false merge)": "merged",
                 "same taken for different (false split)": "split",
                 "said it could not tell": "unsure"}
        for spec in args.systems.split(","):
            system = load_system(spec)
            name = spec if spec.split(":")[0] in BASELINES else system.name
            print(f"\n{name}\n   bar  " + "  ".join(f"{s:>6}" for s in short.values()))
            for bar in (float(b) for b in args.bars.split(",")):
                test = identity if args.test == 1 else identity2
                got = test.score(name, test.run(system, args.seeds, args.first_seed, bar))
                at = [{**r, "bar": bar} for r in got if r["condition"] is None]
                rows += at
                print(f"  {bar:.2f}  " + "  ".join(
                    f"{next(r['value'] for r in at if r['metric'] == m):6.2f}" for m in short))
        if args.out:
            results.write(args.out, rows)
    elif args.command == "datasets":
        if args.action == "fetch":
            if not args.name:
                ap.error("which dataset?")
            print(datasets.fetch(args.name))
        rows = datasets.status(args.name)
        print("\n".join(f"{r['dataset']:24} {str(r['file']):16} {r['state']}" for r in rows))
        return int(args.action == "verify" and any(r["state"] == "wrong" for r in rows))
    elif args.command == "human":
        from vcb import films
        folder = Path(args.folder)
        if args.action == "make":
            films.make_sheet(folder, args.seeds)
            print(f"{folder}: watch each film once, fill in sheet.csv, then: vcb human score "
                  f"{folder}")
        elif folder.is_file():                   # answers copied from the test page
            rows = identity.score(args.who, films.read_sheet(folder, args.seeds), "person")
            print(table(rows, [args.who]))
            results.write(folder.with_suffix(".scored.jsonl"), rows)
        else:
            got = films.read_sheet(folder / "sheet.csv", folder / "key.json")
            rows = identity.score(args.who, got, "person")
            print(table(rows, [args.who]))
            results.write(folder / "scored.jsonl", rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())

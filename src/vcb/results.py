"""One shape for every result: a line of JSON a measurement (``vcb.results.v1``)."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

SCHEMA = "vcb.results.v1"


def revision() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                             cwd=Path(__file__).parent, check=False)
        return out.stdout.strip() or None
    except OSError:
        return None


def row(benchmark: str, version: int, system: str, metric: str, value: float | None, *,
        mode: str, condition: str | None = None, n: int | None = None,
        interval: tuple[float, float] | None = None, told: tuple[str, ...] = (),
        **extra: Any) -> dict[str, Any]:
    """``mode`` is what the system was given (vector, boxes, picture); ``told`` names any
    help beyond that (true boxes, true tracks): a system given true boxes is not to be
    credited with finding things."""
    return {"schema": SCHEMA, "benchmark": benchmark, "version": version, "system": system,
            "mode": mode, "told": list(told), "condition": condition, "metric": metric,
            "value": None if value is None or value != value else round(float(value), 4),
            "interval": None if interval is None else [round(float(v), 4) for v in interval],
            "n": n, **extra}


def write(path: str | Path, rows: list[dict[str, Any]], **stamp: Any) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = {"vcb_revision": revision(), **stamp}
    with path.open("w", encoding="utf-8") as f:
        f.writelines(json.dumps({**r, **stamp}, allow_nan=False) + "\n" for r in rows)
    return path


def results_dir() -> Path:
    return Path(os.environ.get("VCB_RESULTS_DIR", "results"))

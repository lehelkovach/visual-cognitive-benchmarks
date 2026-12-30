"""Where data lives, what is there, and getting it again after a machine is lost.

Nothing downloaded is ever inside a repository. Four places, each named by a variable so
that the lasting ones can be put on storage that survives a reset:

    VCB_DATA_DIR      what was downloaded, as it came      (lasting; default ~/.vcb/data)
    VCB_MODEL_DIR     model weights                         (lasting; default ~/.vcb/models)
    VCB_CACHE_DIR     what was made from them, e.g. features (may be lost; ~/.cache/vcb)
    VCB_RESULTS_DIR   results of runs                        (default ./results)

A file is only ever used after its checksum has been checked.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any
from urllib.request import urlopen

REGISTRY = Path(__file__).parent / "data" / "registry.json"


def place(kind: str) -> Path:
    default = {"data": "~/.vcb/data", "model": "~/.vcb/models", "cache": "~/.cache/vcb",
               "results": "results"}[kind]
    return Path(os.environ.get(f"VCB_{kind.upper()}_DIR", default)).expanduser()


def registry() -> dict[str, dict[str, Any]]:
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def _sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def status(name: str | None = None) -> list[dict[str, Any]]:
    """For each file of each dataset: there or not, and whether it is the right one."""
    out = []
    for key, entry in registry().items():
        if name not in (None, key):
            continue
        for file, (_, checksum, size) in entry["files"].items():
            path = place("data") / key / file
            state = "missing" if not path.exists() else "ok" if _sum(path) == checksum else "wrong"
            out.append({"dataset": key, "file": file, "state": state, "bytes": size,
                        "path": str(path)})
        if not entry["files"]:
            out.append({"dataset": key, "file": None, "state": "not wired in", "bytes": None,
                        "path": None})
    return out


def fetch(name: str) -> Path:
    """Download a dataset's files (those not there already), checking each. A file that is
    there and is not the right one is an error, not something to write over."""
    entry = registry()[name]
    folder = place("data") / name
    folder.mkdir(parents=True, exist_ok=True)
    for file, (url, checksum, _) in entry["files"].items():
        path = folder / file
        if path.exists():
            if _sum(path) != checksum:
                raise ValueError(f"{path} is not the file expected; move it away first")
            continue
        with NamedTemporaryFile(dir=folder, delete=False) as tmp:
            temp = Path(tmp.name)
        try:
            with urlopen(url, timeout=120) as response, temp.open("wb") as out:
                while block := response.read(1 << 18):
                    out.write(block)
            if _sum(temp) != checksum:
                raise ValueError(f"{file}: what came is not the file expected")
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    return folder

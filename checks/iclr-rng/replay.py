# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy==2.6.0", "pymupdf==2.3", "scipy==1.18.1", "pypdf==7.4.2"]
# ///
"""Replay eight published figure checks. Inputs are data only, never imported."""

import argparse
import hashlib
import importlib
import json
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"


def verify_inputs(download):
    for entry in json.loads((HERE / "sources.json").read_text(encoding="utf-8")):
        dest = CACHE / entry["path"]
        if not dest.resolve().is_relative_to((CACHE / "inputs").resolve()):
            raise ValueError(entry["path"])
        if dest.is_file():
            data = dest.read_bytes()
        elif download:
            print("Downloading", entry["path"], flush=True)
            with urlopen(entry["source"], timeout=90) as stream:
                data = stream.read(entry["bytes"] + 1)
        else:
            raise FileNotFoundError(f"Missing {dest}. First run with --download.")
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"Input differs from the recorded version: {entry['path']}")
        if not dest.is_file():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing inputs (49 MB)")
    parser.add_argument("--candidates", action="store_true", help="Replay the original seed selection too")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without Python -O so checks remain enabled.")
    verify_inputs(args.download)
    results = CACHE / "results"
    results.mkdir(parents=True, exist_ok=True)
    if args.candidates:
        importlib.import_module("discover").main()
    for name in (
        "co2", "endpoints", "dataeff", "agentmath", "srft", "spectral", "tokencast",
        "steps_logs", "steps", "progressive", "crosscheck", "point_view",
    ):
        print("\n---", name, "---")
        importlib.import_module(name).run()
    print("\nReplayed all eight papers. Derived tables and points are in .cache/results/.")


if __name__ == "__main__":
    main()

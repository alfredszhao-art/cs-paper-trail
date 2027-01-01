"""Recount the published index offline, or opt into recomputing from the pinned sources."""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def recount():
    with (ROOT / "checks.csv").open(encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    stats = json.loads((ROOT / "counts.json").read_text())["counts"]
    if len(rows) != stats["sample"] or len({r["sample_index"] for r in rows}) != len(
        rows
    ):
        raise ValueError("Incomplete or repeated sample positions")
    kept = strict = 0
    for row in rows:
        allowed = int(row["contextlen"]) <= 2380 and int(row["conversationlen"]) <= 100
        doc = row["all_passages_exact"] == "1" and row["question_exact"] == "1"
        hit = allowed and doc and row["first_answer_as_prepared"] == "1"
        if int(allowed) != int(row["training_length_ok"]) or int(hit) != int(
            row["joint"]
        ):
            raise ValueError("Inconsistent row at sample index " + row["sample_index"])
        kept += hit
        strict += allowed and doc and row["first_answer_stripped"] == "1"
    if (kept, strict) != (stats["sample_cap_pass"], stats["sample_raw_pass"]):
        raise ValueError("Index disagrees with stored summary")
    print(
        f"Index only: {kept}/{len(rows)} ({kept / len(rows):.1%}) after length filters, "
        f"{strict} even without capitalizing the answer.",
        flush=True,
    )


def recompute():
    if sys.version_info < (3, 11) or not __debug__:
        raise SystemExit("Use Python 3.12 without -O for the full run.")
    for step in ("fetch.py", "compare.py", "crosscheck.py"):
        subprocess.run([sys.executable, str(ROOT / step)], check=True, cwd=ROOT)
    for name in ("checks.csv", "counts.json", "crosscheck.json"):
        expected = (ROOT / name).read_text(encoding="utf-8")
        actual = (ROOT / ".cache" / name).read_text(encoding="utf-8")
        if expected != actual:
            raise ValueError(
                f"Recomputed {name} differs. Compare .cache/{name} with {name}."
            )
    print("Recomputed from the pinned sources. All 543 rows and both summaries match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--full",
        action="store_true",
        help="Download ~650 MB if uncached and run both comparisons",
    )
    args = parser.parse_args()
    recount()
    if args.full:
        recompute()

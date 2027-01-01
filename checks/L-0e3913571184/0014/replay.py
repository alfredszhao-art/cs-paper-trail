# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.6.0", "pymupdf==2.3"]
# ///
"""Recheck ICML 2026 FLAME table 2 from the official and corrected PDFs. No model execution."""

import argparse
import csv
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pymupdf

OUT = Path(__file__).resolve().parent
args = argparse.ArgumentParser(description=__doc__)
args.add_argument("--cache", type=Path, default=OUT / ".cache")
args.add_argument(
    "--download",
    action="store_true",
    help="Fetch missing published PDFs and errata CSV (~18 MB)",
)
opt = args.parse_args()
D = opt.cache
sources = {
    "tmp/pdfs/table.pdf": (
        "https://raw.githubusercontent.com/mlresearch/v306/e9190533ddcfd8c7fa742a336cfe2b538e71f63a/assets/wang26iy/wang26iy.pdf",
        "e5083039644839d39b206daa483eefc3d66728c0074fec653158058cd4168542",
    ),
    "tmp/pdfs/corrected.pdf": (
        "https://raw.githubusercontent.com/phoenixnir/FLAME-Correction/0c6ef4e64cf38936652105e1cba04307b8270bfd/revised_paper.pdf",
        "df4e35e998e803dd955391db18d7fdfd1a72510daaa53fedc9a6b6396f987185",
    ),
    "corrected-values.csv": (
        "https://raw.githubusercontent.com/phoenixnir/FLAME-Correction/0c6ef4e64cf38936652105e1cba04307b8270bfd/corrected-values.csv",
        "35e4aa56f2355d8a3ada2049cbfef695b24f043dcd1cb4c018ed1f96f60beb28",
    ),
    "tmp/pdfs/v1.pdf": (
        "https://arxiv.org/pdf/2606.02178v1",
        "cf41b08f91877231d651d1779ffa81fc86198d07218367721134692894bce772",
    ),
    "tmp/pdfs/current.pdf": (
        "https://arxiv.org/pdf/2606.02178v3",
        "dd52aef5dcf7dc0e30bd0d5efdcfd86e93025eb0940285523d5d405f4d77ec2e",
    ),
}


def verify_input(item):
    relative, (url, digest) = item
    p = D / relative
    if not p.exists():
        if not opt.download:
            raise SystemExit(f"Missing {relative}. Run with --download first.")
        with urlopen(url, timeout=120) as r:
            raw = r.read(15000000)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise SystemExit(f"Source changed at {url}. Recheck the version first.")
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(raw)
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Version mismatch: {relative}")


with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(verify_input, sources.items()))

files = D / "tmp/pdfs"
datasets = [
    "MagicBrush",
    "SID",
    "CoCoGLIDE",
    "AutoSplice",
    "NanoBanana",
    "Qwen-Image",
    "Flux Kontext",
]
models = [
    "SAFIRE",
    "Mesorch",
    "TruFor",
    "AdaIFL",
    "SIDA",
    "FakeShield",
    "SparseViT",
    "FLAME",
    "FLAME-F",
]
targets = ["SAFIRE", "SparseViT"]


def table(name):
    src = files / (name + ".pdf")
    with pymupdf.open(src) as doc:
        text = (
            doc[6]
            .get_text()
            .split(
                "Table 2. Quantitative comparison of image-level forgery detection."
            )[1]
        )
        lines = text.splitlines()
        assert lines[2:10] == datasets + ["Average"], lines[:15]
        assert [v.strip("↑") for v in lines[10:26]] == ["ACC", "AP"] * 8
        out = {}
        for model in models:
            i = next(
                i
                for i, v in enumerate(lines)
                if v == model or v.startswith((model + " (ours)", model + "†"))
            )
            row = np.array(
                [round(float(v.strip("↑")) * 1000) for v in lines[i + 1 : i + 17]]
            )
            assert row.size == 16 and np.all((0 <= row) & (row <= 1000))
            out[model] = row.reshape(8, 2)
    return out


def replay():
    a = table("table")
    b = table("corrected")
    v1 = table("v1")
    v3 = table("current")
    assert all(np.array_equal(b[m], v3[m]) for m in models)

    def pair(t):
        return np.stack([t[m][:-1] for m in targets])

    def sim(seed):
        return np.rint(
            1000 * np.random.RandomState(seed).uniform(0.45, 0.65, (2, 7, 2))
        ).astype(int)

    # The public report fixed both the seed and the interval. Never fit them to the PDF.
    rnd = sim(42)
    old, new = pair(a), pair(b)
    csv_count = 0
    with (D / "corrected-values.csv").open(encoding="utf-8-sig") as f:
        for c in csv.DictReader(f):
            if c["Table"] != "2":
                continue
            ds = (datasets + ["Average"]).index(c["Dataset or average"])
            j = ["ACC", "AP"].index(c["Metric"])
            for t, title in ((a, "As published (PMLR)"), (b, "Corrected")):
                assert t[c["Method"]][ds, j] == round(float(c[title]) * 1000)
            csv_count += 1
    assert csv_count == 36

    def counts(t):
        return int((pair(t) == rnd).sum())

    def wins(t):
        return int((t["FLAME"][:-1] > pair(t)).sum())

    def beats(t):
        return int(
            (t["FLAME"][:-1] > np.stack([t[m][:-1] for m in models[:-2]]).max(0)).sum()
        )

    # Both tables define Average over the last five datasets, excluding MagicBrush and SID.
    def delta(t):
        return (t["FLAME"][2:7].mean(0) - t["SparseViT"][2:7].mean(0)).round(3).tolist()

    def rank(t):
        return sorted(models[:-2], key=lambda m: -t[m][2:7, 1].mean())

    stats = {
        "published": counts(a),
        "v1": counts(v1),
        "corrected": counts(b),
        "v3": counts(v3),
        "control_41": int((old == sim(41)).sum()),
        "control_43": int((old == sim(43)).sum()),
        "n_changed": int((old != new).sum()),
        "csv_cells": csv_count,
        "FLAME_wins": [wins(a), wins(b)],
        "FLAME_leads_all": [beats(a), beats(b)],
        "flame_max_change": int(abs(a["FLAME"][:-1] - b["FLAME"][:-1]).max()),
        "gap_thousandths": [delta(a), delta(b)],
        "ap_order": [rank(a), rank(b)],
        "mean_over_5": {
            m: [t[m][2:7].mean(0).tolist() for t in (a, b)] for m in models
        },
    }
    assert all(np.array_equal(a[m], v1[m]) for m in models)
    for m in models:
        assert np.array_equal(a[m][:7], b[m][:7]) == (m not in targets)
    with (OUT / "averages.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["model", "metric", "printed_original", "recomputed_original",
                         "printed_corrected", "recomputed_corrected"])
        for m in targets + ["FLAME", "FLAME-F"]:
            for j, metric in enumerate(["ACC", "AP"]):
                row = [m, metric]
                for t in (a, b):
                    printed = t[m][7, j] / 1000
                    actual = t[m][2:7, j].mean() / 1000
                    row.extend([f"{printed:.3f}", f"{actual:.4f}"])
                writer.writerow(row)
    return stats, old, new, rnd


if __name__ == "__main__":
    stats, old, new, rnd = replay()
    print(json.dumps(stats, ensure_ascii=False))
    (OUT / "audit.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n"
    )
    with (OUT / "comparison.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["model", "dataset", "metric", "published", "seed42", "corrected"]
        )
        for i, m in enumerate(targets):
            for j, ds in enumerate(datasets):
                for k, metric in enumerate(["ACC", "AP"]):
                    writer.writerow(
                        [m, ds, metric]
                        + [f"{a[i, j, k] / 1000:.3f}" for a in (old, rnd, new)]
                    )

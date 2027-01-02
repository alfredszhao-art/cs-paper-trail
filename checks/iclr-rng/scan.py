"""Read vector geometry only. Page numbers are 1-based, path ids 0-based."""

from pathlib import Path

import numpy as np
import pymupdf as pdf

ROOT = Path(__file__).resolve().parent / ".cache"


def poly(d):
    items = d["items"]
    if not items or any(x[0] != "l" for x in items):
        return
    if any(a[2] != b[1] for a, b in zip(items, items[1:])):
        return
    return np.array([items[0][1], *(i[2] for i in items)])


def load(name, pno):
    with pdf.open(ROOT / "inputs" / name) as doc:
        return doc[pno - 1].get_drawings()


def paths(name, pno, n=15):
    result = {}
    for i, d in enumerate(load(name, pno)):
        if len(d["items"]) < n - 1:
            continue
        a = poly(d)
        if a is not None and np.all(np.diff(a[:, 0]) >= -1e-5) and a[-1, 0] - a[0, 0] > 0.1:
            result[i] = a
    return result

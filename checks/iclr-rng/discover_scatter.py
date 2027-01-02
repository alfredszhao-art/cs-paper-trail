import numpy as np
from scan import load
from search_window import rngs


def scatter():
    D = load("tokencast/v2.pdf", 10)
    groups = {}
    last = -2
    for i, d in enumerate(D):
        if len(d["items"]) == 8 and d["type"] == "f" and all(z[0] == "c" for z in d["items"]):
            if i > last + 1:
                groups[i] = []
                start = i
            r = d["rect"]
            groups[start].append([(r.x0 + r.x1) / 2, -(r.y0 + r.y1) / 2])
            last = i
    return {k: np.array(v) for k, v in groups.items()}


def search2(
    data,
    n=22000,
    seeds=(
        0,
        1,
        2,
        3,
        4,
        5,
        7,
        8,
        9,
        10,
        11,
        12,
        42,
        43,
        100,
        123,
        2024,
        2025,
        2026,
        2027,
        1234,
        12345,
    ),
    L=128,
):
    ref = {}
    for label, t in data.items():
        a = t[:L].copy()
        a = (a - a.mean()) / np.linalg.norm(a - a.mean())
        ref[label] = (a, 0, None)
    for key, z in rngs(n, seeds):

        def roll(x):
            s = np.cumsum(np.r_[0, x])
            return s[L:] - s[:-L]

        mag = np.sqrt(roll(z * z) - roll(z) ** 2 / L)
        for l, (a, r0, raw) in ref.items():
            rs = np.correlate(z, a, mode="valid") / mag
            k = abs(rs).argmax()
            if abs(rs[k]) > abs(r0):
                ref[l] = a, rs[k], (key, k)
    for l, (a, r0, raw) in ref.items():
        print(l, round(float(r0), 6), raw[0], int(raw[1]))

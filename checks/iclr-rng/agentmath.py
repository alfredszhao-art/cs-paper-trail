"""AgentMath Fig 3c/f, both ICLR and arXiv. Index t is one-based. No clipping or repairs."""

import csv

import numpy as np
from grid import grid
from scan import ROOT, load, paths
from scipy.optimize import least_squares

t = np.arange(1, 381)


def read(name):
    d = load(name, 9)
    P = paths(name, 9)
    out = {}
    for panel, k, g, h, x0, x1 in [("c", 134, 120, 132, 112, 114), ("f", 241, 225, 237, 217, 219)]:
        q = d[g]["rect"].y0
        x = d[x0]["rect"].x0
        xt = (P[k][:, 0] - x) * 100 / (d[x1]["rect"].x0 - x)
        assert max(abs(xt - xt.round())) < 0.002 and np.rint(xt[[0, -1]]).tolist() == [1, 380]
        out[panel] = (q + grid(P[k], 380)) * 12 / (q - d[h]["rect"].y0)
    return out


def series(seed, shift=0):
    # Legacy NumPy generator is initialized separately for the two panels.
    u = np.random.RandomState(seed).random(380)
    z = np.random.RandomState(seed).standard_normal(381)[1:]
    x = np.roll(u, shift)
    v = np.roll(z, shift)
    c = np.r_[
        -3 + 9 * np.arange(140) / 139, -2 + 8 * np.arange(180) / 179, -2 + 7 * np.arange(60) / 59
    ] + x * np.repeat([10, 10, 8], [140, 180, 60])
    f = np.r_[
        3 + 8 * t[:140] / 140, 3 + 8 * np.arange(180) / 179, 3 + 6 * np.arange(60) / 58
    ] + v * np.repeat([3.5, 3.8, 3.5], [140, 180, 60])
    return {"c": c, "f": f}


def split_f(y, seed):
    # Refit the trend and noise scale in the first half of each tool-budget regime.
    z = np.random.RandomState(seed).standard_normal(381)[1:]
    matches = n = 0
    for lo, hi in [(1, 140), (141, 320), (321, 380)]:
        tr = (t >= lo) & (t <= (hi + lo) // 2) & np.isfinite(y)
        test = (t > (hi + lo) // 2) & (t <= hi) & np.isfinite(y)
        A = np.c_[np.ones(380), t - lo, z]
        b = np.linalg.lstsq(A[tr], y[tr], rcond=None)[0]
        for e in (0.1, 0.001, 0.00001):
            b = least_squares(lambda p: A[tr] @ p - y[tr], b, loss="soft_l1", f_scale=e).x
        n += sum(test)
        matches += sum(test & (abs(A @ b - y) < 0.001))
    return matches, n


def run():
    ys = read("agentmath/camera.pdf")
    v = read("agentmath/v3.pdf")
    alt = [series(i) for i in range(1000) if i != 42]
    rows = []
    stats = []
    for panel, y in ys.items():
        np.testing.assert_allclose(y, v[panel], atol=1e-6, rtol=0, equal_nan=True)
        p = series(42)[panel]
        hit = abs(y - p) < 1e-5
        assert sum(hit) == {"c": 230, "f": 311}[panel]
        control = max(sum(abs(y - pair[panel]) < 1e-5) for pair in alt)
        shift = max(sum(abs(y - series(42, s)[panel]) < 1e-5) for s in [-1, 1])
        idx = np.isfinite(y)
        print(
            "3" + panel,
            "hits, actual, max error, others, shifted, threshold hits >10.001, total >10.001",
            hit.sum(),
            idx.sum(),
            abs(y[hit] - p[hit]).max(),
            control,
            shift,
            sum(hit & (y > 10.001)),
            sum(y > 10.001),
        )
        stats.append(
            dict(
                panel=panel,
                n=idx.sum(),
                matched=hit.sum(),
                max_match_error_pp=max(abs(y[hit] - p[hit])),
                best_wrong_seed=control,
                best_shift=shift,
                above10_margin=sum(y > 10.001),
                above10_matched=sum(hit & (y > 10.001)),
            )
        )
        for i in np.flatnonzero(idx):
            rows.append(
                dict(
                    panel=panel,
                    step=i + 1,
                    plotted_pp=y[i],
                    predicted_pp=p[i],
                    abs_error_pp=abs(p[i] - y[i]),
                    match=int(hit[i]),
                )
            )
    hit, n = split_f(ys["f"], 42)
    print(
        "3f diagnostic half-stage refitting",
        hit,
        n,
        "wrong seeds 41/43",
        *[split_f(ys["f"], s) for s in (41, 43)],
    )
    for name, items in [("agentmath", stats), ("agentmath_points", rows)]:
        with (ROOT / f"results/{name}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(items[0]))
            w.writeheader()
            w.writerows(items)


if __name__ == "__main__":
    run()

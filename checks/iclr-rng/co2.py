"""CO2, ICLR 2024 Fig. 2 and 5. Compare aligned *differences*, never assume AdamW is genuine."""

import csv
import random
from functools import lru_cache

import numpy as np
from grid import grid
from scan import ROOT, load, paths

# page, Adamw path, y tick refs, scale, lower, x0 grid, model
groups = [
    (7, 103, 85, 101, 80, 0, 71, "ViT"),
    (7, 161, 151, 159, 80, 0, 137, "VVT"),
    (16, 81, 71, 79, 4, 3, 57, "ViT"),
    (16, 140, 130, 138, 4, 3, 116, "VVT"),
]
# (intercept, amplitude, seed) per line. Only inter-line differences are identified.
spec = [
    [(0, 0.30, 0), (-3, 0.60, 1), (-1.40, 0.30, 2), (-0.70, 0.60, 3)],
    [(0, 0.40, 35), (-3.1, 1, 133), (-1.1, 0.8, 264), (-0.60, 0.60, 314)],
    [(0, 0.01, 0), (0.14, 0.04, 10), (0.04, 0.02, 2), (-0.04, 0.04, 3)],
    [(0, 0.01, 0), (0.13, 0.04, 1), (0.06, 0.02, 2), (0.02, 0.04, 3)],
]
names = ["AdamW", "Local-AdamW", "SlowMo", "CO2"]
t = np.arange(300)


@lru_cache(maxsize=1024)
def u(seed):
    r = random.Random(seed)
    return np.array([r.random() for _ in range(300)])


def read(i, v="camera"):
    pg, k, a, b, delta, low, x0, _ = groups[i]
    filename = "co2/" + v + ".pdf"
    P = paths(filename, pg)
    D = load(filename, pg)
    y0 = D[a]["rect"].y0
    out = []
    for j in range(4):
        z = P[k + j]
        xx = (z[:, 0] - D[x0]["rect"].x0) * 300 / (D[x0 + 12]["rect"].x0 - D[x0]["rect"].x0)
        assert np.max(abs(xx - xx.round())) < 0.002 and np.rint(xx[[0, -1]]).tolist() == [0, 299]
        out.append((grid(z, 300) + y0) * delta / (y0 - D[b]["rect"].y0) + low)
    return np.array(out)


def gen(i):
    return np.array([level + amp * u(seed) for level, amp, seed in spec[i]])


def identify():
    # Replays the search on common observed points only, epochs 30-203. No interpolation.
    z = np.stack([u(j) for j in range(10000)])
    for i in range(4):
        a = read(i)
        for m in range(1, 4):
            y = a[m] - a[0]
            mask = (t >= 30) & (t < 204) & np.isfinite(y)
            sel = []
            e = y
            Q = z[:, mask]
            Q -= Q.mean(axis=1, keepdims=True)
            for _ in range(2):
                corr = np.einsum("ij,j->i", Q, e[mask] - e[mask].mean()) / np.linalg.norm(
                    Q, axis=1
                )
                sel.append(int(abs(corr).argmax()))
                X = np.c_[np.ones(300), z[sel].T]
                b = np.linalg.lstsq(X[mask], y[mask], rcond=None)[0]
                e = y - X @ b
            print(
                "selection",
                i,
                m,
                sel,
                "train",
                b.round(6),
                "test max err",
                np.nanmax(abs(e[204:])),
            )
            assert sorted(sel) == sorted([spec[i][m][2], spec[i][0][2]])


def run():
    rows = []
    details = []
    for i, (pg, base, _, _, _, _, _, model) in enumerate(groups):
        a = read(i)
        a2 = read(i, "v1")
        z = gen(i)
        tol = 1e-4 if pg == 7 else 1e-5
        np.testing.assert_allclose(a, a2, atol=tol, rtol=0, equal_nan=True)
        for j, k in [(1, 0), (2, 0), (3, 0), (3, 2), (3, 1)]:
            obs = a[j] - a[k]
            diff = z[j] - z[k]
            present = np.isfinite(obs)
            valid = present & (t >= 5)
            test = present & (t >= 204)
            e = abs(obs - diff)
            hit = e < tol
            assert np.all(hit[valid])
            assert np.all((abs(a2[j] - a2[k] - diff) < tol)[valid])
            c0, alpha, s0 = spec[i][j]
            c1, beta, s1 = spec[i][k]
            alt = max(
                sum(test & (abs(obs - (c0 - c1 + alpha * u(s) - beta * u(s1))) < tol))
                for s in range(1000)
                if s != s0
            )
            shift = sum(test & (abs(obs - np.roll(diff, 1)) < tol))
            print(
                pg,
                model,
                names[j],
                "-",
                names[k],
                "all %d/%d from 5: %d test %d alt %d shift %d max %.3g min %.5f negatives %d"
                % (
                    sum(hit),
                    sum(present),
                    sum(valid),
                    sum(test),
                    alt,
                    shift,
                    max(e[valid]),
                    min(obs[valid]),
                    sum(obs[valid] < 0),
                ),
            )
            rows.append(
                dict(
                    page=pg,
                    model=model,
                    method=names[j],
                    vs=names[k],
                    path=base + j,
                    ref_path=base + k,
                    intercept=c0 - c1,
                    amp=alpha,
                    seed=s0,
                    ref_amp=beta,
                    ref_seed=s1,
                    unit="pp" if pg == 7 else "loss",
                    tolerance=tol,
                    all_matched=sum(hit),
                    all_paired=sum(present),
                    from5_paired=sum(valid),
                    from5_matched=sum(hit & valid),
                    from5_min=min(obs[valid]),
                    from5_max=max(obs[valid]),
                    from5_negative=sum(obs[valid] < 0),
                    from5_max_err=max(e[valid]),
                    test_n=sum(test),
                    test_matches=sum(test & hit),
                    best_other_seed=alt,
                    shift1=shift,
                )
            )
            for m in np.flatnonzero(present):
                details.append(
                    dict(
                        page=pg,
                        model=model,
                        method=names[j],
                        reference=names[k],
                        epoch=m,
                        value=a[j, m],
                        baseline=a[k, m],
                        plotted_delta=obs[m],
                        predicted_delta=diff[m],
                        error=e[m],
                        match=int(hit[m]),
                    )
                )
    for name, items in [("co2", rows), ("co2_points", details)]:
        with (ROOT / f"results/{name}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(items[0]))
            w.writeheader()
            w.writerows(items)


if __name__ == "__main__":
    identify()
    run()

"""Skill-alpha v3 and v4/v5 Fig 2(a). Only actual vector vertices are scored."""

import csv
import io

import numpy as np
from scan import ROOT, paths

COMMIT = "82a283045870b355172eacfa229f75b758ebf6e9"
methods = ["skill-alpha", "w/o MERGE/PRUNE", "w/o NOOP", "w/o rollback reward"]


def source():
    raw = (ROOT / "inputs/progressive/release/assets/ablation_reward_dynamics.csv").read_text()
    data = {name: [] for name in methods}
    for r in csv.DictReader(io.StringIO(raw)):
        a = data[r["method"]]
        assert len(a) == int(r["training_step"])
        a.append(float(r["reward"]))
    return {k: np.array(v) for k, v in data.items()}


def coords(v):
    P = paths("progressive/v%d.pdf" % v, 8 if v == 3 else 9)
    out = []
    for i in range(4):
        a = P[(135 if v == 3 else 86) + i]
        u = (a[:, 0] - a[0, 0]) * 255 / (a[-1, 0] - a[0, 0])
        assert np.max(np.abs(u - u.round())) < 0.001 and np.all(np.diff(u.round()) >= 1)
        arr = np.full(256, np.nan)
        arr[u.round().astype(int)] = -a[:, 1]
        out.append(arr)
    return np.array(out)


def means(x, w):
    s = np.r_[0.0, np.cumsum(x)]
    n = np.arange(1, len(x) + 1)
    return (s[n] - s[(n - w).clip(0)]) / np.minimum(n, w)


def check(y, seed):
    d = y - np.roll(y, 1)
    t = np.arange(256)
    valid = np.isfinite(d) & np.isfinite(np.roll(d, 1))
    a = (t >= 23) & (t < 143) & valid
    b = (t >= 145) & valid

    # The first holdout lag also starts outside the discovery region.
    def model(X):
        coeff = np.linalg.lstsq(X[a], d[a], rcond=None)[0]
        pred = X[b] @ coeff
        return coeff, np.sum((pred - d[b]) ** 2)

    x = np.c_[np.ones(len(y)), np.roll(d, 1)]
    _, e0 = model(x)

    def score(s, shift=0):
        z = np.random.default_rng(s).standard_normal(256)
        z = np.roll(z, shift)
        beta, e = model(np.c_[x, z - np.roll(z, 20)])
        return 1 - e / e0, 1 - e / np.sum((d[b] - d[b].mean()) ** 2), beta

    gain, r2, coef = score(seed)
    ctrl = max(score(i)[0] for i in range(1000) if i != seed)
    shift = max(score(seed, i)[0] for i in (-1, 1))
    return dict(
        nfit=a.sum(),
        ntest=b.sum(),
        gain=gain,
        R2=r2,
        best_other_seed=ctrl,
        best_shift=shift,
        intercept=coef[0],
        lag=coef[1],
        scale=coef[2],
    )


def run():
    v3 = coords(3)
    v4 = coords(4)
    v5 = coords(5)
    assert np.max(abs(v4 - v5)) < 0.001
    data = source()

    # Only the first 120 points of Skill-alpha used to infer the shared transformation.
    def trial(w):
        X = np.c_[np.ones(120), means(data[methods[0]], w)[:120]]
        y = v5[0, :120]
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        return max(abs(y - X @ b)), w, b

    _, w, (b0, b1) = min(trial(w) for w in range(1, 100))
    assert w == 20
    print("rolling mean", w, "shared transform", b0, b1)
    rows = []
    for i, (name, seed) in enumerate(zip(methods, [10, 12, 13, 11])):
        x = data[name]
        err = np.max(abs(b0 + b1 * means(x, w) - v5[i]))
        old = check(v3[i], seed)
        new = check(v5[i], seed)
        print(
            name,
            "v3 vertices",
            np.isfinite(v3[i]).sum(),
            "seed",
            seed,
            "n",
            old["ntest"],
            "R2 %.6f gain %.6f other %.6f shift %.6f v5 gain %.6f max err %.8f late %.6f"
            % (
                old["R2"],
                old["gain"],
                old["best_other_seed"],
                old["best_shift"],
                new["gain"],
                err,
                x[-64:].mean(),
            ),
        )
        assert err < 0.0001 and new["gain"] < 0.1
        if i:
            assert old["gain"] > 0.90 and old["best_other_seed"] < 0.2
        rows.append(
            dict(
                method=name,
                v3_path=135 + i,
                v3_points=np.isfinite(v3[i]).sum(),
                seed=seed,
                control=(i == 0),
                **old,
                revised_gain=new["gain"],
                revised_max_err_pt=err,
                mean_last_64=x[-64:].mean(),
                mean_last_128=x[-128:].mean(),
            )
        )
    with (ROOT / "results/progressive.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()

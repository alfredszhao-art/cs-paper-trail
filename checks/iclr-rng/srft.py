"""SRFT, appendix A.4. Original vector vertices only. No interpolation used in scoring."""

import csv

import numpy as np
from scan import ROOT, load, paths


def srft():
    p = "srft/camera.pdf"
    ys = {}
    d = load(p, 18)
    for k, a in paths(p, 18).items():
        g = 4 if k < 20 else 22
        t = (a[:, 0] - d[g]["rect"].x0) * 500 / (d[g + 5]["rect"].x0 - d[g]["rect"].x0)
        ok = t <= 499.2
        t = t[ok]
        assert (abs(t - t.round()) < 0.0015).all()
        v = np.full(499, np.nan)
        j = 10 if k < 20 else 28
        y = (d[j]["rect"].y0 - a[ok, 1]) * (1000 if k < 20 else 0.1) / (
            d[j]["rect"].y0 - d[j + 1]["rect"].y0
        ) + (1000 if k < 20 else 0.3)
        v[t.round().astype(int) - 1] = y
        ys[k] = v
    return ys


def vec(seed, shift=0):
    z = np.random.RandomState(seed).standard_normal(263)
    v = np.r_[np.full(240, np.nan), np.convolve(z, np.ones(5) / 5, mode="valid")]
    return np.roll(v, shift)


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def score(y, s, lo, hi, order=2, shift=0):
    d = np.diff(y[lo - 1 : hi], n=order)
    z = np.diff(vec(s, shift)[lo - 1 : hi], n=order)
    ok = np.isfinite(d + z)
    return corr(d[ok], z[ok]), int(ok.sum()), z[ok], d[ok]


def run():
    data = srft()
    rows = []
    for k in (34, 15, 35, 36, 16, 17):
        y = data[k]
        r0, n0, x0, y0 = score(y, 42, 265, 394)
        r, n, x1, y1 = score(y, 42, 395, 499)
        b = float(x0 @ y0 / (x0 @ x0))
        testR2 = 1 - sum((y1 - x1 * b) ** 2) / sum((y1 - y1.mean()) ** 2)
        control = max(abs(score(y, s, 395, 499)[0]) for s in range(1000) if s != 42)
        shifted = max(abs(score(y, 42, 395, 499, shift=i)[0]) for i in [-1, 1])
        q = []
        for a, h in [(5, 236), (237, 499)]:
            v = y[a - 1 : h]
            v = v[np.isfinite(v)]
            q.extend(
                [len(v), int(np.sum(abs(v * 5120 - np.rint(v * 5120)) < 0.003)) if k >= 34 else ""]
            )
        print(
            "path",
            k,
            "r train test %.5f %.5f n %d %d wrong %.5f shifted %.5f R2 %.5f, lattice"
            % (r0, r, n0, n, control, shifted, testR2),
            q,
        )
        rows.append(
            dict(
                path=k,
                metric="reward" if k >= 34 else "length",
                method={34: "SFT->RL", 35: "RL", 36: "SRFT", 15: "SFT->RL", 16: "SRFT", 17: "RL"}[
                    k
                ],
                train_n=n0,
                test_n=n,
                train_r=r0,
                test_r=r,
                train_beta=b,
                test_d2_R2=testR2,
                wrong_seed_absmax=control,
                shifted_absmax=shifted,
                n_pre=q[0],
                on_grid_pre=q[1],
                n_post=q[2],
                on_grid_post=q[3],
            )
        )
    assert rows[0]["test_r"] > 0.93 and rows[0]["test_d2_R2"] > 0.85
    with (ROOT / "results/srft.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    a = paths("srft/camera.pdf", 6)
    b = paths("srft/v1.pdf", 6)
    print(
        "Fig 5 agreement with arXiv v1",
        [corr(a[k][:, 1], b[k + 136][:, 1]) for k in range(55, 59)],
    )


if __name__ == "__main__":
    run()

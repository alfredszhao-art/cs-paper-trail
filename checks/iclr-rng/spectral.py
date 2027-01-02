"""ICLR 2026 spectral regularization, Fig 8(b). Exclude clipping intersections and omitted vertices."""

import csv

import numpy as np
from scan import ROOT, load, poly
from scipy.ndimage import gaussian_filter1d


def extract():
    d = load("spectral/camera.pdf", 8)
    observations = {}
    for k, g in [(291, 292), (292, 292), (328, 329), (329, 329)]:
        p = poly(d[g])
        pts = np.unique(np.array([pt for item in d[k]["items"] for pt in item[1:]]), axis=0)
        ix = (pts[:, 0] - p[0, 0]) * 199 / (p[-1, 0] - p[0, 0])
        keep = abs(ix - ix.round()) < 0.001
        indices = ix[keep].round().astype(int)
        assert np.all(np.diff(indices) > 0)
        a = np.full(200, np.nan)
        a[indices] = -pts[keep, 1]
        observations[k] = a
    return observations


def stream(s, offset, sigma):
    z = np.random.RandomState(s).standard_normal(2048)[offset : offset + 200]
    return gaussian_filter1d(z, sigma) if sigma else z


def score(y, z, span):
    v = np.diff(y[span], 2)
    x = np.diff(z[span], 2)
    ok = np.isfinite(v + x)
    return float(np.corrcoef(v[ok], x[ok])[0, 1]), int(ok.sum())


def run():
    ys = extract()
    rows = []
    for k, offset, scale in [(291, 1163, 3), (328, 1739, 4)]:
        a = slice(0, 110)
        b = slice(138, 200)
        y = ys[k]
        # Width selected on first 110 only. Window boundaries and model family are exploratory.
        r0, sigma = max((score(y, stream(42, offset, s / 20), a)[0], s / 20) for s in range(2, 31))
        z = stream(42, offset, sigma)
        r, n = score(y, z, b)
        raw = score(y, stream(42, offset, 0), b)[0]
        wrong = max(abs(score(y, stream(s, offset, sigma), b)[0]) for s in range(1000) if s != 42)
        shift = max(abs(score(y, stream(42, offset + s, sigma), b)[0]) for s in (-1, 1))
        other = score(ys[k + 1], z, b)[0]
        print(
            k,
            offset,
            sigma,
            "train %.5f test %.5f n %d raw %.5f wrong %.5f shift %.5f regularized %.5f"
            % (r0, r, n, raw, wrong, shift, other),
        )
        assert sigma == 0.8 and r > 0.82 and r > wrong
        rows.append(
            dict(
                path=k,
                scale=scale,
                seed=42,
                offset=offset,
                sigma=sigma,
                train_r=r0,
                n_test=n,
                test_r=r,
                unsmoothed_test_r=raw,
                max_wrong_seed_abs=wrong,
                max_shift_abs=shift,
                regularized_test_r=other,
            )
        )
    with (ROOT / "results/spectral.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()

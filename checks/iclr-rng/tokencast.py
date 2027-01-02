"""TokenCast arXiv v2 Fig. 5: continuous stream in panel order. No author code run."""

import csv

import numpy as np
from scan import ROOT, load


def scatter(version):
    groups = {}
    last = -2
    for i, d in enumerate(load(f"tokencast/v{version}.pdf", 10)):
        if len(d["items"]) == 8 and d["type"] == "f" and all(z[0] == "c" for z in d["items"]):
            if i > last + 1:
                groups[i] = []
                start = i
            r = d["rect"]
            groups[start].append([(r.x0 + r.x1) / 2, -(r.y0 + r.y1) / 2])
            last = i
    return {k: np.array(v) for k, v in groups.items()}


# panel, path id, sample count, left/right clipping (in PDF points); the min on panel c corresponds to 80 on log scale.
layout = [
    ("b", 78, 950, 204, 243.75),
    ("c", 1079, 950, 259.5 + 13.25 * np.log10(0.8), 299.25),
    ("e", 4230, 1050, 204, 243.75),
    ("f", 5317, 1050, 260.03, 299.25),
    ("h", 2116, 1000, 403.125, 442.875),
    ("i", 3147, 1000, 458.625, 498.375),
    ("k", 6452, 1050, 403.125, 442.875),
    ("l", 7557, 1050, 458.625, 498.375),
]


def stream(seed):
    g = np.random.default_rng(seed)
    for label, idx, n, lo, hi in layout:
        if label == "i":
            # Inferred from the ordered uniforms versus the integer centers, NOT supplied metadata.
            prob = [0.13, 0.10, 0.08, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04, 0.04] + [0.34 / 26] * 26
            u = g.choice(36, n, p=prob) + 0.15 * g.standard_normal(n)
        else:
            u = g.standard_normal(n)
        yield u, g.standard_normal(n)


def fit_x(label, u, x, lo, hi):
    if label == "i":
        return np.clip(lo + u * (hi - lo) / 35, lo, hi), []
    mask = (np.arange(len(x)) < len(x) // 2) & (x > lo + 0.003) & (x < hi - 0.003)
    target = np.log(x - 259.5) if label == "f" else x
    a, b = np.polyfit(u[mask], target[mask], 1)
    val = a * u + b
    if label == "f":
        val = 259.5 + np.exp(val)
    return np.clip(val, lo, hi), [a, b]


def fit_y(x, y, v, degree=3):
    # Y=g(observed X)+scale(observed X) * noise. Fit 8 coefficients on the first half only.
    mid = len(y) // 2
    z = (x - x[:mid].mean()) / x[:mid].std()
    xx = np.vander(z, degree + 1, increasing=True)

    def score(A):
        beta = np.linalg.lstsq(A[:mid], y[:mid], rcond=None)[0]
        err = y[mid:] - A[mid:] @ beta
        return np.sum(err**2), float(np.max(abs(err)))

    sy, _ = score(xx)
    s, m = score(np.hstack([xx, xx * v[:, None]]))
    return 1 - s / sy, 1 - s / np.sum((y[mid:] - y[mid:].mean()) ** 2), m


def run():
    groups = scatter(2)
    g3 = scatter(3)
    assert {k: len(v) for k, v in groups.items()} == {i: n for _, i, n, _, _ in layout}
    print(
        "v2 scatter centers",
        sum(map(len, groups.values())),
        "v3 same marker count",
        sum(map(len, g3.values())),
    )
    assert not g3
    controls = [list(stream(k)) for k in list(range(100)) + [2025, 2027]]
    records = []
    for j, ((label, idx, n, lo, hi), (u, v)) in enumerate(zip(layout, stream(2026), strict=True)):
        x, y = groups[idx].T
        mid = n // 2
        pred, ab = fit_x(label, u, x, lo, hi)
        xerr = abs(x - pred)
        yy, r2, m = fit_y(x, y, v)
        ctrl = max(fit_y(x, y, w[j][1])[0] for w in controls)
        xwrong = max(
            int(np.sum(abs(fit_x(label, w[j][0], x, lo, hi)[0][mid:] - x[mid:]) < 0.002))
            for w in controls
        )
        assert max(xerr) < 0.001 and yy > 0.97 and ctrl < 0.02 and xwrong < 0.20 * (n - mid)
        shifted = fit_y(x, y, np.roll(v, 1))[0]
        print(
            label,
            n,
            "x all max %.6f total <.002pt %d half %d, test y R2 %.7f noise gain %.7f, control best gain %.6f shifted %.6f"
            % (max(xerr), sum(xerr < 0.002), sum(xerr[mid:] < 0.002), r2, yy, ctrl, shifted),
        )
        records.append(
            dict(
                panel=label,
                first_path=idx,
                n=n,
                x_model_coef=",".join(f"{e:.9g}" for e in ab),
                x_all_002pt=(xerr < 0.002).sum(),
                test_n=n - mid,
                test_x_002pt=(xerr[mid:] < 0.002).sum(),
                max_x_error_pt=max(xerr),
                test_Y_R2=r2,
                test_1_minus_SSE_ratio=yy,
                test_Y_max_error_pt=m,
                best_other_noise_gain=ctrl,
                shifted_gain=shifted,
                best_wrong_test_x_matches=xwrong,
            )
        )
    with (ROOT / "results/tokencast.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


if __name__ == "__main__":
    run()

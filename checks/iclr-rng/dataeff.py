"""DEPO Fig 3(a–c). No training logs or individual observed values used to generate predictions."""

import csv

import numpy as np
from grid import grid
from scan import ROOT, load, paths, poly

T = np.arange(1, 1001)
# Inferred polygon midlines and noise half-width scales. Piecewise linear trends through (step, value).
SPEC = [
    (
        "entropy",
        "GRPO",
        29,
        [0, 100, 600, 800, 1000],
        [0.78, 0.78, 0.43, 0.47, 0.45],
        [100, 600, 800],
        [0.03, 0.024, 0.02, 0.01],
    ),
    (
        "entropy",
        "DEPO",
        30,
        [0, 20, 200, 600, 700, 1000],
        [0.85, 0.85, 0.742, 0.602, 0.527, 0.512],
        [100, 600, 800],
        [0.04, 0.02, 0.024, 0.012],
    ),
    (
        "reward",
        "GRPO",
        66,
        [0, 300, 700, 1000],
        [0.68, 0.80, 0.86, 0.86],
        [300, 700],
        [0.02, 0.015, 0.01],
    ),
    (
        "reward",
        "DEPO",
        67,
        [0, 200, 900, 1000],
        [0.55, 0.69, 0.90, 0.90],
        [200, 600],
        [0.02, 0.015, 0.01],
    ),
    (
        "length",
        "GRPO",
        103,
        [0, 300, 700, 1000],
        [7800, 7350, 7150, 7180],
        [300, 700],
        [240, 220, 200],
    ),
    (
        "length",
        "DEPO",
        104,
        [0, 200, 900, 1000],
        [10200, 9500, 9080, 9100],
        [200, 900],
        [360, 240, 200],
    ),
]


def synth(i, seed=42, shift=0):
    _, _, _, knots, values, breaks, bands = SPEC[i]
    trend = np.interp(T, knots, values)
    mult = np.array(bands)[np.searchsorted(breaks, T, side="right")]
    raw = np.random.RandomState(seed).standard_normal(2000).reshape(2, 1000)[i % 2]
    w = mult * np.roll(raw, shift)
    line = trend + 0.5 * w
    line[2:-2] = np.convolve(line, np.ones(5) / 5, mode="valid")
    return line, trend - abs(w), trend + abs(w)


def read(version):
    name = "dataeff/" + version + ".pdf"
    offset = int(version == "v1")
    pg = 7 + offset
    d = load(name, pg)
    P = paths(name, pg)
    for i, (metric, method, k, *_) in enumerate(SPEC):
        idx = k - offset
        g = [17, 54, 91][i // 2] - offset
        ref = d[g]["rect"]
        assert ref.width > 60
        scale = [0.5, 0.5, 5000][i // 2] / (ref.y0 - d[g + 10]["rect"].y0)

        def val(y):
            return [0.4, 0.5, 6000][i // 2] + (ref.y0 + y) * scale

        line = val(grid(P[idx], 1000))
        pol = poly(d[idx - 26])
        assert pol.shape == (2001, 2)
        a, b = pol[1:1001], pol[1001:][::-1]
        for u in [a, b]:
            assert np.max(abs((u[:, 0] - ref.x0) * 1000 / ref.width - T)) < 0.002
        yield np.array([line, val(-a[:, 1]), val(-b[:, 1])])


def run():
    details = []
    rows = []
    # Work in the actual axis units. Tolerances = 0.000001 entropy/reward or 0.01 token.
    ref = list(read("camera"))
    for ver in ["camera", "v1"]:
        for i, a in enumerate(read(ver)):
            metric, method, k = SPEC[i][:3]
            tol = 1e-6 if i < 4 else 0.01
            expected = np.array(synth(i))
            err = abs(a - expected)
            assert np.array_equal(np.isfinite(ref[i]), np.isfinite(a))
            assert np.nanmax(err) < tol
            idx = np.isfinite(a[0])
            rev = (abs(a[0] - np.array(synth(i, 42, 1))[0]) < tol).sum()
            wrong = (
                max(np.sum(abs(a[0] - synth(i, s)[0]) < tol) for s in range(1000) if s != 42)
                if ver == "camera"
                else None
            )
            print(
                ver,
                metric,
                method,
                idx.sum(),
                np.nanmax(err[0]),
                "bands",
                np.max(err[1:]),
                "other",
                wrong,
                "shift",
                rev,
            )
            if ver != "camera":
                continue
            assert rev < 10 and wrong < 10
            rows.append(
                dict(
                    metric=metric,
                    method=method,
                    path=k,
                    n_plot=idx.sum(),
                    matched_line=np.sum(err[0] < tol),
                    matched_band_edges=np.sum(err[1:] < tol),
                    max_error_line=np.nanmax(err[0]),
                    max_error_bounds=np.max(err[1:]),
                    tolerance=tol,
                    best_other_seed=wrong,
                    shift1=rev,
                )
            )
            for j in range(1000):
                details.append(
                    dict(
                        metric=metric,
                        method=method,
                        step=j + 1,
                        observed_line=a[0, j] if idx[j] else "",
                        predicted_line=expected[0, j],
                        observed_low=a[1, j],
                        predicted_low=expected[1, j],
                        observed_high=a[2, j],
                        predicted_high=expected[2, j],
                    )
                )
    assert (
        sum(r["matched_line"] for r in rows) == 5320
        and sum(r["matched_band_edges"] for r in rows) == 12000
    )
    for name, items in [("dataeff", rows), ("dataeff_points", details)]:
        with (ROOT / f"results/{name}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(items[0]))
            w.writeheader()
            w.writerows(items)


if __name__ == "__main__":
    run()

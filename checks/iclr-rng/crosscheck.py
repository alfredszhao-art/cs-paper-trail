"""Second extraction: parse original Matplotlib m/l commands via pypdf, without PyMuPDF.
Use PDF form coordinates before page transform, and separate implementations of the models.
"""

import csv
import random
import re
from pathlib import Path

import numpy as np
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent / ".cache"


def forms(slug, page, im):
    p = PdfReader(str(ROOT / "inputs" / slug / "camera.pdf")).pages[page - 1]
    stream = p["/Resources"]["/XObject"]["/Im%d" % im].get_data().decode("latin1")
    raw = re.findall(
        r"(?m)^(-?[\d.]+) (-?[\d.]+) m[ \t]*\n((?:-?[\d.]+ -?[\d.]+ l[ \t]*\n)+)", stream
    )
    paths = []
    for x, y, lines in raw:
        a = np.array(
            [[float(x), float(y)]]
            + [[float(v) for v in l.split()[:2]] for l in lines.splitlines()]
        )
        if len(a) > 20 and np.array_equal(a[-1], a[-2]):
            a = a[:-1]
        paths.append(a)
    return paths


def get(slug, page, im):
    paths = forms(slug, page, im)
    ticks = [p[0, 1] for p in paths if len(p) == 2 and p[1, 0] - p[0, 0] > 300]
    return [p for p in paths if len(p) > 200], ticks


def output(label, src, err, tolerance):
    err = np.array(err)
    matched = err < tolerance
    best = max(err[matched])
    print(label, src, len(err), matched.sum(), best)
    rows.append(
        dict(
            paper=label,
            series=src,
            n=len(err),
            matched=matched.sum(),
            max_match_error=best,
            tolerance=tolerance,
        )
    )
    return matched


def dataeff():
    # Piecewise slopes (not using the interpolated knot values of dataeff.py).
    slopes = [
        (0.78, [100, 600, 800], [0, -0.0007, 0.0002, -0.0001]),
        (0.85, [20, 200, 600, 700], [0, -0.0006, -0.00035, -0.00075, -0.00005]),
        (0.68, [300, 700], [0.0004, 0.00015, 0]),
        (0.55, [200, 900], [0.0007, 0.0003, 0]),
        (7800, [300, 700], [-1.5, -0.5, 0.1]),
        (10200, [200, 900], [-3.5, -0.6, 0.2]),
    ]
    sigma = [
        ([100, 600, 800], [0.015, 0.012, 0.01, 0.005]),
        ([100, 600, 800], [0.02, 0.01, 0.012, 0.006]),
        ([300, 700], [0.01, 0.0075, 0.005]),
        ([200, 600], [0.01, 0.0075, 0.005]),
        ([300, 700], [120, 110, 100]),
        ([200, 900], [180, 120, 100]),
    ]
    for j in range(3):
        p, ticks = get("dataeff", 7, 4 + j)
        lo = [0.4, 0.5, 6000][j]
        unit = [0.5, 0.5, 5000][j]
        tol = [1e-7, 1e-7, 0.001][j]
        rng = np.random.RandomState(42)
        for m in [0, 1]:
            i = j * 2 + m
            s, at, rates = slopes[i]
            change, sd = sigma[i]
            base = []
            e = []
            for n in range(1, 1001):
                s += rates[sum(n > v for v in at)]
                base.append(s)
                e.append(rng.normal(0, sd[sum(n >= v for v in change)]))
            noisy = np.add(base, e)
            pred = [
                np.mean(noisy[k - 2 : k + 3]) if 2 <= k < 998 else noisy[k] for k in range(1000)
            ]

            def parse(a):
                step = 1 + (a[:, 0] - a[:, 0].min()) * 999 / np.ptp(a[:, 0])
                assert max(abs(step - step.round())) < 1e-4
                return step.round().astype(int) - 1, lo + unit * (a[:, 1] - ticks[0]) / (
                    ticks[5] - ticks[0]
                )

            n, y = parse(p[m + 2])
            assert output("DEPO", str(i) + " line", abs(y - np.array(pred)[n]), tol).all()
            n, y = parse(p[m])
            # Group duplicate polygon closing commands by x. Read lower and upper outlines separately.
            lower = np.full(1000, np.inf)
            upper = -lower
            np.minimum.at(lower, n, y)
            np.maximum.at(upper, n, y)
            err = abs(np.r_[lower - (base - 2 * np.abs(e)), upper - (base + 2 * np.abs(e))])
            assert output("DEPO", str(i) + " bounds", err, tol).all()


def agentmath():
    for im in [5, 8]:
        p, ticks = get("agentmath", 9, im)
        xy = p[0]
        t = np.rint((xy[:, 0] - xy[0, 0]) * 379 / (xy[-1, 0] - xy[0, 0])).astype(int) + 1
        y = 12 * (xy[:, 1] - ticks[0]) / (ticks[6] - ticks[0])
        np.random.seed(42)
        if im == 5:
            pred = np.r_[np.linspace(-3, 6, 140), np.linspace(-2, 6, 180), np.linspace(-2, 5, 60)]
            pred += np.r_[np.random.uniform(0, 10, 320), np.random.uniform(0, 8, 60)]
        else:
            pred = np.r_[
                np.linspace(3, 11, 141)[1:], np.linspace(3, 11, 180), 3 + np.arange(60) * 3 / 29
            ]
            np.random.randn()
            pred += np.r_[
                np.random.normal(0, 3.5, 140),
                np.random.normal(0, 3.8, 180),
                np.random.normal(0, 3.5, 60),
            ]
        hit = output("AgentMath", "c" if im == 5 else "f", abs(y - pred[t - 1]), 1e-6)
        assert hit.sum() == (230 if im == 5 else 311)
        if im == 8:
            assert hit[np.isin(t, [140, 320])].all()


def co2():
    for im, pg, k, delta, low, c, s1, s2, slope1, slope2 in [
        (3, 7, 8, 80, 0, 0.7, 3, 2, 0.6, 0.3),
        (4, 7, 4, 80, 0, 0.50, 314, 264, 0.6, 0.8),
        (11, 16, 4, 4, 3, -0.08, 3, 2, 0.04, 0.02),
        (12, 16, 4, 4, 3, -0.04, 3, 2, 0.04, 0.02),
    ]:
        p, ticks = get("co2", pg, im)

        def trace(a):
            t = np.rint((a[:, 0] - a[0, 0]) * 299 / (a[-1, 0] - a[0, 0])).astype(int)
            y = low + delta * (a[:, 1] - ticks[0]) / (ticks[k] - ticks[0])
            return dict(zip(t, y))

        a, b = trace(p[3]), trace(p[2])
        r, s = random.Random(s1), random.Random(s2)
        pred = [c + r.uniform(0, slope1) - s.uniform(0, slope2) for _ in range(300)]
        t = sorted(set(a) & set(b))
        errors = np.array([abs(a[j] - b[j] - pred[j]) for j in t])
        hit = output("CO2", f"Im{im} CO2-SlowMo", errors, 1e-6)
        assert hit[np.array(t) >= 5].all()
        if im == 3:
            assert hit.sum() == 262 and len(hit) == 264
        if pg == 7:
            print("last values", im, [round(trace(q)[299], 6) for q in p])


def run():
    global rows
    rows = []
    dataeff()
    agentmath()
    co2()
    with (ROOT / "results/crosscheck.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()

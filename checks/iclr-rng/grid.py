"""Map PDF x coordinates onto the original grid. NaN = point absent, never scored."""

import numpy as np
from scan import paths


def grid(a, N):
    x = (a[:, 0] - a[0, 0]) * (N - 1) / (a[-1, 0] - a[0, 0])
    assert abs(x - np.rint(x)).max() < 0.002, (abs(x - np.rint(x)).max(), N)
    i = np.rint(x).astype(int)
    assert np.all(np.diff(i) > 0)
    y = np.full(N, np.nan)
    y[i] = -a[:, 1]
    return y


def guess(a):
    x = a[:, 0]
    step = np.median(np.diff(x))
    return round((x[-1] - x[0]) / step) + 1


def on_grid(name, page, minimum=80):
    ys = {}
    for k, a in paths(name, page).items():
        if len(a) < minimum:
            continue
        try:
            ys[k] = grid(a, guess(a))
        except AssertionError as err:
            print("nonstandard axis", k, err)
    return ys


def interp(ys):  # strictly discovery only
    def fn(y):
        i = np.where(np.isfinite(y))[0]
        return np.interp(np.arange(len(y)), i, y[i])

    return {k: fn(y) for k, y in ys.items()}

import numpy as np
from scipy.signal import fftconvolve

SEEDS = tuple(range(101)) + (
    123,
    321,
    456,
    777,
    888,
    999,
    1000,
    1234,
    1337,
    2020,
    2021,
    2022,
    2023,
    2024,
    2025,
    2026,
    2027,
    3141,
    31415,
    12345,
    123456,
)


def rngs(n=4096, seeds=SEEDS):
    for ctor in (np.random.RandomState, np.random.default_rng):
        for var in ("standard_normal", "random"):
            for seed in seeds:
                yield (ctor.__name__, var, seed), getattr(ctor(seed), var)(n)


def search(ys, part1=0.4, part2=0.7, order=2, rng_kw={}):
    groups = {}
    for k, y in ys.items():
        a = int(len(y) * part1)
        b = int(len(y) * part2)
        if b - a < 10:
            continue
        groups.setdefault(b - a, []).append((k, a, b, y))
    for L, group in groups.items():
        labels, zs = zip(*rngs(**rng_kw))
        zs = np.stack(zs)
        e = np.diff(zs, n=order, axis=-1)
        w = L - order

        def roll(x):
            s = np.cumsum(np.pad(x, ((0, 0), (1, 0))), axis=1)
            return s[:, w:] - s[:, :-w]

        nn = np.sqrt(np.maximum(1e-15, roll(e**2) - roll(e) ** 2 / w))
        for k, a, b, y in group:
            t = np.diff(y[a:b], n=order)
            t = t - t.mean()
            if np.linalg.norm(t) < 1e-5:
                continue
            r = fftconvolve(e, (t / np.linalg.norm(t))[None, ::-1], axes=1, mode="valid") / nn
            i, j = np.unravel_index(abs(r).argmax(), r.shape)
            off = j - a

            def cor(l, h):
                l = max(l, -off)
                h = min(h, len(zs[i]) - off)
                if h - l < 5:
                    return float("nan")
                return np.corrcoef(
                    np.diff(y[l:h], n=order), np.diff(zs[i, l + off : h + off], n=order)
                )[0, 1]

            print(
                k,
                len(y),
                a,
                b,
                labels[i],
                off,
                "r=%.5f early=%.5f test=%.5f" % (r[i, j], cor(0, a), cor(b, len(y))),
            )

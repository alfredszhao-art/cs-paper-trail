"""Figure 4d, STEPS v2. Fit using steps 157..231 only, then score the fixed mapping."""

import csv

import numpy as np
from scan import ROOT, load, paths
from steps_logs import ema, traces

PS2 = paths("steps/v2.pdf", 8)
PS3 = paths("steps/v3.pdf", 8)
D = load("steps/v3.pdf", 8)


def r(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def test(q, offset, seed, lo, hi):
    # hi is inclusive in 1-based step numbering
    labels = np.arange(lo - 1, hi)
    rr = np.random.default_rng(seed).standard_normal(1400)[labels + offset]
    y = q[labels]
    return r(np.diff(y, n=2), np.diff(rr, n=2))


def transformed(y, offset):
    # Use second differences as in discovery, estimating one lag on 157-231 only.
    z = np.random.default_rng(11).standard_normal(1400)

    def d(start, end):
        a = np.arange(start - 1, end)
        return np.diff(y[a - 1], n=2), np.diff(z[a + offset], n=2), np.diff(y[a], n=2)

    X, Z, Y = d(157, 231)
    lag, amp = np.linalg.lstsq(np.stack([X, Z]).T, Y, rcond=None)[0]
    x, z, ytest = d(232, 300)
    return (
        lag,
        amp,
        r(ytest - lag * x, z),
        1 - np.sum((ytest - lag * x - amp * z) ** 2) / np.sum((ytest - ytest.mean()) ** 2),
    )


def run():
    records = []
    for key, idx, off, start in [
        ("RKL", 190, -50, 51),
        ("FKL", 188, 201, 51),
        ("GRPO", 192, 437, 66),
        ("RLSD", 194, 683, 56),
    ]:
        y = -PS2[idx][:, 1]
        rtrain = test(y, off, 11, 157, 231)
        rtest = test(y, off, 11, 232, 300)
        early = test(y, off, 11, start, 156)
        rfull = test(y, off, 11, start, 300)
        # Fixed-offset control, includes all other seeds from 0 to 999.
        controls = max(abs(test(y, off, s, 232, 300)) for s in range(1000) if s != 11)
        lag, amp, innov, rsq = transformed(y, off)
        # Repeated on revised data and independent neighboring baselines
        i = {"RKL": 192, "FKL": 191, "GRPO": 193, "RLSD": 194}[key]
        revised = test(-PS3[i][:, 1], off, 11, 232, 300)
        sdpo = test(-PS2[196][:, 1], off, 11, 232, 300)
        records.append(
            dict(
                method=key,
                vector=idx,
                offset=off,
                start_exploratory=start,
                end=300,
                seed=11,
                train_r=rtrain,
                test_r=rtest,
                extra_r=early,
                exploratory_r=rfull,
                control_999_absmax=controls,
                revised_r=revised,
                sdpo_r=sdpo,
                lag=lag,
                amplitude=amp,
                innovation_r=innov,
                d2_R2=rsq,
            )
        )
        print(
            key,
            "discovery %.5f held-out %.5f controls %.5f revised %.5f SDPO %.5f auxiliary %.5f all-tail %.5f lag %.5f filtered r %.5f d2 R2 %.5f"
            % (rtrain, rtest, controls, revised, sdpo, early, rfull, lag, innov, rsq),
        )
        assert rtest > 0.90 and controls < 0.75 and abs(revised) < 0.5
    with (ROOT / "results/steps_rng.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
    curves, _ = traces()
    c = 0
    mx = 0
    for model, metric, idx, jdx, grid_a, grid_b, top, names in [
        ("1.7b", "reward", 191, 199, 182, 188, 0.8, ["fkl", "rkl", "grpo", "rlsd"]),
        ("1.7b", "validation", 153, 161, 140, 150, 0.7, ["fkl", "rkl", "grpo", "rlsd"]),
        ("8b", "reward", 113, 120, 104, 110, 0.8, ["fkl", "grpo"]),
        ("8b", "validation", 75, 83, 62, 72, 0.7, ["fkl", None, "grpo"]),
    ]:
        low = D[grid_a]["rect"].y0
        high = D[grid_b]["rect"].y0
        for i, m in enumerate(names):
            if not m:
                continue
            values = curves[model, metric, m]
            for idx2, v in [(idx + i, values), (jdx + i, ema(values))]:
                points = PS3[idx2]
                x = (points[:, 0] - D[grid_a]["rect"].x0) * 300 / D[grid_a]["rect"].width
                assert (
                    np.max(abs(x - (np.arange(len(v)) + 1) * (5 if metric == "validation" else 1)))
                    < 0.01
                )
                y = low + (v - 0.2) * (high - low) / (top - 0.2)
                dif = max(abs(points[:, 1] - y))
                mx = max(mx, dif)
                c += len(v)
    print("v3 plots vs rerun exports and EMA:", c, "max pt", mx)
    assert mx < 0.004 and c == 4080


if __name__ == "__main__":
    run()

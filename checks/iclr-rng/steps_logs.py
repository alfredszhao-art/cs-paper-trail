"""Recalculate the STEPS rerun comparisons, keeping the digitized traces out."""

import csv
import io
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent / ".cache"
REPO = ROOT / "inputs/steps/release"
REV = "ae7ac2d3facfa4f556266efa1a3edaaecfd24354"


def data(name):
    return (REPO / name).read_text(encoding="utf-8-sig")


def table(s):
    return list(csv.DictReader(io.StringIO(data(s))))


def ema(x):
    out = [x[0]]
    for y in x[1:]:
        out.append(0.85 * out[-1] + 0.15 * y)
    return np.array(out)


def traces():
    out = {}
    logs = {}
    for model, backend, limit in [
        ("1.7b", {"fkl": "fkl", "rkl": "rkl", "grpo": "grpo", "rlsd": "rlsd"}, 300),
        ("8b", {"fkl": "self", "grpo": "grpo"}, 250),
    ]:
        for name, step, div in [("validation", 5, 2048), ("reward", 1, 256)]:
            src = (
                "qwen3-1.7b/csv/math-curves-history-0.85-" + name + ".csv"
                if model == "1.7b"
                else "qwen3-8b/data/" + ("validation8" if step == 5 else "reward") + ".csv"
            )
            rows = table(src)
            assert [int(row["step"]) for row in rows] == list(range(step, limit + 1, step))
            for m, field in backend.items():
                x = np.array([float(row[field + "_raw"]) for row in rows])
                assert ((0 <= x) & (x <= 1)).all() and np.allclose(
                    x * div, np.rint(x * div), rtol=0, atol=1e-8
                )
                assert np.allclose(
                    ema(x), [float(row[field + "_ema"]) for row in rows], atol=1e-12, rtol=0
                )
                out[model, name, m] = x
    for m in ["grpo", "rlsd", "fkl-additional", "rkl-additional"]:
        records = [
            json.loads(line) for line in data(f"qwen3-1.7b/logs/{m}/metrics.jsonl").splitlines()
        ]
        for name, stride, key in [
            ("validation", 5, "val-core/openthoughts_math/acc/mean@16"),
            ("reward", 1, "critic/rewards/mean"),
        ]:
            seq = [(int(r["step"]), float(r["data"][key])) for r in records if key in r["data"]]
            assert [s for s, v in seq] == list(range(stride, 301, stride))
            x = np.array([v for s, v in seq])
            if m in ("grpo", "rlsd"):
                assert np.allclose(x, out["1.7b", name, m], rtol=0, atol=1e-12)
            logs[name, m] = x
    return out, logs


def run():
    curves, logs = traces()
    print("Exported raw points (validation + reward):", sum(len(x) for x in curves.values()))
    print(
        "GRPO/RLSD log points verified:",
        sum(len(x) for (k, m), x in logs.items() if m in ("grpo", "rlsd")),
    )
    print(
        "Additional FKL/RKL run points, different from the paper exports:",
        sum(len(x) for (k, m), x in logs.items() if m not in ("grpo", "rlsd")),
    )
    records = []

    def check(model, name, x, g, b=None):
        steps = np.arange(5, len(x) * 5 + 1, 5)
        post = steps > 40
        after = (x > g) if b is None else (x > np.maximum(g, b))
        row = dict(
            model=model,
            run=name,
            n_checks=len(x),
            peak=round(max(x) * 100, 5),
            peak_step=steps[np.argmax(x)],
            grpo_peak=round(max(g) * 100, 5),
            grpo_peak_step=steps[np.argmax(g)],
            first_above_grpo_peak=steps[np.where(x > g.max())[0][0]]
            if np.any(x > g.max())
            else None,
            n_post=post.sum(),
            post_wins_over_controls=after[post].sum(),
            post_min_gap_pp=round(
                float(np.min((x - (g if b is None else np.maximum(g, b)))[post])) * 100, 5
            ),
            final_step=steps[-1],
            final=round(x[-1] * 100, 5),
            grpo_final=round(g[-1] * 100, 5),
        )
        records.append(row)
        print(
            model,
            name,
            "peak %.4f @%d vs GRPO %.4f @%d, first above %s, post-40 %d/%d wins, min gap %.3f pp"
            % (
                row["peak"],
                row["peak_step"],
                row["grpo_peak"],
                row["grpo_peak_step"],
                row["first_above_grpo_peak"],
                row["post_wins_over_controls"],
                row["n_post"],
                row["post_min_gap_pp"],
            ),
        )

    for model in ("1.7b", "8b"):
        vs = {m: x for (z, k, m), x in curves.items() if z == model and k == "validation"}
        for m in ("fkl", "rkl"):
            if m in vs:
                check(model, m, vs[m], vs["grpo"], vs.get("rlsd"))
            if model == "1.7b":
                check(
                    model,
                    m + "-additional",
                    logs["validation", m + "-additional"],
                    vs["grpo"],
                    vs["rlsd"],
                )
    with (ROOT / "results/steps_reruns.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


if __name__ == "__main__":
    run()

"""Produce a fully offline comparison using only observed vertices and explicitly named controls."""

import csv
import json
from pathlib import Path

from agentmath import series
from co2 import u
from dataeff import synth

ROOT = Path(__file__).resolve().parent / ".cache"


def load(name):
    with (ROOT / "results" / name).open() as f:
        return list(csv.DictReader(f))


def row(t, x, y, z):
    return [int(t), float(x), float(y), float(z)]


def run():
    co = [
        row(
            r["epoch"],
            r["plotted_delta"],
            r["predicted_delta"],
            0.7 + 0.6 * u(4)[int(r["epoch"])] - 0.3 * u(2)[int(r["epoch"])],
        )
        for r in load("co2_points.csv")
        if (r["page"], r["model"], r["method"], r["reference"]) == ("7", "ViT", "CO2", "SlowMo")
    ]
    bad = synth(3, 43)[0]
    de = [
        row(r["step"], r["observed_line"], r["predicted_line"], bad[int(r["step"]) - 1])
        for r in load("dataeff_points.csv")
        if r["metric"] == "reward" and r["method"] == "DEPO" and r["observed_line"]
    ]
    control = series(43)["f"]
    am = [
        row(r["step"], r["plotted_pp"], r["predicted_pp"], control[int(r["step"]) - 1])
        for r in load("agentmath_points.csv")
        if r["panel"] == "f"
    ]
    for arr, tol, expected in [(co, 1e-4, 262), (de, 1e-6, 885), (am, 1e-5, 311)]:
        assert sum(abs(x - y) < tol for t, x, y, z in arr) == expected
        print("plot", len(arr), expected, "wrong", sum(abs(x - z) < tol for t, x, y, z in arr))
    (ROOT / "results/points.json").write_text(
        json.dumps([co, de, am], separators=(",", ":"), allow_nan=False) + "\n"
    )

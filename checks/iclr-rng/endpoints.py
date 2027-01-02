"""Test what Table 1 can and cannot corroborate. Used only the two model rows plotted in Fig 2."""

import csv

from co2 import ROOT, load, names, paths, read


def run():
    d = load("co2/camera.pdf", 7)
    ps = paths("co2/camera.pdf", 7)
    rows = []
    for i, k, ix, iy, base, step, reported in [
        (0, 122, 115, 120, 78, 2, [81.33, 78.43, 79.83, 80.95]),
        (1, 181, 173, 178, 81, 1, [83.64, 81.09, 82.75, 83.38]),
    ]:
        a = read(i)
        for j in range(4):
            x, y = ps[k + j][-1]
            t = (x - d[ix]["rect"].x0) * 2 / (d[ix + 1]["rect"].x0 - d[ix]["rect"].x0) + 290
            value = (d[iy]["rect"].y0 - y) * step / (
                d[iy]["rect"].y0 - d[iy + 1]["rect"].y0
            ) + base
            assert abs(t - 299) < 0.001 and abs(value - a[j, -1]) < 0.0001
            rows.append(
                dict(
                    model="ViT" if i == 0 else "VVT",
                    method=names[j],
                    epoch=299,
                    full=a[j, -1],
                    zoom=value,
                    Table_1_transcribed=reported[j],
                    equal_at_2dp=round(float(value), 2) == reported[j],
                )
            )
    print(
        "Table 1 means coincide at 2 decimals with Fig 2 last point in",
        sum(r["equal_at_2dp"] for r in rows),
        "of 8",
    )
    assert sum(r["equal_at_2dp"] for r in rows) == 7
    with (ROOT / "results/co2_table1.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()

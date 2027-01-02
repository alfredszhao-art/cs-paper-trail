"""Replay the principal seed searches that led to the fixed reconstructions.
Interpolation is for candidate generation only. Final scoring uses original vertices.
"""

import numpy as np
import search_window
from co2 import identify
from discover_scatter import scatter, search2
from grid import interp, on_grid
from progressive import coords
from scan import paths
from search_window import search
from spectral import extract
from srft import srft


def main():
    for name, pg in [("agentmath", 9), ("dataeff", 7)]:
        print("ICLR", name)
        search(interp(on_grid(name + "/camera.pdf", pg)), 0, 0.55)
    print("CO2, differential seed search")
    identify()
    print("STEPS 16 series")
    ps = paths("steps/v2.pdf", 8)
    search({n: -ps[n][:, 1] for a in (82, 116, 154, 188) for n in range(a, a + 8, 2)}, 0.52, 0.77)
    print("Skill-alpha 256-step grid")
    search(interp({135 + i: y for i, y in enumerate(coords(3))}), 0.06, 0.56, rng_kw={"n": 2048})
    print("TokenCast")
    data = {}
    for k, (x, y) in [(k, d.T) for k, d in scatter().items()]:
        data[str(k) + "x"] = x
        data[str(k) + "r"] = y - np.polyval(np.polyfit(x[:128], y[:128], 3), x)
    search2(data)
    print("SRFT green tail after reward grid break")
    src = interp(srft())
    ys = {k: src[k] for k in [34, 15]}
    search(ys, 0.53, 0.79, order=2, rng_kw={"n": 2400})
    generator = search_window.rngs

    def rolling(**kw):
        for lab, v in generator(**kw):
            yield lab, np.convolve(v, np.ones(5) / 5, mode="valid")

    search_window.rngs = rolling
    try:
        search(ys, 0.53, 0.79, order=1, rng_kw={"n": 2400})
    finally:
        search_window.rngs = generator
    print("Spectral regularization, scale 3 and 4 traces")
    search(interp(extract()), 0, 0.55, order=2, rng_kw={"n": 4096})


if __name__ == "__main__":
    main()

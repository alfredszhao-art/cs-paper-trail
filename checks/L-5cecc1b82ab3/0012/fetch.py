"""Read the public validation split and a byte range from the pinned 1QA release."""

import hashlib
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

DATA = Path(__file__).resolve().parent / ".cache" / "data"
DATA.mkdir(parents=True, exist_ok=True)
TRAIN = "https://huggingface.co/datasets/Yewei-Liu/ift_1qa_collection/resolve/dc6ebecb72c90378db1fd3fd6b989cb7016acc27/ift_c1qa.json"
VALID = "https://huggingface.co/datasets/microsoft/ms_marco/resolve/a47ee7aae8d7d466ba15f9f0bfac3b3681087b3a/v2.1/validation-00000-of-00001.parquet"


def hashfile(f):
    with f.open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def fetch(url, name, total, start, stop, expected):
    target = DATA / name
    if target.is_file() and hashfile(target) == expected:
        print("Verified", name, flush=True)
        return
    size = 2 * 1024 * 1024

    def chunk(a):
        b = min(a + size, stop)
        part = DATA / f"{name}-{a}-{b}.piece"
        if part.is_file() and part.stat().st_size == b - a:
            return part
        for delay in [0, 3, 10]:
            time.sleep(delay)
            try:
                with requests.get(
                    url,
                    headers={
                        "Range": f"bytes={a}-{b - 1}",
                        "Accept-Encoding": "identity",
                    },
                    stream=True,
                    timeout=(15, 90),
                ) as r:
                    r.raise_for_status()
                    if (
                        r.status_code != 206
                        or r.headers.get("Content-Range")
                        != f"bytes {a}-{b - 1}/{total}"
                    ):
                        raise ValueError("Host did not provide requested byte interval")
                    raw = r.content
                    if len(raw) != b - a:
                        raise ValueError("Unexpected length")
                    part.write_bytes(raw)
                    return part
            except (requests.RequestException, ValueError) as e:
                if getattr(getattr(e, "response", None), "status_code", None) == 429:
                    time.sleep(60)
        raise RuntimeError("Network error for range beginning at " + str(a))

    with ThreadPoolExecutor(max_workers=6) as pool:
        pieces = list(pool.map(chunk, range(start, stop, size)))
    tmp = DATA / (name + ".tmp")
    with tmp.open("wb") as f:
        for p in pieces:
            f.write(p.read_bytes())
    if hashfile(tmp) != expected:
        tmp.unlink()
        for p in pieces:
            p.unlink()
        raise ValueError("Unexpected SHA-256 for " + name)
    os.replace(tmp, target)
    for p in pieces:
        p.unlink()
    print("Verified", name, flush=True)


if __name__ == "__main__":
    fetch(
        VALID,
        "val2.parquet",
        209628787,
        0,
        209628787,
        "a07a87f483e602f5812573bff45109e5cbd934773c1c364366f176dd791e44d7",
    )
    fetch(
        TRAIN,
        "train.json.part",
        8991460059,
        4240000000,
        4680000000,
        "2affcb368d14cd96724844bc36051949f616de6f65ceb4b2672e096fc022161f",
    )

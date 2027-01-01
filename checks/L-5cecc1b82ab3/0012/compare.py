"""SHINE Table 2, MS MARCO v2.1. Read-only reproduction. No model calls or upstream code execution."""

import csv
import hashlib
import json
import mmap
import os
from collections import Counter, defaultdict
from pathlib import Path

from fetch import hashfile

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"
import numpy as np
import pyarrow.parquet as pq
from datasets import Dataset
from datasets import __version__ as datasets_version

ROOT = Path(__file__).resolve().parent / ".cache"
DATA = ROOT / "data"
START = 4_240_000_000
EXPECTED_SHA = "a07a87f483e602f5812573bff45109e5cbd934773c1c364366f176dd791e44d7"


def prep_answer(s):
    a = s.strip()
    return a[:1].upper() + a[1:]


def strhash(b):
    return hashlib.sha256(b.encode()).hexdigest()


def load():
    assert datasets_version == "4.4.1"
    src = DATA / "val2.parquet"
    with src.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == EXPECTED_SHA
    ds = pq.read_table(src, columns=["query", "query_id", "answers", "passages"])
    assert ds.num_rows == 101093
    # Shuffle only the row numbers. They have the same ordering as the full dataset.
    picks = list(
        Dataset.from_dict({"i": range(len(ds))})
        .shuffle(seed=42)
        .select(range(1000))["i"]
    )
    assert picks == np.random.default_rng(42).permutation(ds.num_rows)[:1000].tolist()
    order = {p: j for j, p in enumerate(picks)}
    selected = {}
    rows = []
    offset = 0
    for batch in ds.to_batches(max_chunksize=1024):
        for item in batch.to_pylist():
            idx = offset
            offset += 1
            if sum(item["passages"]["is_selected"]) == 0 or len(item["answers"]) == 0:
                continue
            q = item["query"].strip()
            c = "\n\n".join(item["passages"]["passage_text"])
            a = item["answers"][0]
            if idx in order:
                selected[len(rows)] = {
                    "index": idx,
                    "query_id": item["query_id"],
                    "sample_index": order[idx],
                    "question": q,
                    "answer": a,
                    "context": c,
                    "n_refs": len(item["answers"]),
                }
            rows.append((q, prep_answer(a), c))
    assert len(rows) == 55578 and offset == ds.num_rows
    assert len(selected) == 543 == len({x["question"] for x in selected.values()})
    return rows, selected


def chunks(path):
    with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
        start = 0
        while True:
            start = mm.find(b'\n  {\n    "contextlen":', start)
            if start == -1:
                break
            end = mm.find(b"\n  },", start)
            if end == -1:
                break
            obj = json.loads(mm[start : end + 4])
            yield START + start + 3, START + end + 4, obj
            start = end + 5


def verify(path, write=False):
    if (
        hashfile(path)
        != "2affcb368d14cd96724844bc36051949f616de6f65ceb4b2672e096fc022161f"
    ):
        raise ValueError("Unexpected training slice")
    rows, selected = load()
    stats = Counter()
    records = []
    matched = 0
    block = []
    by_query = defaultdict(list)
    conditions = (2380, 100)
    query_lookup = {s["question"]: i for i, s in selected.items()}
    previous = None
    for start, stop, s in chunks(path):
        prompt, answer = s["conversations"]
        assert prompt["role"] == "user" and answer["role"] == "assistant"
        q = prompt["content"]
        a = answer["content"]
        ctx = s["context"]
        keep = (
            s["contextlen"] <= conditions[0] and s["conversationlen"] <= conditions[1]
        )
        if q in query_lookup:
            k = query_lookup[q]
            item = selected[k]
            doc = item["context"]
            by_query[k].append((a == prep_answer(item["answer"]), doc in ctx, keep))
        if (matched == 0 and q != rows[0][0]) or matched >= len(rows):
            continue
        assert previous is None or start == previous + 4, (start, previous)
        previous = stop
        eq, ea, ec = rows[matched]
        assert q == eq, (matched, start)
        # Whole ordered source context, at one end or the other of the two-document training input.
        contains = ctx.startswith(ec + "\n\n") or ctx.endswith("\n\n" + ec)
        if matched == 0:
            block.append(start)
        if matched + 1 == len(rows):
            block.append(stop)
        stats["all_rows"] += 1
        stats["all_answer_same"] += int(a == ea)
        stats["all_doc_same"] += int(contains)
        stats["all_length_ok"] += int(keep)
        stats["all_joint_ok"] += int(contains and a == ea and keep)
        if matched in selected:
            ev = selected[matched]
            raw = ev["answer"].strip() == a
            cap = a == ea
            doc = ev["context"] in ctx
            assert contains == doc
            stats["sample"] += 1
            stats["sample_doc"] += int(doc)
            stats["sample_raw"] += int(raw and doc)
            stats["sample_cap"] += int(cap and doc)
            stats["sample_pass"] += int(keep)
            stats["sample_cap_pass"] += int(cap and doc and keep)
            stats["sample_raw_pass"] += int(raw and doc and keep)
            stats["sample_multi_answer"] += int(ev["n_refs"] > 1)
            stats["sample_too_long_doc"] += int(s["contextlen"] > conditions[0])
            stats["sample_too_long_qa"] += int(s["conversationlen"] > conditions[1])
            stats["sample_empty"] += int(not a or not q or not ec)
            records.append(
                {
                    "sample_index": ev["sample_index"],
                    "source_index": ev["index"],
                    "query_id": ev["query_id"],
                    "filtered_index": matched,
                    "train_byte_start": start,
                    "train_byte_stop_exclusive": stop,
                    "contextlen": s["contextlen"],
                    "conversationlen": s["conversationlen"],
                    "question_exact": 1,
                    "first_answer_stripped": int(raw),
                    "first_answer_as_prepared": int(cap),
                    "all_passages_exact": int(doc),
                    "training_length_ok": int(keep),
                    "joint": int(keep and cap and doc),
                    "question_sha256": strhash(q),
                    "first_answer_sha256": strhash(ea),
                    "passages_sha256": strhash(ec),
                }
            )
        matched += 1
    assert len(rows) == matched and len(records) == len(selected)
    assert not stats["sample_empty"]
    assert all(by_query[k] for k in selected)
    stats["sample_any_where_in_slice"] = sum(
        any(a and d and k for a, d, k in l) for l in by_query.values()
    )
    stats["sample_unique_in_slice"] = sum(len(l) == 1 for l in by_query.values())
    if write:
        with open(ROOT / "checks.csv", "w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(
                out, fieldnames=records[0].keys(), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(sorted(records, key=lambda x: x["sample_index"]))
    result = {
        "complete": matched == len(rows),
        "ordered_block_bytes": block,
        "counts": dict(stats),
    }
    if write:
        (ROOT / "counts.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    print(json.dumps(verify(DATA / "train.json.part", write=True), indent=2))

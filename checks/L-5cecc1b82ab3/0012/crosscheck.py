"""Second route: run datasets.shuffle on the actual Parquet file and match by question, ignoring record order."""

import os

os.environ.update(
    HF_DATASETS_OFFLINE="1", HF_HUB_OFFLINE="1", HF_DATASETS_DISABLE_PROGRESS_BARS="1"
)
import collections
import csv
import hashlib
import json
from pathlib import Path

import datasets

from fetch import hashfile

assert datasets.__version__ == "4.4.1"
root = Path(__file__).resolve().parent / ".cache"
assert (
    hashfile(root / "data/val2.parquet")
    == "a07a87f483e602f5812573bff45109e5cbd934773c1c364366f176dd791e44d7"
)
assert (
    hashfile(root / "data/train.json.part")
    == "2affcb368d14cd96724844bc36051949f616de6f65ceb4b2672e096fc022161f"
)
ds = datasets.Dataset.from_parquet(
    str(root / "data/val2.parquet"),
    cache_dir=str(root / "arrowcache"),
    keep_in_memory=False,
)
sample = ds.shuffle(seed=42, keep_in_memory=True).select(range(1000))
ref = {}
for i, record in enumerate(sample):
    passages = record["passages"]
    if sum(passages["is_selected"]) == 0 or not record["answers"]:
        continue
    key = record["query"].strip()
    answers = [a.strip() for a in record["answers"]]
    assert key not in ref
    ref[key] = {
        "i": i,
        "key": key,
        "id": record["query_id"],
        "answers": answers,
        "text": "\n\n".join(passages["passage_text"]),
    }
print("Read", len(ds), len(ref), flush=True)
assert len(ref) == 543
matches = collections.defaultdict(list)
# A complete JSON object starts on an unindented two-space top-level opening brace.
with (root / "data/train.json.part").open("rb") as f:
    collecting = False
    for line in f:
        if line == b"  {\n":
            collecting = True
            row = []
        if not collecting:
            continue
        if line != b"  },\n":
            row.append(line)
            continue
        collecting = False
        x = json.loads(b"".join(row) + b"}")
        user, assistant = x["conversations"]
        if user["content"] not in ref:
            continue
        target = ref[user["content"]]
        a = assistant["content"]
        prepared = [s[:1].upper() + s[1:] for s in target["answers"]]
        matches[target["i"]].append(
            {
                "qid": target["id"],
                "raw": a in target["answers"],
                "first": a == target["answers"][0],
                "case": a in prepared,
                "cap_first": a == prepared[0],
                "doc": target["text"] in x["context"],
                "passed": x["contextlen"] <= 2380 and x["conversationlen"] <= 100,
            }
        )
print(
    "independent exact question-key join",
    len(matches),
    collections.Counter(map(len, matches.values())),
)
stats = collections.Counter()
for values in matches.values():
    for name in ["raw", "first", "case", "cap_first", "doc", "passed"]:
        stats[name] += int(any(el[name] for el in values))
        stats[name + "_passdoc"] += int(
            any(el[name] and el["passed"] and el["doc"] for el in values)
        )
print(dict(stats))
with (root / "checks.csv").open() as f:
    records = list(csv.DictReader(f))
assert len(records) == len(matches) == len(ref)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


by_index = {v["i"]: v for v in ref.values()}
assert set(map(int, (row["sample_index"] for row in records))) == set(by_index)
with (root / "data/train.json.part").open("rb") as src:
    for rec in records:
        a, b = int(rec["train_byte_start"]), int(rec["train_byte_stop_exclusive"])
        src.seek(a - 4240000000)
        point = json.loads(src.read(b - a))
        target = by_index[int(rec["sample_index"])]
        prompt, completion = [entry["content"] for entry in point["conversations"]]
        assert prompt == target["key"] and sha(prompt) == rec["question_sha256"]
        assert sha(completion) == rec["first_answer_sha256"]
        assert (
            target["text"] in point["context"]
            and sha(target["text"]) == rec["passages_sha256"]
        )
        assert point["contextlen"] == int(rec["contextlen"]) and point[
            "conversationlen"
        ] == int(rec["conversationlen"])
        assert target["answers"][0].casefold() == completion.casefold()
for r in records:
    hit = matches[int(r["sample_index"])]
    assert any(
        str(h["qid"]) == r["query_id"]
        and h["first"] == int(r["first_answer_stripped"])
        and h["doc"] == int(r["all_passages_exact"])
        and h["cap_first"] == int(r["first_answer_as_prepared"])
        and h["passed"] == int(r["training_length_ok"])
        for h in hit
    )
print("All per-item tests agree for the 543 selected rows")
(root / "crosscheck.json").write_text(json.dumps(stats, indent=2) + "\n")

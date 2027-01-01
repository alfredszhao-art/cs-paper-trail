"""Look up the cited Retraction Watch records in the dated Crossref CSV."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA256 = "35f28c91773431a1787664665229941ca1836b477a7dc513b072de4c3f976626"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    path = ap.parse_args().csv
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != SHA256:
        raise SystemExit("文件与所引固定快照不符，请核对版本。")
    cases = json.loads((ROOT / "_site/data/cases.json").read_text())
    pending = {str(r["record"]): r for r in cases if "record" in r}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            item = pending.pop(row["Record ID"], None)
            if not item:
                continue
            if (item["paper"] != "https://doi.org/" + row["OriginalPaperDOI"]
                    or item["title"] != row["Title"]
                    or row["RetractionNature"] != "Retraction"):
                raise SystemExit(f"{item['id']} 记录与快照不符")
            print(item["id"], row["Record ID"], row["RetractionDOI"], row["Reason"])
    if pending:
        raise SystemExit(f"找不到 {list(pending)}")


if __name__ == "__main__":
    main()

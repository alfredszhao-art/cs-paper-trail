"""Produce a compact work list and stable entry points for public discussions."""
import json
import re
from io import BytesIO
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .leads import review_priority


def review_zip(folder):
    """Package only named public files, never the working directory or a symlink."""
    manifest = folder / "bundle.txt"
    if any(p.is_symlink() for p in (manifest, folder, folder.parent, folder.parent.parent)):
        raise ValueError(f"Unexpected symlink in {folder}")
    names = manifest.read_text(encoding="utf-8").splitlines()
    if "README.md" not in names or len(names) != len(set(names)):
        raise ValueError(f"Expected README.md and distinct filenames in {manifest}")
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for name in sorted(names):
            path = folder / name
            if not re.fullmatch(r"[A-Za-z0-9_][\w.-]*\.(md|py|txt|csv|json|cjs|js|R)", name) or path.is_symlink():
                raise ValueError(f"Invalid public attachment in {manifest}")
            # A fixed timestamp keeps build --check stable across runs.
            archive.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)
    return buf.getvalue()


def index_reviews(cases, papers, root):
    """Join public Issue numbers to their records. No issue bodies or executable imports."""
    records = {r["id"]: r for r in [*cases, *papers]}
    reviews = {}
    snapshot = root / ".cache/papertrail/reports.tsv"
    if snapshot.is_file():
        for line in snapshot.read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(r"([1-9]\d{0,14})\t\[PaperTrail report\] ([A-Za-z0-9-]+)", line)
            if match and match[2] in records:
                reviews[int(match[1])] = match[2]
    bundles = set()
    for manifest in sorted((root / "checks").glob("*/*/bundle.txt")):
        folder = manifest.parent
        key = folder.parent.name
        if key not in records or not re.fullmatch(r"[0-9]{4,15}", folder.name):
            raise ValueError(f"Unknown paper or review in {folder}")
        number = int(folder.name)
        if not number or folder.name != f"{number:04}" or reviews.setdefault(number, key) != key:
            raise ValueError(f"Review number mismatch in {folder}")
        bundles.add(number)
        yield f"checks/{key}/{number:04}.zip", review_zip(folder)
    for record in records.values():
        record.pop("review_issues", None)
    for number, key in sorted(reviews.items(), reverse=True):
        records[key].setdefault("review_issues", []).append({"number": number, "bundle": number in bundles})


def workload(report):
    """Suggest a starting point. Never infer required hardware or a verdict."""
    if report.get("focus") == "reconstruction":
        return "cpu"
    source = urlsplit(report["url"])
    if ((source.hostname == "github.com" and re.fullmatch(r"/[^/]+/[^/]+/issues/\d+/?", source.path)
         and "复现" in report.get("topic", "")) or
            (source.hostname == "huggingface.co" and source.path.startswith("/spaces/"))):
        return "gpu"
    if source.hostname in {"github.com", "www.sri.inf.ethz.ch", "reprocheck.com"} or any(
        word in report.get("topic", "") for word in ("引文", "参考文献", "图表", "数据划分")
    ):
        return "cpu"
    return "read"


def participation(cases, papers):
    """Keep linked lead IDs addressable, but never allocate an archived lead."""
    records = []
    for row in [*cases, *papers]:
        item = {k: row[k] for k in ("id", "title", "venue", "year", "paper")}
        if row.get("review_issues"):
            item["review_issues"] = row["review_issues"]
        if "reports" in row:
            # A generic scan is often imported before a specific result or correction.
            report = max(row["reports"], key=review_priority)
            item.update(source=report["url"], topic=report.get("topic") or report["source"])
            if report.get("focus"):
                item["focus"] = report["focus"]
                if report["focus"] in ("reconstruction", "evaluation"):
                    item["lead"] = {k: report[k] for k in ("locator", "note", "links") if k in report}
            if row.get("case_id"):
                item["case_id"] = row["case_id"]
            else:
                item["work"] = workload(report)
        else:
            item.update(source=next(s["url"] for s in row["sources"] if s["id"] == "main"),
                        topic=row["kind"])
        records.append(item)
    return json.dumps(records, ensure_ascii=False, separators=(",", ":")) + "\n"

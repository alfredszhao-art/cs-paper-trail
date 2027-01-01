"""Produce a compact work list and stable entry points for public discussions."""
import json
import re
from urllib.parse import urlsplit


def workload(report):
    """Suggest a starting point. Never infer required hardware or a verdict."""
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
        if "reports" in row:
            report = row["reports"][0]
            item.update(source=report["url"], topic=report.get("topic") or report["source"])
            if row.get("case_id"):
                item["case_id"] = row["case_id"]
            else:
                item["work"] = workload(report)
        else:
            item.update(source=next(s["url"] for s in row["sources"] if s["id"] == "main"),
                        topic=row["kind"])
        records.append(item)
    return json.dumps(records, ensure_ascii=False, separators=(",", ":")) + "\n"

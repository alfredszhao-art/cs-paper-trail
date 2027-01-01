"""Build the AI Connection reading view from the catalog, without a second paper list."""
import json
import re

from .catalog import ROOT, timestamp
from .validate import require, url

REPORT = "https://archive.org/download/ai-connection-1-265/AI-Connection-1-265.pdf#page="


def connection_rows(cases, papers):
    by_id = {c["id"]: c for c in cases}
    rows = []
    for p in papers:
        report = next((r for r in p["reports"] if r["url"].startswith(REPORT)), None)
        if not report:
            continue
        case = by_id.get(p["case_id"], {})
        info = report.get("paper_info", {})
        byline = p.get("byline", {})
        authors = info.get("authors") or byline.get("authors")
        source = byline.get("source", p["paper"])
        if not authors:
            authors = next((r["paper_info"]["authors"] for r in p["reports"] if "paper_info" in r), [])
        # Do not inherit the authors of a different paper in a multi-paper case.
        if not authors and case.get("paper") == p["paper"] and case.get("authors"):
            authors = case["authors"]
            source = next(s["url"] for s in case["sources"] if s["id"] == case["authors_source"])
        alternate = info.get("preprint_byline")
        if alternate:
            url(alternate["source"])
            names = alternate["authors"]
            require(isinstance(names, list) and names and all(isinstance(a, str) and a.strip() for a in names),
                    "请提供预印本的完整署名表")
        figure = next((link for link in report["links"] if re.fullmatch(r"报告合作图 \d+", link["label"])), None)
        earlier = any(r.get("recorded_at") and timestamp(r["recorded_at"]) < timestamp(report["recorded_at"])
                      for r in p["reports"])
        rows.append({
            "page": int(report["url"].removeprefix(REPORT)),
            "group": figure["label"].split()[-1] if figure else "",
            "figure": figure["url"] if figure else None,
            "id": p["case_id"] or p["id"], "title": p["title"], "paper": p["paper"],
            "venue": f'{p["venue"]} {p["year"]}', "authors": authors, "source": source, "alternate": alternate,
            "kind": "档案" if case else "补充" if earlier else "新增",
            **{k: report[k] for k in ("topic", "note", "locator", "url", "links")},
        })
    return sorted(rows, key=lambda r: r["page"])


def connection_page(cases, papers):
    rows = connection_rows(cases, papers)
    template = (ROOT / "website/ai-connection.html").read_text(encoding="utf-8")
    # JSON in a script element must not contain a literal closing tag.
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("__RECORDS__", data)

"""Index public paper leads without changing evidence or assigning case numbers."""
import hashlib
import re
import unicodedata
from urllib.parse import urlencode, urlsplit

import yaml

from .catalog import ROOT, timestamp
from .progress import forum_id
from .validate import fields, require, url


# The order selects a starting point for a review, never a verdict on the paper.
PRIORITY_FOCUS = ("evaluation", "reconstruction")
# A human question must be explicitly attributed. Assignment focus is independent.
REPORT_TYPES = ("concern", "notice", "discussion", "tool")
REVIEW_FOCUS = ("references", "general", *PRIORITY_FOCUS)


def review_priority(report):
    focus = report.get("focus", "general")
    return REVIEW_FOCUS.index(focus), focus in PRIORITY_FOCUS and bool(report.get("links"))


def title_key(title):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", title).casefold())


def paper_key(link):
    key = link.split("#", 1)[0].rstrip("/")
    if urlsplit(key).hostname == "doi.org":
        return key.casefold()
    if urlsplit(key).hostname == "arxiv.org":
        return re.sub(r"(?:v[0-9]+)?(?:\.pdf)?$", "", key.replace("/pdf/", "/abs/"))
    return key


def records(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for item in data.get("papers", [data]):
        row = {**data.get("defaults", {}), **item}
        fields(row, "title paper url")
        for key in ("paper", "url", "overview"):
            if key in row:
                url(row[key])
        for extra in row.get("links", []):
            fields(extra, "url label")
            url(extra["url"])
        if urlsplit(row["url"]).hostname == "stlin256.github.io" and "/paper-broadside/" in row["url"]:
            fields(row, "claim source")
            pir = re.search(r"/(PIR-\d{4}-\d+)/?", row["url"])
            require(pir and pir[1] in row["source"] and row.get("links"), "请署名 PIR 编号并附原始证据")
        if "credit" in row:
            value = row["credit"]
            require(isinstance(value, str) and len(value) <= 80 and len(value.splitlines()) <= 1,
                    "贡献者署名需为 80 字符内的单行文本")
        if "report_type" in row:
            require(row["report_type"] in REPORT_TYPES, "Unknown report_type")
        if row.get("report_type") == "concern":
            fields(row, "source topic note")
        if "focus" in row:
            require(row["focus"] in REVIEW_FOCUS, "Unknown review focus")
        if "claim" in row:
            fields(row, "claim")
        if "publication_status" in row:
            fields(row, "source note recorded_at")
            require(row["publication_status"] in ("retracted", "withdrawn", "replaced") and row.get("venue")
                    and type(row.get("year")) is int and "claim" not in row
                    and row.get("report_type", "notice") == "notice",
                    "会议出版变动须注明会议、年份和出版依据，不能绑定某项质疑")
        if "paper_info" in row:
            info = row["paper_info"]
            authors = info.get("authors")
            require(isinstance(authors, list) and authors and all(
                isinstance(name, str) and name.strip() for name in authors
            ), "请按论文署名顺序填写 authors")
            for name, profile in info.get("profiles", {}).items():
                require(name in authors and isinstance(profile, str) and
                        re.fullmatch(r"[A-Za-z0-9_-]+", profile), "请使用署名作者对应的 Scholar ID")
        if row.get("recorded_at"):
            timestamp(row["recorded_at"])
        yield row


def identifier(link):
    forum = forum_id(link)
    return "openreview:" + forum if forum else paper_key(link)


def load_leads(cases, directory=ROOT / "leads"):
    by_url, by_title, reviewed = {}, {}, {}
    for case in cases:
        if "claim" in case:
            reviewed[(identifier(case["paper"]), case["claim"]["id"])] = case["id"]
        for link in [case["paper"], case["acceptance"]["url"], *case["related"]]:
            by_url[paper_key(link)] = case["id"]
        for title in [case["title"], *case["title"].split(" / "), *(p["title"] for p in case["links"])]:
            by_title[title_key(title)] = case["id"]

    papers, aliases = {}, {}
    for path in sorted(directory.glob("*.yaml")):
        for r in records(path):
            original, title = paper_key(r["paper"]), title_key(r["title"])
            if "claim" in r:
                # Never let a title alias or another report about this paper promote a PIR.
                identity = (identifier(r["paper"]), r["claim"])
                key = "claim:" + "\0".join(identity)
                case_id = r.get("case_id")
                if case_id:
                    require(reviewed.get(identity) == case_id, "论文标识和疑点须与指定档案同时相符")
            else:
                key = aliases.get(original) or aliases.get(title) or original
                aliases[title] = aliases[original] = key
                case_id = by_url.get(original) or by_title.get(title)
            if key not in papers:
                papers[key] = {
                    "id": "L-" + hashlib.sha256(key.encode()).hexdigest()[:12],
                    "title": r["title"], "paper": r["paper"],
                    "venue": r.get("venue"), "year": r.get("year"),
                    "case_id": None, "status": "unverified",
                    "reports": [], "updated_at": None,
                }
            entry = papers[key]
            if r.get("publication_status") or any(x.get("publication_status") for x in entry["reports"]):
                require(original == paper_key(entry["paper"]) or
                        (entry["venue"], entry["year"]) == (r.get("venue"), r.get("year")),
                        "同名论文的会议或年份不同，请核对撤稿版本")
            entry["case_id"] = entry["case_id"] or case_id
            if any(report["url"] == r["url"] for report in entry["reports"]):
                continue
            report = {k: r[k] for k in ("url", "topic", "focus", "claim", "note", "locator", "overview", "links",
                                        "recorded_at", "credit", "publication_status")
                      if r.get(k)}
            report["report_type"] = r.get("report_type", "notice" if r.get("publication_status") else "discussion")
            report["source"] = r.get("source") or urlsplit(r["url"]).hostname
            if "paper_info" in r:
                # Keep the title of the source version even when the case groups multiple papers.
                query = urlencode({"q": '"' + r["title"] + '"'})
                report["paper_info"] = {**r["paper_info"],
                                        "scholar_url": "https://scholar.google.com/scholar?" + query}
            entry["reports"].append(report)
            at = r.get("recorded_at")
            if at and (not entry["updated_at"] or timestamp(at) > timestamp(entry["updated_at"])):
                entry["updated_at"] = at
    # A notice describes the published version, never the merits of a report.
    # Linked cases retain their own source-backed timeline and disposition.
    for paper in papers.values():
        # Preserve task order independently of the source highlighted in search.
        paper["reports"].sort(key=review_priority, reverse=True)
        types = {report["report_type"] for report in paper["reports"]}
        paper["lead_type"] = next(kind for kind in REPORT_TYPES if kind in types)
        if not paper["case_id"]:
            outcomes = {r["publication_status"] for r in paper["reports"] if "publication_status" in r}
            require(len(outcomes) <= 1, f"{paper['id']} 出版状态冲突，请核对版本和来源")
            if outcomes:
                paper["resolution"] = outcomes.pop()
    return list(papers.values())

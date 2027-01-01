"""One offline-capable explorer. The report index never supplies main catalog rows."""
import csv
import io
import json
from urllib.parse import urlsplit

from .catalog import ROOT, SITE
from .connection import REPORT
from .surveys import load_surveys, survey_csv, survey_records
from .validate import fields, require, url

KINDS = {
    "conference": "有会议录用依据", "journal": "期刊",
    "withdraw": "撤回投稿", "reject": "拒稿（含初筛）", "preprint": "按预印本列出",
}


def byline(row):
    info = next((r["paper_info"] for r in row.get("reports", [])
                 if r.get("paper_info", {}).get("authors")), {})
    return row.get("authors") or info.get("authors") or row.get("byline", {}).get("authors", [])


def catalog_records(cases, papers):
    """A case may cover multiple papers. Only attribute its own byline to the case."""
    groups = {c["id"]: [c] for c in cases}
    for p in papers:
        groups.setdefault(p["case_id"] or p["id"], []).append(p)
    for key, rows in groups.items():
        r = rows[0]
        reports = [ref for row in rows for ref in row.get("reports", [])]
        topics = [r.get("kind")] + [ref["topic"] for ref in reports]
        sources = [ref["url"] for ref in reports]
        sources += [s["url"] for s in r.get("sources", []) if s["role"] == "report"]
        links = [link["url"] for ref in reports for link in ref.get("links", [])]
        repos = set()
        for address in [*sources, *links, r["paper"]]:
            parts = urlsplit(address)
            path = parts.path.strip("/").split("/")
            if parts.hostname == "github.com" and len(path) >= 2:
                repos.add("/".join(path[:2]).removesuffix(".git"))
        authors = next((byline(row) for row in rows if row["paper"] == r["paper"] and byline(row)), [])
        yield dict(id=key, t=r["title"], v=f"{r['venue']} {r['year']}", p=r["paper"], a=authors,
                   forum=r.get("forum"), arxiv=r.get("arxiv"), proceedings=r.get("proceedings"),
                   doi=r.get("doi"), topics=list(dict.fromkeys(filter(None, topics))), src=list(dict.fromkeys(sources)),
                   repo=sorted(repos), aliases=[p["id"] for p in rows[1:]], ref=SITE + "?lang=zh&case=" + key)


def report_records(papers):
    """Join by report page, keeping the original report identity keys separate from names."""
    index = json.loads((ROOT / "sources/ai-connection-1.json").read_text(encoding="utf-8"))
    require([p["page"] for p in index] == list(range(47, 312)), "AI Connection 1 报告页码缺失或重复")
    matches = {}
    for paper in papers:
        for ref in paper["reports"]:
            if ref["url"].startswith(REPORT):
                page = int(ref["url"].removeprefix(REPORT))
                key = paper["case_id"] or paper["id"]
                require(matches.setdefault(page, key) == key, f"报告第 {page} 页关联多个主目录条目")
    identities = {}
    for item in index:
        page = item["page"]
        fields(item, "title venue area topic locator paper")
        for link in [item["paper"], *item["references"]]:
            url(link)
        group = item["group"]
        require(group is None or group in range(1, 16), "未知报告图号")
        require(item["kind"] in KINDS, "未知报告类别")
        require(item["byline"], f"报告第 {page} 页缺少署名索引")
        ids, authors = zip(*item["byline"])
        for identity, name in item["byline"]:
            require(isinstance(identity, int) and isinstance(name, str) and name.strip()
                    and identities.setdefault(identity, name) == name, f"报告第 {page} 页署名索引冲突")
        require(len(ids) == len(set(ids)), "同一页署名编号重复")
        yield dict(id=f"R{page}", t=item["title"], v=item["venue"], p=item["paper"], a=authors,
                   ident=ids, topics=[item["area"], item["topic"]], loc=item["locator"],
                   src=item["references"], repo=[], ref=REPORT + str(page), group=group,
                   pg=page, main=matches.get(page), cat="in" if page in matches else item["kind"])
    require(set(identities) == set(range(1, 1851)), "AI Connection 1 署名索引不完整")


def report_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["条目", "PDF 页", "题名", "报告所列版本", "本次归类", "合作图", "报告署名索引（非署名顺序）",
                     "报告分类（待核）", "原文位置", "论文", "报告定位", "相关材料", "PaperTrail 记录"])
    for r in rows:
        record = SITE + "?lang=zh&case=" + r["main"] if r["main"] else ""
        values = [r["pg"] - 46, r["pg"], r["t"], r["v"], "主目录已收" if record else KINDS[r["cat"]],
                  r["group"] or "", " | ".join(r["a"]), " · ".join(r["topics"]), r["loc"], r["p"],
                  r["ref"], " | ".join(r["src"]), record]
        writer.writerow("'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s for s in map(str, values))
    return "\ufeff" + buf.getvalue()


def trail_files(cases, papers, flags=None):
    report = list(report_records(papers))
    yield "data/ai-connection-1.csv", report_csv(report)
    items = load_surveys()
    surveys = list(survey_records(items, report))
    for item in surveys:
        if notices := (flags or {}).get(item["id"][2:]):
            item["notices"] = notices
            item["status"] = [*item["status"], *("待核 · " + n["source"] + " · " + n["label"] for n in notices)]
    yield "data/cs-surveys.csv", survey_csv(items)
    yield "data/cs-surveys.json", json.dumps(items, ensure_ascii=False, separators=(",", ":")) + "\n"
    # Keep the exported HTML editable offline, with the same CSS, JS and data as the site.
    data = [*catalog_records(cases, papers), *report, *surveys]
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = (ROOT / "website/trails.html").read_text(encoding="utf-8")
    for kind in ("css", "js"):
        content = (ROOT / f"website/trails.{kind}").read_text(encoding="utf-8")
        template = template.replace("__" + kind.upper() + "__", content)
    yield "trails.html", template.replace("__DATA__", payload)

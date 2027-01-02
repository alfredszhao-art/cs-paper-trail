"""Build the separate SRI source archive. Submission status never promotes a catalog record."""
import csv
import json
import re
from collections import defaultdict
from html import escape
from io import StringIO

from .catalog import ROOT, SITE
from .validate import require, url

SOURCE = ROOT / "sources/eth-sri"
STATUS = {
    "Accepted": "录用", "Withdrawn*": "SRI 报告后撤回", "Withdrawn": "撤回",
    "Rejected": "拒稿", "Desk Rejected": "初筛拒稿", "Removed from OpenReview": "OpenReview 已移除",
}


def link(label, href):
    if not href.startswith(("./?", "#")):
        url(href)
    return f'<a href="{escape(href)}">{escape(label)}</a>'


def sri_files(cases, leads):
    text = (SOURCE / "index.json").read_text(encoding="utf-8")
    data = json.loads(text)
    src, details, papers = data["source"], data["findings"], data["papers"]
    files = (SOURCE / "SHA256SUMS").read_text(encoding="utf-8")
    manifest = {line.split("  ", 1)[1] for line in files.splitlines()}
    archive = src["fork"] + "/blob/" + src["revision"] + "/"
    groups = defaultdict(list)
    by_id = {}
    for p in papers:
        key = p["forum"]
        require(re.fullmatch(r"[A-Za-z0-9_-]+", key) and key not in by_id, "Duplicate or invalid SRI ID")
        require(bool(p.get("case")) != bool(p.get("flags")), f"SRI record needs a case or flags: {key}")
        if p.get("case"):
            require(p["case"] in details, f"Missing SRI report: {key}")
        by_id[key] = p
        groups[p.get("case", key)].append(p)
    require(all(key in by_id and by_id[key].get("case") == key for key in details), "Orphan SRI report")

    catalog = {}
    dossiers = {item["id"]: item for item in cases}
    for item in [*leads, *cases]:
        key = item.get("forum")
        if key in by_id and item["venue"] == "ICLR" and item["year"] == by_id[key]["year"]:
            catalog[key] = item.get("case_id") or item["id"]
            owner = dossiers.get(catalog[key], item)
            forums = owner.setdefault("sri", [])
            if key not in forums:
                forums.append(key)

    out = StringIO()
    writer = csv.writer(out)
    writer.writerow(["年份", "投稿号", "OpenReview ID", "题名", "SRI 原表状态", "问题类型", "原报告分组",
                     "SRI 问题摘要或定位", "SRI 附注转述", "附注链接", "原文", "备份", "图证备份", "论文", "站内详情"])
    cards = []
    categories = set()
    order = [*details, *(k for k in groups if k not in details)]
    for key in order:
        members = sorted(groups[key], key=lambda p: p["forum"] != key)
        main = members[0]
        case = details.get(key)
        info = case or main
        if case:
            kinds = [case["category"]]
            summary = case["summary"]
            original = src["url"] + "#case-" + key
            backup = archive + src["report"] + "#L" + str(case["line"])
        else:
            kinds = [flag["category"] for flag in main["flags"]]
            summary = "。".join(f'{f["category"]} · {f["location"]}' for f in main["flags"])
            original = src["url"] + "#search"
            backup = archive + src["table"]
        categories.update(kinds)
        note, refs = info.get("note", ""), info.get("links", [])
        figures = [src["assets"] + key + "/" + name for name in info.get("figures", [])]
        require(set(figures) <= manifest, f"Unarchived SRI attachment: {key}")
        badges = " · ".join(kinds)
        cap = "逐案分析" if case else "检索表标记"
        heading = (case["name"] + " · " if case else "") + cap
        contents = [f'<p class="overline">{escape(heading)}　{escape(badges)}</p>']
        for paper in members:
            fid = paper["forum"]
            year, number, title = paper["year"], paper["number"], paper["title"]
            paper_url = "https://openreview.net/forum?id=" + fid
            local = "./?lang=zh&case=" + catalog[fid] if fid in catalog else ""
            review = link("站内详情", local) if local else ""
            contents.append(f'<section id="{fid}" data-status="{escape(paper["status"])}">'
                            f'<h2>{link(title, paper_url)}</h2><span>ICLR {year} · #{number} · '
                            f'{STATUS[paper["status"]]} · {link(fid, "#" + fid)}</span> {review}</section>')
            fields = [year, number, fid, title, paper["status"], badges, paper.get("case", ""),
                      summary, note, " ".join(refs), original, backup, " ".join(archive + p for p in figures),
                      paper_url, SITE + local[2:] if local else ""]
            writer.writerow(["'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v
                             for v in fields])
        contents.append("<p>" + escape(summary) + "</p>")
        if note:
            contents.append('<p class="note">附注　' + escape(note) + "</p>")
        links = [link("SRI 原文" if case else "SRI 检索", original),
                 link("原文备份" if case else "原表备份", backup)]
        links.extend(link("图证 " + str(i), archive + name) for i, name in enumerate(figures, 1))
        links.extend(link("后续讨论" if href.endswith("/Agent-Reflex/issues/9") else "附注来源 " + str(i), href)
                     for i, href in enumerate(refs, 1))
        tag = "detail" if case else "brief"
        cards.append(f'<article data-kind="{tag}" data-year="{main["year"]}" '
                     f'data-topic="{escape("|".join(kinds))}">' + "".join(contents)
                     + '<div class="refs">' + "".join(links) + "</div></article>")

    def options(items):
        return "".join(f'<option value="{escape(str(k))}">{escape(str(v))}</option>' for k, v in items)

    years = sorted({p["year"] for p in papers}, reverse=True)
    template = (ROOT / "website/eth-sri.html").read_text(encoding="utf-8")
    context = {"COUNT": len(papers), "DETAILED": len(details),
               "COVERED": sum(bool(p.get("case")) for p in papers),
               "FIGURES": sum(len(f["figures"]) for f in details.values()),
               "TOPICS": options((v, v) for v in sorted(categories)), "STATUSES": options(STATUS.items()),
               "YEARS": options((v, v) for v in years), "CARDS": "\n".join(cards),
               "DATE": escape(src["captured"]), "TAG": escape(src["fork"] + "/tree/" + src["tag"]),
               "AUTHORS": escape("、".join(src["authors"])), "ORIGINAL": escape(src["url"])}
    yield "eth-sri.html", re.sub(r"__([A-Z]+)__", lambda m: str(context[m[1]]), template)
    yield "data/eth-sri.json", text
    yield "data/eth-sri.csv", "\ufeff" + out.getvalue()
    yield "data/eth-sri-SHA256SUMS.txt", files
    for name in ("eth-sri.css", "eth-sri.js"):
        yield "website/" + name, (ROOT / "website" / name).read_text(encoding="utf-8")

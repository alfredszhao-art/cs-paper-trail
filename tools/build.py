"""Check the bibliography and render Markdown from data/cases.json (Python 3.10+)."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/alfredszhao-art/cs-paper-trail/issues/new"
SUBMIT = BASE + "?template=report.yml"
GROUPS = {
    "正式处理": ("decisions", "出版方、会议、预印本平台或调查机构已有处理记录。请按每条写明的机构和范围理解。"),
    "作者确认": ("responses", "作者确认了具体问题或实现差异。部分回应由调查方转述，文中已标明。"),
    "独立复核": ("studies", "有研究者给出过逐项对照、复算或重测。评测工具的缺陷、数据污染和比较条件变化都不能直接归因于原作者。"),
    "待复核": ("code", "公开代码中存在值得核对的路径。是否用于论文主表、是否有额外评测步骤以及对分数的影响仍需日志或复测。"),
    "投稿": ("submissions", "只涉及公开投稿。以下记录均来自 ETH Zürich SRI 的逐案分析，未查到录用依据。状态以首篇投稿为准，关联稿件的结局可能不同。拒稿或撤回原因不能从处理结果倒推。"),
}
MANDATORY = "id title venue year status kind finding limit source evidence paper".split()


def group(row):
    return "投稿" if row.get("track") == "投稿" else row["status"]


def location(row):
    return f"cases/{GROUPS[group(row)][0]}.md#{row['id'].lower()}"


def validate(rows):
    ids, papers, titles = set(), set(), set()
    for r in rows:
        key = r.get("id", "?")
        if any(not r.get(k) for k in MANDATORY):
            raise ValueError(f"{key} 缺字段")
        if not re.fullmatch(r"C[0-9]{3,}", key) or key in ids:
            raise ValueError(f"编号无效或重复 {key}")
        ids.add(key)
        if r["status"] not in GROUPS or r["status"] == "投稿" or not isinstance(r["year"], int):
            raise ValueError(f"{key} 证据类型或年份无效")
        if group(r) == "投稿" and not r.get("outcome"):
            raise ValueError(f"{key} 缺少投稿状态")
        title = re.sub(r"[^\w]", "", r["title"].casefold())
        if not title or title in titles:
            raise ValueError(f"标题重复或为空 {key}")
        titles.add(title)
        originals = [r["paper"], *r.get("related", [])]
        for url in originals:
            canon = url.split("#")[0].rstrip("/")
            if canon in papers:
                raise ValueError(f"请合并同一论文的多条线索 {key} {canon}")
            papers.add(canon)
        urls = originals + [r[k] for k in ("evidence", "response", "code") if k in r]
        for url in urls + list(r.get("discussion", {}).values()):
            if urlsplit(url).scheme != "https" or not urlsplit(url).hostname or re.search(r"\s", url):
                raise ValueError(f"{key} 网址格式有误 {url}")
        if r.get("check") and not (ROOT / r["check"]).is_file():
            raise ValueError(f"{key} 缺少复核脚本")


def entry(r):
    key = r["id"]
    meta = " · ".join(str(r[k]) for k in ("venue", "year", "track", "outcome", "kind") if k in r)
    links = [f"[{r['source']}]({r['evidence']})"]
    for field, label in (("code", "代码现场"), ("response", "回应或更正")):
        if r.get(field):
            links.append(f"[{label}]({r[field]})")
    for i, url in enumerate(r.get("related", []), 1):
        links.append(f"[关联原文 {i}]({url})")
    for label, url in r.get("discussion", {}).items():
        links.append(f"[{label}]({url})")
    if r.get("check"):
        links.append(f"[复算脚本](../{r['check']})")
    links.append(f"[补证或纠错]({BASE}?template=correction.yml&title={key}+)")
    return [f"### {key}", "", f"**{meta}**", "", f"[{r['title']}]({r['paper']})",
            "", r["finding"], "", f"> {r['limit']}", "", " · ".join(links), "", "---", ""]


def render(rows):
    groups, venues = defaultdict(list), defaultdict(list)
    for r in rows:
        groups[group(r)].append(r)
        venues[r["venue"]].append(r)
    counts = Counter(group(r) for r in rows)
    idx = ["# 按会议查论文", "", f"[首页](README.md) · [提交线索]({SUBMIT}) · [数据](data/cases.json)",
           "", f"共 {len(rows)} 个事件。按标题、方法名或编号用页面搜索。点击标题查看原始证据、回应及局限。", ""]
    order = sorted(venues, key=lambda v: (-len(venues[v]), v))
    idx += [" · ".join(f"[{v} {len(venues[v])}](#{v.lower()})" for v in order), ""]
    for venue in order:
        idx += [f"## {venue}", "", "| 年份 | 分类 | 论文与证据 |", "| --- | --- | --- |"]
        for r in sorted(venues[venue], key=lambda r: (group(r) == "投稿", -r["year"], r["id"])):
            title = r["title"].replace("|", "&#124;")
            label = "投稿 · " + r["outcome"] if group(r) == "投稿" else r["status"]
            idx.append(f"| {r['year']} | {label} | [{r['id']} · {title}]({location(r)}) · {r['kind']} |")
        idx.append("")
    yield "INDEX.md", idx
    for label, (filename, note) in GROUPS.items():
        page = [f"# {label} · {counts[label]}", "", "[首页](../README.md) · [按会议查找](../INDEX.md) · [收录规则](../CONTRIBUTING.md)", "", note, ""]
        for r in groups[label]:
            page.extend(entry(r))
        yield f"cases/{filename}.md", page
    stats = [f"<!-- counts -->", f"首批 **{len(rows)} 个事件**，覆盖 **{len(venues)} 个会议**。", "",
             "| 证据与范围 | 事件数 |", "| --- | ---: |"]
    labels = ["正式处理", "作者确认具体问题", "独立复核", "公开代码待复核", "未查到录用依据的投稿，单列"]
    for g, label in zip(GROUPS, labels):
        stats.append(f"| [{label}](cases/{GROUPS[g][0]}.md) | {counts[g]} |")
    stats.append("<!-- /counts -->")
    readme = (ROOT / "README.md").read_text()
    out, n = re.subn(r"<!-- counts -->.*?<!-- /counts -->", "\n".join(stats), readme, flags=re.S)
    if n != 1:
        raise ValueError("README.md 需要一处 counts 标记")
    yield "README.md", out.splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify tracked Markdown without writing")
    args = parser.parse_args()
    rows = json.loads((ROOT / "data/cases.json").read_text())
    validate(rows)
    for path, lines in render(rows):
        dst = ROOT / path
        content = "\n".join(lines).rstrip() + "\n"
        if args.check:
            if not dst.exists() or dst.read_text() != content:
                sys.exit(f"{path} 有变动，请运行 python3 tools/build.py")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content)
    print(len(rows), "events", dict(Counter(group(r) for r in rows)))


if __name__ == "__main__":
    main()

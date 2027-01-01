"""Offline structural checks. No fetching evidence or executing attachments."""
import re
from urllib.parse import urlsplit

from .catalog import ROOT, ROLES, timestamp

ACCEPTANCE_KINDS = {"论文集", "会议日程", "录用名单", "会议书目", "录用记录"}
EXCLUDED_TRACKS = {"投稿", "演示", "预印本", "未录用", "拒稿", "撤回未录用"}
NEW_ID = re.compile(r"PT-([0-9]{4})-I([1-9][0-9]*)")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, keys):
    for k in keys.split():
        require(isinstance(obj.get(k), str) and obj[k].strip(), f"缺少文本字段 {k}")


def url(value):
    u = urlsplit(value)
    require(u.scheme == "https" and u.hostname and not re.search(r"\s", value),
            f"请使用 HTTPS 链接 {value}")
    return u.hostname


def validate_row(r, tax):
    fields(r, "id title paper venue kind finding limit evidence_level resolution impact added_at")
    key = r["id"]
    year = timestamp(r["added_at"]).year
    require(r["path"] == f"cases/{year}/{key}", "目录、编号和首次收录年份须一致")
    match = NEW_ID.fullmatch(key)
    if match:
        require(int(match[1]) == year and "legacy_id" not in r, "新编号须与归档年一致且不设旧编号")
    else:
        require(re.fullmatch(r"PT-2026-[0-9]{4}", key) and
                int(key[-4:]) in {*range(1, 62), *range(101, 109)} - {9}, "新档请用 PT-YYYY-I<主仓 Issue 号>")
    require(type(r["year"]) is int and 1900 <= r["year"] <= 9999, "会议年份无效")
    require(r["venue"] in {v for vs in tax["venues"].values() for v in vs}, "会议不在 taxonomy/venues.yaml 中")
    for k in ("disciplines", "directions", "issues", "methods"):
        require(isinstance(r[k], list) and r[k] and all(x in tax[k] for x in r[k]), f"分类无效 {k}")
    for k in ("evidence_level", "resolution", "impact"):
        require(r[k] in tax[k], f"分类无效 {k}")

    a = r.get("acceptance")
    require(isinstance(a, dict) and a.get("kind") in ACCEPTANCE_KINDS, "缺少有效的录用依据 acceptance")
    fields(a, "label url")
    host = url(a["url"])
    require(host != "arxiv.org" and not host.endswith(".arxiv.org") and
            r.get("track") not in EXCLUDED_TRACKS and
            r.get("outcome") not in {"拒稿", "直接拒稿", "撤回", "未录用", "投稿中", "未获录用", "在审"},
            "预印本和投稿状态不能证明录用")
    url(r["paper"])
    refs = set()
    for s in r["sources"]:
        fields(s, "id role label url")
        url(s["url"])
        require(s["id"] not in refs, "来源 ID 重复")
        refs.add(s["id"])
    require("main" in refs, "缺少 main 来源")
    for e in r["timeline"]:
        fields(e, "recorded_at type source summary")
        timestamp(e["recorded_at"])
        require(e["source"] in refs, "时间线引用未知来源")
    require(isinstance(r["links"], list), "links 应为列表")
    for item in r["links"]:
        fields(item, "title url relation source")
        url(item["url"])
        require(item["source"] in refs, "关联论文引用未知来源")
    for role, people in r["credits"].items():
        require(role in ROLES and isinstance(people, list), f"署名角色或格式无效 {role}")
        for p in people:
            fields(p, "name")
            if "url" in p:
                url(p["url"])
            else:
                require(p.get("source") in refs, "署名引用未知来源")
    if r.get("check"):
        require((ROOT / r["check"]).is_file(), "缺少复核脚本")
    return int(match[2]) if match else None


def validate(rows, tax):
    papers, titles, issues = set(), set(), set()
    for r in rows:
        try:
            number = validate_row(r, tax)
            tasks = [int(v["id"]) for v in r["verifications"] if "recorded_at" in v]
            if number:
                tasks.append(number)
            for task in tasks:
                require(task not in issues, f"Issue #{task} 已用于另一份案例或复核")
                issues.add(task)
            title = re.sub(r"[^\w]", "", r["title"].casefold())
            require(title and title not in titles, "标题重复或为空")
            titles.add(title)
            for link in [r["paper"], *r["related"]]:
                canonical = link.split("#")[0].rstrip("/")
                require(canonical not in papers, f"请合并同一论文的多条线索 {canonical}")
                papers.add(canonical)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError(f"{r.get('path')}: {exc}") from exc

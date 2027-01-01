"""Render the last durable watch snapshot in the same deployment as the catalog."""
import csv
import io
import json
import re
from collections import Counter, defaultdict
from urllib.parse import quote, urlsplit

from .catalog import REPO, SITE
from .channels import bind, channel_url
from .identifiers import assign, doi
from .monitor import DAILY, NAMES, read_state
from .monitor_sources import BL, MO, SRI_INDEX
from .surveys import load_surveys


def safe(value):
    return re.sub(r"([\\\[\]_*<>|])", r"\\\1", " ".join(str(value).split()))


def paper_url(number):
    return "https://doi.org/" + quote(number, safe="/.-_")


def csv_text(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow("'" + v if v.lstrip().startswith(("=", "+", "-", "@")) else v for v in map(str, row))
    return "\ufeff" + buf.getvalue()


def alerts(state):
    results = defaultdict(dict)
    for name in ("rw", "titles", "cr"):
        for number, kind, notice, _ in state.get("snapshots", {}).get(name, {}).values():
            if not doi(number):
                continue
            if kind == "题名含撤稿标记" and "撤稿" in results[number]:
                continue
            target = "https://api.crossref.org/works/" + number if kind == "题名含撤稿标记" else paper_url(doi(notice) or number)
            results[number].setdefault(kind, dict(label=kind, url=target, source=NAMES[name]))
    return {k: list(v.values()) for k, v in results.items()}


def prepare(rows, papers):
    state = read_state()
    assign([*rows, *papers], state.get("identifiers"))
    bind([*rows, *papers], state)
    flags = alerts(state)
    for r in [*rows, *papers]:
        if r.get("doi") in state.get("missing", []):
            r["doi_unconfirmed"] = True
        if r.get("doi") in flags:
            r["notices"] = flags[r["doi"]]
    return state, flags


def monitor_files(rows, state, flags, page):
    surveys = load_surveys()
    index = {r["id"]: r for r in rows}
    index.update({r["doi"]: r for r in [*rows, *surveys] if r.get("doi")})
    matched = sum(bool(r.get("doi")) for r in rows)
    total = len({r["doi"] for r in [*rows, *surveys] if r.get("doi")})
    missing = {n for n in state.get("missing", []) if n in index}
    yield "data/doi.csv", csv_text(["编号", "题名", "会议或期刊", "年份", "DOI", "原记录", "DOI 依据", "书目状态",
                                         "OpenReview", "arXiv", "会议官网或论文集"],
        ([r.get("id", ""), r["title"], r["venue"], r["year"], r.get("doi", ""),
          r.get("paper") or paper_url(r["doi"]), r.get("doi_source") or r.get("observatory") or r.get("blacklight", ""),
          "待补 DOI" if not r.get("doi") else ("Crossref 未返回" if r["doi"] in missing else "有 DOI"),
          channel_url(r, "openreview"), channel_url(r, "arxiv"), channel_url(r, "proceedings")]
         for r in [*rows, *surveys]))

    def item(ident):
        r = index.get(ident)
        if not r:
            return f"[{safe(ident)}]({paper_url(ident)})" if doi(ident) else safe(ident)
        url = SITE + "?lang=zh&case=" + r["id"] if "id" in r else SITE + "trails.html?collection=cs&q=" + quote(ident)
        return f"[{safe(r['title'])}]({url})"

    def change(row):
        date, name, ident, message, notice = row
        key, _, thread = ident.partition("|")
        source = NAMES[name]
        target = ""
        r = index.get(key, {})
        title = item(key)
        if name in ("mo", "bl"):
            target = (r.get("observatory", MO) if name == "mo" else r.get("blacklight", BL))
        elif name == "sri_status":
            target = SRI_INDEX
        elif name == "sri":
            target = r.get("acceptance", {}).get("url")
        elif name in ("arxiv", "proceedings", "openreview"):
            target = channel_url(r, name) or r.get("paper")
        elif name == "discussion":
            target = "https://github.com/" + thread
        elif name == "inbox":
            title = f"[投稿 #{int(key)}]({REPO}/issues/{int(key)})"
        elif doi(key):
            target = paper_url(doi(notice) or key)
        if target:
            source = f"[{source}]({quote(target, safe=':/?=&%#._-')})"
        return f"- {date} · {source} · **{safe(message)}** · {title}"

    data = {k: state.get(k) for k in ("created", "checked", "checks", "weeks")}
    data.update(coverage=dict(catalog=len(rows), matched=matched, surveys=len(surveys), dois=total), notices=flags, missing=sorted(missing))
    checks = state.get("checks", {})
    channels = {}
    for name, field in (("doi", "doi"), ("openreview", "forum"), ("arxiv", "arxiv"), ("proceedings", "proceedings")):
        check = checks.get("titles" if name == "doi" else name, {})
        bound = total if name == "doi" else len({r[field] for r in rows if r.get(field)})
        if name == "doi":
            count = check.get("size", 0) if check.get("week") == max(state.get("weeks", {}), default="") else 0
        else:
            count = sum(state.get("channels", {}).get(name, {}).get(k, [None])[0] == max(state.get("weeks", {}), default="")
                        for k in {r[field] for r in rows if r.get(field)})
        channels[name] = {"bound": bound, "checked": count, "reason": check.get("reason", "")}
    week = max(state.get("weeks", {}), default="")
    seen = state.get("channels", {}).get("proceedings", {})
    gaps = Counter(urlsplit(url).netloc for url in {r["proceedings"] for r in rows if r.get("proceedings")}
                   if seen.get(url, [None])[0] != week)
    if seen:
        channels["proceedings"]["unread"] = dict(gaps)
    data["channels"] = channels
    yield "data/monitor.json", json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n"
    weeks = state.get("weeks", {})
    lines = ["# 自动监控与每周变化", "",
             "[检索首页](../../index.html) · [档案周报](../weekly/) · [下载四渠道对照表](../../data/doi.csv) · "
             "[监控数据 JSON](../../data/monitor.json) · [运行记录](" + REPO + "/actions/workflows/catalog.yml)", "",
             f"会议主目录 {len(rows):,} 条，已关联出版 DOI **{matched:,}** 条，待补 {len(rows)-matched:,} 条。"
             f"期刊和预印本另有 {len(surveys)} 篇。去重后共 {total:,} 个 DOI。", "",
             "每天匹配撤稿、更正和关注声明。每周一核对书目、公开清单、档案来源和回应投稿，按北京时间归档。"
             "公开来源可能有延迟，未匹配不代表没有变化。通知需核对原文，系统不会自动改写档案结论。", ""]
    lines += ["## 四个追踪渠道", "", "|渠道|已关联|本周读到|检查内容|", "|---|---:|---:|---|"]
    for k, title, what in (("doi", "出版及期刊索引 DOI", "Crossref 书目与通知"),
                           ("openreview", "OpenReview", "公开回复、决定和撤回标记"),
                           ("arxiv", "arXiv", "版本和撤回备注"),
                           ("proceedings", "会议官网与论文集", "目录条目或页面元数据")):
        info = channels[k]
        reason = {"pending": "待授权", "auth": "授权未通过", "unavailable": "暂不可用"}.get(info["reason"])
        if reason:
            what += "（" + reason + "）"
        lines.append(f"|{title}|{info['bound']:,}|{info['checked']:,}|{what}|")
    lines += ["", "每行按标识或网址去重，同一篇可出现在多行。DOI 含期刊与预印本索引，其余三行统计会议主目录。"
              "未读到的记录继续重试。预印本撤回、会议投稿撤回和正式撤稿分别核实。", ""]
    if gaps and seen:
        by_count = sorted(gaps.items(), key=lambda item: (-item[1], item[0]))
        lines += ["本周未读到的会议记录按来源列出。其他渠道照常检查。", "",
                  "、".join(f"{host}（{n}）" for host, n in by_count), ""]
    if channels["openreview"]["reason"] == "pending":
        lines += ["OpenReview 公开讨论待授权，仍可在论文详情打开论坛原页。"
                  "另查 [ETH SRI 检索表](" + SRI_INDEX + ") 中可匹配的 ICLR 投稿状态，单列统计，不含论坛回复。", ""]
    if not weeks:
        lines += ["尚未载入线上监控快照。", ""]
    else:
        incomplete = weeks[max(weeks)]["errors"]
        if incomplete:
            lines += ["**部分来源检查失败，保留上次结果。** " + "、".join(NAMES[k] for k in incomplete), ""]
        lines += ["上次运行 " + state["checked"][:16].replace("T", " ") + "（北京时间）。"
                  "首次成功读取按基线保存，历史记录不计作本周新增。", ""]
    lines += ["## 每周变化清单", ""]
    for week, log in sorted(weeks.items(), reverse=True):
        events = log["events"]
        candidates = log["candidates"]
        count = f"{len(events)} 条变化，{len(candidates)} 条站外新增待筛"
        link = week + ".md"
        error = " · 部分来源未完成" if log["errors"] else ""
        lines.append(f"- [{week}]({link}) · {count}{error}")
        content = ["# " + week + " · 每周变化", "", "[返回自动监控](README.md) · [档案周报](../weekly/)", "",
                   f"截至 {log['end'][:16].replace('T', ' ')}（北京时间），监控 {log['scope']:,} 个 DOI。{count}。", "",
                   "按首次观察到变化的日期列出。来源通知和页面变化均待核对，不能据此认定不端。", ""]
        if log["errors"]:
            content += ["本次未完成，保留上次结果并重试的来源有 " + "、".join(NAMES[n] for n in log["errors"]) + "。", ""]
        if state["created"][:10] == log.get("start", log["end"][:10]):
            content += ["本周建立监控基线。历史通知另见[首次匹配清单](baseline.md)。", ""]
        content += [change(e) for e in reversed(events)] or ["已完成的检查中暂无新增变化。"]
        if candidates:
            content += ["", "## 站外新增待筛", "", "以下仅为来源新增 DOI，尚未判断是否属于计算机研究，未进入站内目录。", ""]
            content += [f"- {day} · {NAMES[src]} · [{safe(n)}]({paper_url(n)})" for day, src, n in candidates]
        yield "index/monitor/" + link, page(*content)
    if weeks:
        latest = weeks[max(weeks)]
        if latest["events"]:
            lines += ["", "### 本周最近变化", "", *[change(e) for e in reversed(latest["events"][-6:])]]
        lines += ["", "[首次匹配清单](baseline.md) · 仅作历史对照", ""]
        baseline = ["# 首次匹配清单", "", "[返回自动监控](README.md)", "",
                    "按各来源首次成功检查时的结果保留。以下为当时已有的通知或题名标记，不代表本周发生。", ""]
        for n, badges in sorted(alerts({"snapshots": state.get("baseline", {})}).items()):
            baseline.append("- " + item(n) + " · " + " · ".join(
                f"[{x['source']} · {x['label']}]({x['url']})" for x in badges))
        yield "index/monitor/baseline.md", page(*baseline)
    lines += ["", "## DOI 通知与题名标记", "", "以下按原论文 DOI 合并。更正内容可能仅涉及书目信息。", ""]
    for number, badges in sorted(flags.items()):
        lines.append("- " + item(number) + " · " + " · ".join(
            f"[{x['source']} · {x['label']}]({x['url']})" for x in badges))
    if not flags:
        lines += ["暂无可展示的匹配记录。"]
    if missing:
        lines += ["", "## Crossref 本次未返回的 DOI", "",
                  "保留已有标识和原始出处，下次继续检查。缺少返回结果不表示撤稿。", ""]
        lines += [f"- {item(n)} · [{safe(n)}]({paper_url(n)})" for n in sorted(missing)]
    lines += ["", "## 来源运行状态", "", "数量为最近检查的记录量或书目查询量。分批检查的渠道按本周成功读取的标识计数。失败时保留上次快照。", "",
              "|来源|频率|上次成功（北京时间）|数量|状态|", "|---|---|---|---:|---|"]
    for k, name in NAMES.items():
        check = state.get("checks", {}).get(k, {})
        status = "未完成，待重试" if check.get("failed") else ("已完成" if check.get("success") else "待运行")
        if check.get("reason") == "pending":
            status = "待授权"
        elif check.get("reason") == "auth":
            status = "授权未通过"
        stamp = check.get("success", "—")[:16].replace("T", " ")
        lines.append(f"|{name}|{'每日' if k in DAILY else '每周'}|{stamp}|{check.get('size','—')}|{status}|")
    lines += ["", "DBLP 按会议、届次和题名匹配，忽略歧义和预印本 DOI。部分会议只提供论文集或 OpenReview 链接。"
              "来源可能遗漏回应，页面文字变化不一定涉及论文结论。[监控范围与局限](../../sources/GUIDE.md)"]
    yield "index/monitor/README.md", page(*lines)

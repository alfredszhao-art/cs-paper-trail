"""Read only public metadata. Never execute code, download attachments or follow paper-supplied links."""
import csv
import hashlib
import html
import io
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from urllib.parse import urlencode, urlsplit

from .identifiers import doi, key
from .validate import require

MO = "https://metascienceobservatory.org/scaling-forensic-metascience/findings"
BL = "https://blacklight.science/posts/papers-report-rng-data/"
RW = "https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv"
SRI = "https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities"
SRI_INDEX = "https://www.sri.inf.ethz.ch/assets/blog/iclr2027-irregularities/iclr2027-submissions.json"
GH = "https://api.github.com/repos/"
CR = "https://api.crossref.org/works"
TYPES = {"retraction": "撤稿", "correction": "更正", "withdrawal": "撤回",
         "expression_of_concern": "关注声明", "erratum": "勘误", "reinstatement": "恢复发表"}
BADGES = {"authors_responded": "作者回应", "journal_responded": "期刊回应",
          "human_reviewed": "人工复核", "correction": "更正", "retraction": "撤稿",
          "preliminary_screen": "初筛", "pubpeer_published": "PubPeer 已发布"}


def fetch(url, accept="*/*"):
    p = subprocess.run(["curl", "-fsSL", "--compressed", "--max-time", "180" if url == RW else "40",
                        "--max-filesize", "150000000", "--retry", "1", "--max-redirs", "3",
                        "--proto", "=https", "-H", "Accept: " + accept, "-A",
                        "PaperTrail/1.0 (https://github.com/alfredszhao-art/cs-paper-trail)", url],
                       capture_output=True, timeout=390 if url == RW else 100)
    if p.returncode:
        raise OSError(f"curl {p.returncode}")
    return p.stdout.decode("utf-8-sig")


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]


def text(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())


def observatory(get):
    projects = set(re.findall(r'href="(/scaling-forensic-metascience/findings/projects/[-a-z0-9]+)"', get(MO)))
    require(len(projects) >= 8, "MO 项目列表不完整")
    entries = defaultdict(list)
    for path in sorted(projects):
        body = get("https://metascienceobservatory.org" + path)
        payload = "".join(json.loads(x) for x in re.findall(r'self\.__next_f\.push\(\[1,(".*?")\]\)', body, re.S))
        batches = [json.JSONDecoder().raw_decode(payload[m.end():])[0]
                   for m in re.finditer(r'"papers":(?=\[)', payload)]
        require(any(batches), "MO 论文表为空")
        for batch in batches:
            for item in batch:
                number = doi(item["doi"])
                if not number and re.fullmatch(r"10\.\d+/[\w.();:<>-]+", item["doi"]):
                    # Older Wiley DOIs can contain angle brackets.
                    number = item["doi"].lower()
                require(number, "MO DOI 无效")
                tags = [v for k, v in BADGES.items() if k in item["status"]]
                entries[number].append((path, item["one_line"], item["review"], tags))
    return {k: [digest(v), "、".join(sorted({t for row in v for t in row[3]})) or "来源记录"]
            for k, v in entries.items()}


def blacklight(get):
    result = {}
    for r in csv.DictReader(io.StringIO(get(BL + "data/seeded_in_paper.csv"))):
        number = doi(r["paper_link"].split(" (")[0])
        require(number and number not in result, "Blacklight DOI 缺失或重复")
        result[number] = [digest([r["summary"], r["note"], r["source_data_link"]]),
                          "有回应或说明" if r["note"].strip() else "来源记录"]
    return result


def retraction_watch(get, targets):
    records = {}
    reader = csv.DictReader(io.StringIO(get(RW)))
    count = 0
    for item in reader:
        count += 1
        original = doi(item["OriginalPaperDOI"])
        if original not in targets:
            continue
        kind = item["RetractionNature"].strip().lower().replace(" ", "_")
        notice = doi(item["RetractionDOI"])
        records[item["Record ID"]] = [original, TYPES.get(kind, "其他通知"), notice, item["RetractionDate"]]
    require(count > 60000, "Retraction Watch 文件不完整")
    return records, count


def crossref(get, targets, since):
    filters = ["from-index-date:" + since, *("update-type:" + t for t in TYPES)]
    params = {"filter": ",".join(filters), "select": "DOI,update-to", "rows": 1000, "cursor": "*"}
    records, count = {}, 0
    for _ in range(100):
        if get is fetch and count:
            time.sleep(1.2)
        page = json.loads(get(CR + "?" + urlencode(params)))["message"]
        for item in page["items"]:
            count += 1
            for change in item.get("update-to", []):
                original, notice = doi(change["DOI"]), doi(item["DOI"])
                kind = change["type"]
                if original in targets and notice and kind in TYPES:
                    when = change.get("updated", {}).get("date-time", "")[:10]
                    records[original + "|" + notice + "|" + kind] = [original, TYPES[kind], notice, when]
        if len(page["items"]) < params["rows"]:
            return records, count
        params["cursor"] = page["next-cursor"]
    raise ValueError("Crossref 增量过大，保留旧游标")


def sri(get, cases):
    ids = {r["acceptance"]["url"].split("#case-")[-1]: r["id"] for r in cases
           if r["acceptance"]["url"].startswith(SRI + "#case-")}
    blocks = re.split(r'<div class="case-block" id="case-([a-zA-Z0-9_-]+)"', get(SRI))
    result = {}
    for ident, body in zip(blocks[1::2], blocks[2::2]):
        if ident in ids:
            label = "来源标记录用后撤回" if 'data-withdrawn-post="1"' in body.split(">")[0] else "来源记录"
            result[ids[ident]] = [digest(text(body.split("</section>")[0])), label]
    require(len(result) == len(ids), "SRI 档案缺失")
    more = {r["paper"].split("?id=")[-1]: r for r in cases if r["acceptance"]["url"] == SRI_INDEX}
    if more:
        index = json.loads(get(SRI_INDEX))
        for values in index["rows"]:
            row = dict(zip(index["cols"], values))
            if row["id"] in more:
                case = more[row["id"]]
                require(key(case["title"]) == key(row["title"]), "SRI 标题不符")
                result[case["id"]] = [digest([row, index.get("notes", {}).get(row["id"])]), "检索表"]
        require(len(result) == len(ids) + len(more), "SRI 检索表记录缺失")
    return result


def arxiv(get, cases):
    keys = {m[1]: r["id"] for r in cases
            if (m := re.match(r"https://arxiv.org/abs/(\d{4}\.\d+)", r["paper"]))}
    data = get("https://export.arxiv.org/api/query?" + urlencode(dict(id_list=",".join(keys), max_results=len(keys))))
    result = {}
    for entry in ET.fromstring(data).findall("{*}entry"):
        name = entry.findtext("{*}id").split("/")[-1]
        base = name.split("v")[0]
        if base in keys:
            result[keys[base]] = [digest([name, entry.findtext("{*}updated"), entry.findtext("{*}comment")]), name]
    require(len(result) == len(keys), "arXiv 返回不完整")
    return result


def proceedings(get, url):
    parts = urlsplit(url)
    require(parts.netloc in {"proceedings.neurips.cc", "proceedings.iclr.cc"} and
            parts.scheme == "https" and parts.path.endswith(".html"), "会议地址不在监控范围")
    page = get(url)
    body = re.split(r'<(?:h1|h4)\b', page, maxsplit=1, flags=re.I)
    require(len(body) == 2 and "citation_title" in page, "会议页面结构变化")
    content = text(re.split(r'<(?:footer|script)\b|<div class="modal', body[1], flags=re.I)[0])
    require(len(content) > 50, "会议页面缺少内容")
    return [digest(content), "论文集页面"]


def github(get, cases):
    # Keep only public thread identifiers and change fingerprints. Never republish comments.
    result = {}
    for r in cases:
        for s in r["sources"]:
            match = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+/issues/\d+)(?:#.*)?", s["url"])
            if match:
                x = json.loads(get(GH + match[1]))
                result[r["id"] + "|" + match[1]] = [digest([x["updated_at"], x["state"], x["comments"]]),
                                                    "公开讨论"]
    return result


def title_notices(get, targets):
    """Some publishers change the title in place without registering a separate update."""
    records, found = {}, set()
    for i in range(0, len(targets), 65):
        if get is fetch and i:
            time.sleep(1.2)
        params = dict(filter=",".join("doi:" + n for n in targets[i:i + 65]),
                      select="DOI,title,updated-by", rows=100)
        page = json.loads(get(CR + "?" + urlencode(params)))["message"]
        for item in page["items"]:
            original = doi(item["DOI"])
            if original not in targets:
                continue
            found.add(original)
            for change in item.get("updated-by", []):
                if change["type"] in TYPES:
                    notice = doi(change["DOI"])
                    category = TYPES[change["type"]]
                    records[original + "|" + notice + "|" + category] = [original, category, notice, ""]
            title = (item.get("title") or [""])[0]
            if re.match(r"^\s*[\[(]?(?:retracted\b|(?:notice of )?retraction\s*[:\]])", title, re.I):
                records[original + "|title"] = [original, "题名含撤稿标记", original, ""]
    require(len(found) >= len(targets) * .90, "Crossref 批量结果不完整")
    return records, len(found), sorted(set(targets) - found)


def submissions(get):
    result = {}
    for i in range(1, 31):
        params = urlencode(dict(state="all", labels="correction", per_page=100, page=i))
        items = json.loads(get(GH + "alfredszhao-art/cs-paper-trail/issues?" + params))
        for item in items:
            if "pull_request" not in item:
                result[str(int(item["number"]))] = [digest(item["updated_at"]), "更正或回应投稿"]
        if len(items) < 100:
            return result
    raise ValueError("回应投稿分页未取完")

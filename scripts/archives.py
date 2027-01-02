"""Publish source snapshots separately from the reviewed cases and the lead queue."""
import csv
import json
import re
from collections import Counter, defaultdict
from html import escape
from io import StringIO

from .catalog import ROOT, SITE
from .leads import paper_key
from .validate import require, url

ARCHIVE = ROOT / "sources/archives"


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"


def spreadsheet(value):
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def matcher(cases, papers):
    """Join by explicit report link or an unambiguous paper identifier, never a name."""
    mentions = defaultdict(set)
    works = defaultdict(set)
    for item in [*cases, *papers]:
        target = item.get("case_id") or item["id"]
        for report in item.get("reports", []) + item.get("sources", []):
            mentions[report["url"]].add(target)
        identifiers = [item["paper"]]
        if item.get("forum"):
            identifiers.append("https://openreview.net/forum?id=" + item["forum"])
        if item.get("doi") and not item.get("doi_unconfirmed"):
            identifiers.append("https://doi.org/" + item["doi"])
        for identifier in identifiers:
            works[paper_key(identifier)].add(target)

    def match(row):
        refs = mentions.get(row["source"], set())
        # Separate PIRs can make different claims about a single paper.
        if row.get("collection") == "broadside" and not refs:
            return None
        ids = works.get(paper_key(row["paper"]), set()) if row.get("paper") else set()
        if refs and ids:
            ids = refs & ids
        elif not ids:
            ids = refs
        return next(iter(ids)) if len(ids) == 1 else None

    return match


def records(folder, code):
    seen = set()
    path = folder / "records" / (code + ".jsonl")
    with path.open(encoding="utf-8") as data:
        for line in data:
            row = json.loads(line)
            ref = row["id"]
            require(re.fullmatch(r"[A-Za-z0-9_-]+", ref) and ref not in seen,
                    f"{code} 内编号重复或无效 {ref}")
            seen.add(ref)
            for field in ("source", "paper"):
                if field in row:
                    url(row[field])
            for _, href in row.get("links", []):
                url(href)
            yield row


def directory(catalog):
    groups = defaultdict(list)
    for section in catalog["collections"]:
        groups[section["group"]].append(section)
    parts = []
    for group, sections in groups.items():
        parts.append(f'<section class="shelf"><h2>{escape(group)}</h2><div>')
        for entry in sections:
            parts.append(f'<a class="collection" href="?source={entry["id"]}">'
                         f'<strong>{escape(entry["name"])}</strong>'
                         f'<span>{entry["count"]:,} {escape(entry["unit"])} ↗</span>'
                         f'<small>{escape(entry["intro"])}</small></a>')
        parts.append('</div></section>')
    return "\n".join(parts)


def archive_files(cases, papers, folder=ARCHIVE):
    catalog = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    match = matcher(cases, papers)
    totals = defaultdict(Counter)
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["来源组", "来源", "署名", "采集日期", "条目标识", "题名或对象", "范围", "来源状态或分类",
                     "摘要", "定位", "原始出处", "论文或对象链接", "相关链接", "公开备份", "站内记录"])
    codes = set()
    full = []
    for section in catalog["collections"]:
        code = section["id"]
        require(re.fullmatch(r"[a-z0-9-]+", code) and code not in codes, f"Invalid collection {code}")
        codes.add(code)
        for k in ("source", "download", "backup", "license"):
            if section.get(k):
                url(section[k])
        batch = []
        for row in records(folder, code):
            row["collection"] = code
            target = match(row)
            if target:
                row["trail"] = target
                totals[target][code] += 1
            fields = [code, section["name"], section["credit"], catalog["date"], row["id"], row["title"],
                      row["place"], row["state"], row["detail"], row["locator"], row["source"],
                      row.get("paper", ""), " | ".join(k + " " + v for k, v in row.get("links", [])),
                      section.get("backup", ""), SITE + "?lang=zh&case=" + target if target else ""]
            writer.writerow([spreadsheet(v) for v in fields])
            batch.append(row)
        section["count"] = len(batch)
        full.extend(batch)
        yield "data/archives/" + code + ".json", encode(batch)
    for entry in [*cases, *papers]:
        if entry["id"] in totals:
            refs = totals[entry["id"]]
            entry["archive_count"] = sum(refs.values())
            if len(refs) == 1:
                entry["archive_source"] = next(iter(refs))
    catalog["total"] = len(full)
    yield "data/archives/index.json", encode(catalog)
    yield "data/archives.json", encode({**catalog, "records": full})
    yield "data/archives.csv", "\ufeff" + output.getvalue()
    site = (ROOT / "website/archives.html").read_text(encoding="utf-8")
    yield "archives.html", (site.replace("__DATE__", catalog["date"])
                           .replace("__COUNT__", f'{len(full):,}')
                           .replace("__SOURCES__", str(len(codes)))
                           .replace("__SHELVES__", directory(catalog)))
    for asset in ["archives.css", "archives.js"]:
        yield "website/" + asset, (ROOT / "website" / asset).read_text(encoding="utf-8")

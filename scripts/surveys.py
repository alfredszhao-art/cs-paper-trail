"""Public screening lists, kept separate from acceptance and case data."""
import csv
import io
import json
import re
from urllib.parse import quote

from .catalog import ROOT, SITE
from .validate import fields, require, url

SOURCES = {"observatory": "metascienceobservatory.org", "blacklight": "blacklight.science"}
FIELDS = {"算法与模型", "系统与硬件", "计算应用", "人机交互与使用"}


def survey_records(items, report):
    seen = set()
    pages = {r["pg"]: r for r in report}
    for item in items:
        fields(item, "doi title venue kind field byline topic")
        doi = item["doi"]
        require(re.fullmatch(r"10\.\d{4,9}/[-a-z0-9._();/:]+", doi) and doi not in seen, f"DOI 无效或重复 {doi}")
        seen.add(doi)
        require(item["kind"] in {"期刊", "预印本"} and item["field"] in FIELDS, f"未知分类 {doi}")
        require(item["authors"] and all(isinstance(a, str) and a.strip() for a in item["authors"]),
                f"缺少署名 {doi}")
        links = []
        for key, host in SOURCES.items():
            if key in item:
                require(url(item[key]) == host, f"来源地址错误 {doi}")
                links.append(item[key])
        require(links, f"缺少筛查来源 {doi}")
        repos = []
        if "reproduction" in item:
            require(url(item["reproduction"]) == "github.com", f"复现出处错误 {doi}")
            repos.append(item["reproduction"])
        record = dict(id="J-" + doi, cs=True, t=item["title"], v=f"{item['venue']} · {item['year']}",
                      p="https://doi.org/" + doi, a=item["authors"], topics=[item["field"], item["topic"]],
                      src=links, repo=repos, kind=item["kind"], loc=item.get("locator", ""),
                      status=item.get("status", []), note=item.get("note", ""),
                      ref=SITE + "trails.html?collection=cs&q=" + quote(doi, safe=""))
        if "page" in item:
            match = pages.get(item["page"])
            require(match and match["cat"] == "journal" and
                    (doi in " ".join([match["p"], *match["src"]]).lower().replace("--", "/") or
                     (match["t"] == item["title"] and set(links).intersection(match["src"]))),
                    f"报告页与 DOI 不匹配 {doi}")
            record["main"] = match["id"]
        yield record


def survey_csv(items):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["DOI", "题名", "期刊或平台", "年份", "版本", "方向", "署名", "署名来源", "来源线索（待核）",
                     "位置", "来源标记", "说明与回应", "论文", "Metascience Observatory", "Blacklight",
                     "复现材料", "AI Connection 1 页码"])
    for item in items:
        values = [item["doi"], item["title"], item["venue"], item["year"], item["kind"], item["field"],
                  " | ".join(item["authors"]), item["byline"], item["topic"], item.get("locator", ""),
                  " | ".join(item.get("status", [])), item.get("note", ""), "https://doi.org/" + item["doi"],
                  *(item.get(key, "") for key in (*SOURCES, "reproduction", "page"))]
        writer.writerow("'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s for s in map(str, values))
    return "\ufeff" + buf.getvalue()


def load_surveys():
    return json.loads((ROOT / "sources/cs-surveys.json").read_text(encoding="utf-8"))

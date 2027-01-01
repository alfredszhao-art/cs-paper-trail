"""Join source-backed publication metadata to papers, independently of reports."""
from collections import defaultdict

from .catalog import ROOT, read
from .leads import identifier
from .validate import fields, require, url


def add_bibliography(papers, directory=ROOT / "bibliography"):
    bylines = {}
    for path in sorted((directory / "bylines").glob("*.yaml")):
        for record in read(path):
            fields(record, "paper")
            url(record["paper"])
            key = identifier(record["paper"])
            require(key not in bylines, f"重复的论文署名来源 {key}")
            names = record.get("authors")
            require(isinstance(names, list) and names and all(
                isinstance(n, str) and n.strip() for n in names
            ), f"署名应为有序姓名列表 {key}")
            source = record.get("source", record["paper"])
            url(source)
            bylines[key] = {"authors": names, "source": source}

    groups = defaultdict(list)
    for path in sorted((directory / "groups").glob("*.yaml")):
        group = read(path)
        fields(group, "name home")
        url(group["home"])
        aliases = group.get("aliases", [])
        require(isinstance(aliases, list) and all(isinstance(s, str) and s.strip() for s in aliases),
                f"课题组别名应为文本列表 {path.name}")
        seen = set()
        for work in group["papers"]:
            fields(work, "paper")
            url(work["paper"])
            key = identifier(work["paper"])
            require(key not in seen, f"同一组内论文重复 {path.name} {key}")
            seen.add(key)
            basis = "project" if "project" in work else "publications"
            source = work.get("project", group.get("publications"))
            require(source, f"请给出组内目录或项目页 {path.name} {key}")
            url(source)
            groups[key].append({"id": path.stem, "name": group["name"], "aliases": aliases,
                                "home": group["home"], "basis": basis, "source": source})

    for paper in papers:
        key = identifier(paper["paper"])
        if key in bylines and not any(r.get("paper_info", {}).get("authors") for r in paper["reports"]):
            paper["byline"] = bylines[key]
        if key in groups:
            paper["groups"] = groups[key]

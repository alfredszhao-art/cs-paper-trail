"""Read the single editable case tree. No network access or evidence execution."""
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/alfredszhao-art/cs-paper-trail"
SITE = "https://alfredszhao-art.github.io/cs-paper-trail/"
ISSUE = REPO + "/issues/new?template="
ROLES = {"discoverer": "首次发现 / First report", "reporter": "来源署名 / Source",
         "curator": "整理 / Curation", "verifier": "复核 / Verification",
         "rebuttal": "反驳 / Rebuttal"}
AXES = {
    "venue": ("venue", "会议 / Conference"),
    "disciplines": ("discipline", "学科 / Discipline"),
    "directions": ("field", "研究方向 / Field"),
    "year": ("year", "会议年份 / Conference year"),
    "issues": ("issue", "问题 / Issue"),
    "methods": ("method", "方法 / Method"),
    "evidence_level": ("evidence", "证据 / Evidence"),
    "resolution": ("outcome", "处理结果 / Outcome"),
    "impact": ("impact", "影响范围 / Impact"),
}
LEGACY = {"report": ("待复核", "code"), "replication": ("独立复核", "studies"),
          "author": ("作者确认", "responses"), "finding": ("正式处理", "decisions"),
          "action": ("正式处理", "decisions")}


def read(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def taxonomy():
    evidence = read("taxonomy/evidence.yaml")
    return {**read("taxonomy/fields.yaml"), "venues": read("taxonomy/venues.yaml"),
            "issues": read("taxonomy/issues.yaml"), "methods": read("taxonomy/methods.yaml"),
            "evidence_level": evidence["levels"], "resolution": evidence["outcomes"],
            "impact": evidence["impact"]}


def values(case, key):
    v = case[key]
    return list(map(str, v if isinstance(v, list) else [v]))


def label(tax, key, slug):
    return " · ".join(tax.get(key, {}).get(slug, [slug]))


def feature_labels(case):
    for item in case.get("features", []):
        if item["type"] == "rng":
            seed = f"Seed {item['seed']}"
            yield seed
            if item.get("generator"):
                joint = f"{item['generator']} · {seed}"
                yield joint
                if item.get("transform"):
                    yield joint + " · " + item["transform"]
        elif item["type"] == "split":
            yield item["dataset"] + " · " + item["pattern"]
        elif item.get("label"):
            yield item["label"]


def load_cases(tax):
    cases = []
    for folder in sorted((ROOT / "cases").glob("*/*")):
        if not folder.is_dir():
            raise ValueError(f"Expected a case directory: {folder}")
        r = read(folder / "case.yaml")
        if not isinstance(r, dict):
            raise ValueError(f"Expected case fields: {folder}")
        r["path"] = folder.relative_to(ROOT).as_posix()
        r["sources"] = read(folder / "evidence/sources.yaml")
        r["timeline"] = sorted(read(folder / "timeline.yaml"),
                               key=lambda e: datetime.fromisoformat(e["recorded_at"]))
        r["updated_at"] = r["timeline"][-1]["recorded_at"]
        r["feature_keys"] = list(dict.fromkeys(feature_labels(r)))
        r["verifications"] = []
        for directory in sorted((folder / "verifications").glob("*")):
            if directory.name.startswith("."):
                continue
            report = directory / "report.md"
            if not re.fullmatch(r"[0-9]{3,}", directory.name) or not report.is_file():
                raise ValueError(f"Expected verifications/NNN/report.md: {directory}")
            title = report.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip()
            if not title:
                raise ValueError(f"Missing report title: {report}")
            r["verifications"].append({
                "id": directory.name, "report": str(report.relative_to(folder)), "title": title,
                "files": sorted(f.name for f in directory.iterdir() if f.is_file())})
        # Keep the old export keys available for previous readers.
        r["status"] = LEGACY[r["evidence_level"]][0]
        r["outcome"] = tax["resolution"][r["resolution"]][0]
        r["related"] = [link["url"] for link in r.get("links", []) if "url" in link]
        r["discussion"] = {}
        for src in r["sources"]:
            if src["id"] == "main":
                r.update(source=src["label"], evidence=src["url"])
            elif src["role"] in {"response", "code"}:
                r[src["role"]] = src["url"]
            elif src["role"] == "context":
                r["discussion"][src["label"]] = src["url"]
        cases.append(r)
    return cases


def group(cases, key):
    result = defaultdict(list)
    for r in cases:
        for slug in dict.fromkeys(values(r, key)):
            result[slug].append(r)
    return result


def by_update(cases):
    return sorted(cases, key=lambda r: (datetime.fromisoformat(r["updated_at"]), r["id"]), reverse=True)


def as_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

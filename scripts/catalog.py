"""Read the single editable case tree. No network access or evidence execution."""
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import yaml

from .progress import derive, substantive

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
            "cohorts": read("sources/cohorts.yaml"), "kinds": read("taxonomy/kinds.yaml"),
            "issues": read("taxonomy/issues.yaml"), "methods": read("taxonomy/methods.yaml"),
            "lead_type": evidence["lead_type"], "evidence_level": evidence["levels"], "resolution": evidence["outcomes"],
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


def timestamp(value):
    if not isinstance(value, str) or not value:
        raise ValueError("时间需使用带引号的 ISO 8601 字符串")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("时间须带时区")
    return stamp


def verification(folder, directory):
    report = directory / "report.md"
    number = directory.name
    if not report.is_file() or not re.fullmatch(r"[0-9]{3,}", number):
        raise ValueError(f"需要 verifications/复核编号/report.md，检查 {directory}")
    text = report.read_text(encoding="utf-8")
    data = {"id": number, "report": report.relative_to(folder).as_posix()}
    # The original reports predate Issue-based IDs and have no separate timestamp.
    if number != "001":
        if int(number) < 1 or number != f"{int(number):04d}":
            raise ValueError(f"{directory} 请用复核 Issue 号补足四位")
        header, sep, text = text.partition("\n---\n")
        if not sep or not header.startswith("---\n"):
            raise ValueError(f"{report} 缺少模板中的 recorded_at 区块")
        meta = yaml.safe_load(header)
        try:
            timestamp(meta["recorded_at"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{report} 请填写带时区的 recorded_at 并保留引号") from exc
        data.update(recorded_at=meta["recorded_at"], source=f"verification-{number}")
        credit = meta.get("credit", "")
        if not isinstance(credit, str) or len(credit) > 80 or len(credit.splitlines()) > 1:
            raise ValueError(f"{report} 署名需为 80 字符内的单行文本")
        if credit.strip():
            data["credit"] = credit.strip()
    heading, _, body = text.lstrip().partition("\n")
    title = heading.removeprefix("# ").strip()
    if not heading.startswith("# ") or not title:
        raise ValueError(f"{report} 需要以 # 开头的具体标题")
    prose = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    if not any(line.strip() and not line.startswith("#") for line in prose.splitlines()):
        raise ValueError(f"{report} 请填写复核正文")
    data.update(title=title, files=sorted(f.name for f in directory.iterdir() if f.is_file()))
    return data


def load_verifications(r, folder):
    reports = []
    for directory in sorted((folder / "verifications").glob("*")):
        if directory.name.startswith("."):
            continue
        v = verification(folder, directory)
        reports.append(v)
        if "recorded_at" not in v:
            continue
        # Derived references preserve the timeline schema without touching shared YAML.
        r["sources"].append({"id": v["source"], "role": "verification", "label": v["title"],
                             "url": f"{REPO}/blob/main/{r['path']}/{v['report']}"})
        r["timeline"].append({"recorded_at": v["recorded_at"], "type": "verification",
                              "source": v["source"], "summary": "新增复核 · " + v["title"]})
    return reports


def load_cases(tax):
    cases = []
    for folder in sorted((ROOT / "cases").glob("*/*")):
        if folder.name.startswith("."):
            continue
        if not folder.is_dir():
            raise ValueError(f"Expected a case directory: {folder}")
        r = read(folder / "case.yaml")
        if not isinstance(r, dict):
            raise ValueError(f"Expected case fields: {folder}")
        r["path"] = folder.relative_to(ROOT).as_posix()
        r["sources"] = read(folder / "evidence/sources.yaml")
        r["timeline"] = read(folder / "timeline.yaml")
        for key, file in [("timeline", "timeline.yaml"), ("sources", "evidence/sources.yaml")]:
            if not isinstance(r[key], list) or not r[key]:
                raise ValueError(f"{r['path']}/{file} 需要非空列表")
        reports = load_verifications(r, folder)
        try:
            r["timeline"].sort(key=lambda e: timestamp(e["recorded_at"]))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{r['path']}/timeline.yaml 请检查 recorded_at · {exc}") from exc
        updates = substantive(r["timeline"])
        if not updates:
            raise ValueError(f"{r['path']} 缺少收录记录")
        r["updated_at"] = updates[-1]["recorded_at"]
        try:
            r["progress"] = derive(r, tax)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"{r['path']} 请检查进展字段 · {exc}") from exc
        r["feature_keys"] = list(dict.fromkeys(feature_labels(r)))
        r["verifications"] = reports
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
    return sorted(cases, key=lambda r: (timestamp(r["updated_at"]), r["id"]), reverse=True)


def as_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

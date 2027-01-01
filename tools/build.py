"""Compatibility entry point. The original bibliography checks remain optional."""
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.build import main
from scripts.catalog import LEGACY

GROUPS = {v[0] for v in LEGACY.values()}
ACCEPTANCE_KINDS = {"论文集", "会议日程", "录用名单", "会议书目", "录用记录"}
EXCLUDED_TRACKS = {"投稿", "演示", "预印本", "未录用", "拒稿", "撤回未录用"}
MANDATORY = "id title venue year status kind finding limit source evidence paper acceptance".split()


def validate(rows):
    ids, papers, titles = set(), set(), set()
    for r in rows:
        key = r.get("id", "?")
        if any(not r.get(k) for k in MANDATORY):
            raise ValueError(f"{key} 缺字段")
        if not re.fullmatch(r"PT-[0-9]{4}-[0-9]{4,}", key) or key in ids:
            raise ValueError(f"编号无效或重复 {key}")
        if key.startswith("PT-2026-") and (key.endswith("-0009") or 62 <= int(key.split("-")[-1]) <= 100):
            raise ValueError(f"{key} 已退出统计，请使用新编号")
        ids.add(key)
        if r["status"] not in GROUPS or not isinstance(r["year"], int):
            raise ValueError(f"{key} 证据类型或年份无效")
        acceptance = r["acceptance"]
        if (not isinstance(acceptance, dict)
                or acceptance.get("kind") not in ACCEPTANCE_KINDS
                or not acceptance.get("url") or not acceptance.get("label")):
            raise ValueError(f"{key} 缺少可追溯的录用依据")
        if (r.get("track") in EXCLUDED_TRACKS
                or r.get("outcome") in {"拒稿", "直接拒稿", "撤回", "未录用", "投稿中", "未获录用", "在审"}
                or urlsplit(acceptance["url"]).hostname in {"arxiv.org", "www.arxiv.org"}):
            raise ValueError(f"{key} 必须有会议论文获录用的依据")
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
        urls = originals + [acceptance["url"]] + [r[k] for k in ("evidence", "response", "code") if k in r]
        for url in urls + list(r.get("discussion", {}).values()):
            if urlsplit(url).scheme != "https" or not urlsplit(url).hostname or re.search(r"\s", url):
                raise ValueError(f"{key} 网址格式有误 {url}")
        if r.get("check") and not (ROOT / r["check"]).is_file():
            raise ValueError(f"{key} 缺少复核脚本")



if __name__ == "__main__":
    main()

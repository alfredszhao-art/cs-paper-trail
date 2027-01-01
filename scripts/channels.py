"""Bind each public channel to the paper, never to citations in a report."""
import json
import re
from urllib.parse import urlsplit

from .catalog import ROOT
from .validate import require

FORUM = "https://openreview.net/forum?id="
ARXIV = "https://arxiv.org/abs/"
HOSTS = {
    "proceedings.mlr.press", "proceedings.neurips.cc", "proceedings.iclr.cc", "papers.nips.cc",
    "icml.cc", "neurips.cc", "iclr.cc", "openaccess.thecvf.com", "aclanthology.org",
    "cvpr.thecvf.com", "iccv.thecvf.com", "eccv.ecva.net", "eccv2024.ecva.net", "www.ecva.net",
    "aaai.org", "ojs.aaai.org", "www.usenix.org", "www.ijcai.org", "papers.miccai.org",
    "ieeexplore.ieee.org", "www.kdd.org", "dl.acm.org", "link.springer.com", "epubs.siam.org",
}
FORUM_ID = re.compile(r"[a-zA-Z0-9_-]{6,32}")
ARXIV_ID = re.compile(r"\d{4}\.\d{4,5}")


def official(url):
    # Some papers were removed or replaced. Follow the publisher’s file history
    # while retaining the original revision as the paper link.
    history = re.fullmatch(r"https://github.com/mlresearch/(v\d+)/blob/[a-f0-9]{40}/(_posts/[\w.-]+\.md)", url)
    if history:
        return f"https://github.com/mlresearch/{history[1]}/commits/HEAD/{history[2]}"
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc not in HOSTS or parts.query or parts.fragment:
        return ""
    if parts.netloc == "openaccess.thecvf.com" and parts.path.endswith(".pdf"):
        return url.replace("/papers/", "/html/")[:-4] + ".html"
    if parts.netloc == "proceedings.neurips.cc" and parts.path.endswith("-Paper.pdf"):
        return url.replace("/file/", "/hash/").removesuffix("-Paper.pdf") + "-Abstract.html"
    if parts.netloc == "icml.cc" and parts.path.startswith("/media/Slides/"):
        return url
    if parts.path.endswith("/AcceptedPapers"):
        return ""
    return "" if parts.path.lower().endswith(".pdf") else url


def bind(rows, state):
    curated = json.loads((ROOT / "bibliography/channels.json").read_text())
    for row in rows:
        primary = row["paper"]
        r = curated.get(row["id"], {})
        if r.get("paper") != primary:
            r = {}
        recent = state.get("discovered", {}).get(row["id"], {})
        if recent.get("paper") == primary:
            r = {**r, **recent}
        forum = re.fullmatch(r"https://openreview.net/forum\?id=([\w-]+)", primary)
        arxiv = re.fullmatch(r"https://arxiv.org/(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?", primary)
        fid = forum[1] if forum else r.get("forum")
        aid = arxiv[1] if arxiv else r.get("arxiv")
        if fid:
            require(FORUM_ID.fullmatch(fid), "Invalid OpenReview forum ID")
            row["forum"] = fid
            row["forum_source"] = "primary" if forum else r.get("forum_source", "official")
        if aid:
            require(ARXIV_ID.fullmatch(aid), "Invalid arXiv ID")
            row["arxiv"] = aid
            row["arxiv_source"] = primary if arxiv else r["arxiv_source"]
        pub = (official(r.get("proceedings", "")) or official(primary)
               or official(row.get("acceptance", {}).get("url", "")) or official(r.get("program", "")))
        if pub:
            row["proceedings"] = pub


def channel_url(row, channel):
    if channel == "arxiv" and row.get("arxiv"):
        return ARXIV + row["arxiv"]
    if channel == "openreview" and row.get("forum"):
        return FORUM + row["forum"]
    if channel == "proceedings":
        return row.get("proceedings", "")
    return ""

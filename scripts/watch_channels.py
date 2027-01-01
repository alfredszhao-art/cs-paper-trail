"""Weekly per-paper snapshots. Keep successful records across partial failures."""
import argparse
import http.client
import json
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlsplit

from .catalog import load_cases, taxonomy
from .channels import bind, channel_url
from .identifiers import key
from .leads import load_leads
from .monitor import NAMES, read_state, save
from .monitor_sources import SRI_INDEX, digest, fetch, proceedings as detail, text

ERRORS = (OSError, ValueError, TypeError, KeyError, ET.ParseError, subprocess.TimeoutExpired,
          http.client.HTTPException)
FIELDS = {"arxiv": "arxiv", "openreview": "forum", "proceedings": "proceedings"}


def arxiv(batch):
    url = "https://export.arxiv.org/api/query?" + urlencode(dict(id_list=",".join(batch), max_results=len(batch)))
    root = ET.fromstring(fetch(url))
    for node in root.findall("{*}entry"):
        version = node.findtext("{*}id", "").split("/")[-1]
        ident = version.split("v")[0]
        if ident not in batch or not re.fullmatch(r"\d{4}\.\d{4,5}v\d+", version):
            continue
        updated = node.findtext("{*}updated")
        comment = node.findtext("{*}comment") or ""
        if not updated or not node.findtext("{*}title"):
            continue
        withdrawn = re.search(r"\b(?:withdrawn|withdrawal)\b", comment, re.I)
        label = version + (" · 预印本备注含撤回字样" if withdrawn else "")
        yield ident, [digest([version, updated, comment or None]), label]


def preprints(targets):
    result = {}
    ids = sorted(targets)
    failures = 0
    for start in range(0, len(ids), 85):
        if start:
            time.sleep(3.2)
        try:
            result.update(dict(arxiv(ids[start:start + 85])))
            failures = 0
        except ERRORS:
            failures += 1
            if failures >= 3:
                break
    return result, ""


def listing(url):
    """Read one annual table of contents per volume where available."""
    parts = urlsplit(url)
    host, path = parts.netloc, parts.path
    if host == "proceedings.mlr.press" and re.fullmatch(r"/v\d+/[^/]+\.html", path):
        return url.rsplit("/", 1)[0] + "/"
    if host in {"proceedings.neurips.cc", "proceedings.iclr.cc", "papers.nips.cc"}:
        m = re.search(r"/paper/(\d{4})/hash/", path)
        if m:
            prefix = "https://" + host.replace("papers.nips.cc", "proceedings.neurips.cc")
            suffix = "/vol38-main-conference" if m[1] == "2025" and "neurips" in prefix else ""
            return prefix + "/paper_files/paper/" + m[1] + suffix
    if host == "www.ecva.net" and path.startswith("/papers/"):
        return "https://www.ecva.net/papers.php"
    if host == "openaccess.thecvf.com":
        m = re.match(r"/content[/_]([A-Za-z]+)_?(\d{4})/", path)
        if m:
            return f"https://{host}/{m[1].upper()}{m[2]}?day=all"
    return url


def record_key(url):
    return urlsplit(url).path.split("/")[-1].split("-Abstract")[0]


def fingerprint(content):
    if len(content) < 10:
        return None
    marker = re.search(r"\b(retracted|withdrawn|retraction|erratum|corrigendum)\b", content, re.I)
    label = "会议记录" + (" · 含 " + marker[1].lower() + " 字样" if marker else "")
    return [digest(content), label]


def toc(body, site):
    if site == "proceedings.mlr.press":
        blocks = body.split('<div class="paper">')[1:]
    elif site in {"openaccess.thecvf.com", "www.ecva.net"}:
        blocks = re.split(r"<dt\b", body, flags=re.I)[1:]
    else:
        blocks = re.split(r"<li\b", body, flags=re.I)[1:]
    result = {}
    for block in blocks:
        entry = re.split(r"</(?:li|dl|body)>|<script\b", block, maxsplit=1, flags=re.I)[0]
        link = re.search(r"""href=["']?([^"'<>\s]+\.(?:html|php))\b""", entry, re.I)
        if not link:
            continue
        name = record_key(link[1])
        if site == "proceedings.mlr.press":
            entry = entry.split("</div>", 1)[0]
        else:
            entry = entry.partition(">")[2]
        if site in {"openaccess.thecvf.com", "www.ecva.net"}:
            entry = " ".join(entry.split("<dd>", 2)[:2])
        result[name] = fingerprint(text(entry))
    return result


def metadata(body, row):
    # Never count a login page, soft 404 or challenge as a valid snapshot.
    headings = " ".join(text(x) for x in re.findall(r"<(?:title|h1|h2)\b[^>]*>(.*?)</(?:title|h1|h2)>", body, re.I | re.S))
    meta = re.findall(r'<meta\b[^>]*\bname=["\']citation_(?:title|author|doi|date)["\'][^>]*\bcontent=["\'](.*?)["\']\s*/?>',
                      body, re.I)
    content = text(" ".join([headings, *meta]))
    if key(row["title"])[:25] not in key(content):
        return None
    return fingerprint(content)


def public_page(url):
    history = re.fullmatch(r"https://github.com/mlresearch/(v\d+)/commits/HEAD/(_posts/[\w.-]+\.md)", url)
    if history:
        url = f"https://api.github.com/repos/mlresearch/{history[1]}/commits?path={history[2]}&per_page=1"
    args = ["curl", "-fsSL", "--proto", "=https", "--compressed", "--max-redirs", "3",
            "--max-filesize", "48000000", "--max-time", "25" if listing(url) == url else "12",
            "-A", "PaperTrail/1.0 (https://github.com/alfredszhao-art/cs-paper-trail)"]
    if url.endswith(".pdf"):
        args.append("--head")
    response = subprocess.run([*args, url], capture_output=True, timeout=32)
    if response.returncode:
        raise OSError("unavailable")
    return response.stdout.decode("utf-8", errors="replace")


def cvf_program(page, papers):
    # CVF publishes separate annual programs, including names and abstracts.
    edition = re.fullmatch(r"https://openaccess\.thecvf\.com/(CVPR|ICCV)(\d{4})\?day=all", page)
    if not edition or int(edition[2]) < (2023 if edition[1] == "CVPR" else 2025):
        return {}
    venue, year = edition[1].lower(), edition[2]
    schedule = f"https://{venue}.thecvf.com/static/virtual/data/{venue}-{year}-orals-posters.json"
    entries = json.loads(public_page(schedule))["results"]
    titles = defaultdict(list)
    for entry in entries:
        titles[key(entry["name"])].append(entry)
    found = {}
    for url, row in papers.items():
        matches = titles[key(row["title"])]
        # A poster and an oral can share a title. Require the same publisher URL.
        if len(matches) > 1 and all(url == r.get("paper_pdf_url") for r in matches):
            matches = matches[:1]
        if len(matches) == 1 and row["venue"] == edition[1] and row["year"] == int(year):
            record = matches[0]
            names = [author.get("fullname") for author in record.get("authors") or []]
            found[url] = [digest([record["name"], names, record.get("abstract")]), "CVF 会议日程"]
    return found


def proceedings(targets):
    hosts = defaultdict(lambda: defaultdict(dict))
    # Preserve the original full-page watch for detailed ICLR and NeurIPS cases.
    pages = {url for url, row in targets.items() if row["id"].startswith("PT-")
             and urlsplit(url).netloc in {"proceedings.neurips.cc", "proceedings.iclr.cc"}
             and url == row["paper"] and url.endswith(".html")}
    for url, row in targets.items():
        page = url if url in pages else listing(url)
        hosts[urlsplit(page).netloc][page][url] = row

    def scan(site):
        result = {}
        failures = 0
        for page, papers in hosts[site].items():
            if failures >= 4:
                break
            try:
                body = public_page(page)
                if page in pages:
                    results = {page: detail(lambda _: body, page)}
                elif page not in papers:
                    matches = toc(body, site)
                    results = {u: matches.get(record_key(u)) for u in papers}
                elif site == "github.com":
                    history = json.loads(body)
                    results = {page: [digest(history[0]["sha"]), "PMLR 论文条目修订"] if history else None}
                elif page.endswith(".pdf"):
                    fields = re.findall(r"^(?:last-modified|etag|content-length):[^\r\n]+", body, re.I | re.M)
                    results = {page: [digest(fields), "会议材料元数据"] if fields and "application/pdf" in body else None}
                else:
                    results = {page: metadata(body, papers[page])}
                found = {u: v for u, v in results.items() if v}
                result.update(found)
                failures = 0 if found else failures + 1
            except ERRORS:
                failures += 1
            time.sleep(.45)
        if site == "openaccess.thecvf.com":
            for page, papers in hosts[site].items():
                missing = {k: v for k, v in papers.items() if k not in result}
                if missing:
                    try:
                        result.update(cvf_program(page, missing))
                    except ERRORS:
                        continue
        return result

    combined = {}
    with ThreadPoolExecutor(max_workers=6) as workers:
        for found in workers.map(scan, sorted(hosts, key=lambda h: -len(hosts[h]))):
            combined.update(found)
    return combined, ""


class LoginError(Exception):
    pass


def request(path, token="", data=None):
    """Use the fixed API host. Never follow redirects or log response bodies."""
    conn = http.client.HTTPSConnection("api2.openreview.net", timeout=18)
    headers = {"Content-Type": "application/json", "User-Agent": "PaperTrail/1.0"}
    if token:
        headers["Authorization"] = "Bearer " + token.removeprefix("Bearer ")
    try:
        conn.request("POST" if data else "GET", path, json.dumps(data) if data else None, headers)
        response = conn.getresponse()
        if response.status in (401, 403):
            raise LoginError
        if response.status != 200:
            raise OSError("unavailable")
        return json.loads(response.read(24000000))
    finally:
        conn.close()


def forum_snapshot(ident, notes):
    public = {}
    for note in notes:
        if "everyone" not in (note.get("readers") or []) or note.get("forum") != ident:
            continue
        fields = {}
        for name in ("venueid", "venue", "decision"):
            field = note.get("content", {}).get(name, {})
            if isinstance(field, dict) and field.get("value") and "everyone" in (field.get("readers") or ["everyone"]):
                fields[name] = field.get("value")
        public[note["id"]] = [note.get("mdate"), fields]
    if ident not in public:
        return None
    label = f"公开回复 {len(public) - 1} 条"
    if any("decision" in values for _, values in public.values()):
        label += " · 有公开决定"
    if "withdrawn" in str(public[ident][1]).lower():
        label += " · 论坛标记撤回"
    return [digest(public), label]


def forums(targets):
    result = {}
    token = os.environ.get("OPENREVIEW_TOKEN", "").strip()
    user = os.environ.get("OPENREVIEW_USERNAME", "").strip()
    password = os.environ.get("OPENREVIEW_PASSWORD", "")
    if not token and not (user and password):
        return result, "pending"
    try:
        if not token:
            token = request("/login", data={"id": user, "password": password}).get("token")
            if not token:
                return result, "auth"
        failures = 0
        for ident in sorted(targets):
            try:
                query = urlencode(dict(forum=ident, limit=1000, select="id,forum,readers,mdate,content.venueid,content.venue,content.decision"))
                page = request("/notes?" + query, token)
                notes = page["notes"]
                if len(notes) != page.get("count", len(notes)) or len(notes) >= 1000:
                    raise ValueError("partial forum")
                row = forum_snapshot(ident, notes)
                if row:
                    result[ident] = row
                failures = 0
            except ERRORS:
                failures += 1
                if failures >= 4:
                    break
            time.sleep(.3)
    except LoginError:
        return result, "auth"
    except ERRORS:
        return result, "unavailable"
    return result, ""


def update(state, rows, name, read, now, force=False):
    field = FIELDS[name]
    stamp = now.isoformat(timespec="seconds")
    week = max(state["weeks"])
    log = state["weeks"][week]
    check = state["checks"].setdefault(name, {})
    records = state.setdefault("channels", {}).setdefault(name, {})
    targets = {row[field]: row for row in reversed(rows) if row.get(field)}
    if name not in state.get("migrated", []):
        for ident, row in targets.items():
            previous = state.get("snapshots", {}).get(name, {}).get(row["id"])
            if previous and (name == "arxiv" and previous[1].split("v")[0] == ident
                             or name == "proceedings" and row["paper"] == ident):
                records.setdefault(ident, ["", *previous])
        state.setdefault("migrated", []).append(name)
    due = {k: r for k, r in targets.items() if force or records.get(k, [None])[0] != week}
    if not due and check.get("bound") == len(targets) and not check.get("failed"):
        return
    results, reason = read(due) if due else ({}, "")
    for k in sorted(results):
        old = records.get(k)
        new = results[k]
        switched = old and {old[2], new[1]} == {"CVF 会议日程", "会议记录"}
        if old and old[1:] != new and not switched:
            note = old[2] + " → " + new[1] if old[2] != new[1] else "内容更新 · " + new[1]
            entry = [stamp[:10], name, targets[k]["id"], note, channel_url(targets[k], name)]
            if entry not in log["events"]:
                log["events"].append(entry)
        records[k] = [week, *new]
    count = sum(records.get(k, [None])[0] == week for k in targets)
    failed = len(due) - len(results)
    check.update(attempt=stamp, week=week, bound=len(targets), size=count, failed=bool(failed) and reason != "pending",
                 unavailable=failed, reason=reason)
    if results:
        check["success"] = stamp
    print(f"{name}: {count}/{len(targets)} checked this week, {failed} unavailable {reason}", flush=True)


def public_status(state, rows, now, force=False, get=fetch):
    """A secondary public index, not a substitute for OpenReview discussions."""
    week = max(state["weeks"])
    check = state["checks"].setdefault("sri_status", {})
    if check.get("week") == week and not force:
        return
    stamp = now.isoformat(timespec="seconds")
    check["attempt"] = stamp
    check["failed"] = True
    targets = {r["forum"]: r for r in rows if r.get("forum") and r["venue"] == "ICLR"}
    old = state.setdefault("snapshots", {}).get("sri_status", {})
    found = {}
    try:
        index = json.loads(get(SRI_INDEX))
        for values in index["rows"]:
            row = dict(zip(index["cols"], values))
            ident = row["id"]
            item = targets.get(ident)
            if item and row["year"] == item["year"] and key(row["title"]) == key(item["title"]):
                found[ident] = row["status"]
    except ERRORS:
        return
    if not found or len(found) < len(old) * .9:
        return
    log = state["weeks"][week]
    for ident, status in found.items():
        if ident in old and old[ident] != status:
            change = f"来源状态待核 · {old[ident]} → {status}"
            event = [stamp[:10], "sri_status", targets[ident]["id"], change, ""]
            if event not in log["events"]:
                log["events"].append(event)
    state["snapshots"]["sri_status"] = old | found
    missing = set(old).intersection(targets) - found.keys()
    check.update(success=stamp, size=len(found), failed=bool(missing))
    if not missing:
        check["week"] = week
    print(f"ETH SRI status: {len(found)} public records", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weekly", action="store_true")
    parser.add_argument("--openreview", action="store_true")
    args = parser.parse_args()
    state = read_state()
    cases = load_cases(taxonomy())
    rows = cases + [p for p in load_leads(cases) if not p["case_id"]]
    bind(rows, state)
    now = datetime.now(timezone(timedelta(hours=8)))
    if args.openreview:
        update(state, rows, "openreview", forums, now, args.weekly)
    else:
        public_status(state, rows, now, args.weekly)
        with ThreadPoolExecutor(max_workers=2) as workers:
            tasks = [workers.submit(update, state, rows, name, task, now, args.weekly)
                     for name, task in (("arxiv", preprints), ("proceedings", proceedings))]
            for task in tasks:
                task.result()
    log = state["weeks"][max(state["weeks"])]
    log["errors"] = [k for k in NAMES if state["checks"].get(k, {}).get("failed")]
    save(state)


if __name__ == "__main__":
    main()

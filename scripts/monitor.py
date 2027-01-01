"""Daily notice matching and weekly snapshot diffs. No automatic findings or case edits."""
import argparse
import csv
import subprocess
import xml.etree.ElementTree as ET
import json
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from . import monitor_sources as feeds
from .catalog import ROOT, load_cases, taxonomy
from .identifiers import DBLP, assign, match, neurips_record, query, stream
from .leads import load_leads
from .surveys import load_surveys
from .validate import require

STATE = ROOT / ".cache/watch/state.json"
DAILY = {"rw": "Retraction Watch", "cr": "Crossref 变更通知"}
WEEKLY = {"catalog": "站内收录、线索与档案", "dblp": "DBLP 书目匹配",
          "titles": "Crossref DOI 书目", "mo": "Metascience Observatory", "bl": "Blacklight",
          "sri": "ETH SRI 逐案记录", "sri_status": "ETH SRI 公开投稿状态",
          "arxiv": "arXiv 版本", "proceedings": "会议官网与论文集",
          "openreview": "OpenReview 公开讨论与决定",
          "discussion": "档案关联的 GitHub 讨论", "inbox": "本站更正与回应投稿"}
NAMES = DAILY | WEEKLY


def read_state(path=STATE):
    if not path.exists():
        return {}
    state = json.loads(path.read_text(encoding="utf-8"))
    require(state.get("schema") == 1, "未知监控快照格式")
    return state


def catalog(rows, surveys):
    data = {}
    for r in rows:
        data[r["id"]] = [feeds.digest([r["title"], r["paper"], r.get("reports"), r.get("timeline"),
                                       r.get("outcome"), r.get("sources")]), "站内记录"]
    for r in surveys:
        data[r["doi"]] = [feeds.digest(r), "期刊与预印本"]
    return data


def changes(old, new, source, targets):
    """First successful read per source is a baseline. A disappearance is never a retraction."""
    if old is None:
        return
    for key, value in new.items():
        if value == old.get(key):
            continue
        if source in {"mo", "bl"} and key not in targets:
            if key not in old:
                yield key, "待筛选"
            continue
        if key not in old:
            yield key, "新增 · " + value[1]
        elif old[key][1] != value[1]:
            yield key, old[key][1] + " → " + value[1]
        else:
            yield key, "内容更新 · " + value[1]
    if source in {"mo", "bl", "catalog"}:
        for key in sorted(old.keys() - new.keys()):
            if source == "catalog" or key in targets:
                yield key, "本次清单未列出，待核对"


def new_identifiers(get, rows, state, now):
    # Revisit unmatched editions in rotation. New papers always take priority.
    lookup = state.setdefault("lookup", {})
    batches = {}
    for r in rows:
        venue = stream(r["venue"])
        if "doi" in r or not re.fullmatch(r"[a-z]+", venue):
            continue
        stamp = lookup.get(r["id"], "")
        if stamp < (now - timedelta(days=84)).date().isoformat():
            batches.setdefault(venue, []).append(r)
    selected = sorted(batches, key=lambda k: min(lookup.get(r["id"], "") for r in batches[k]))[:6]
    incoming = {}
    for name in selected:
        group = batches[name]
        q = query_url(name, min(r["year"] for r in group))
        results = match(group, [get(q, "text/csv")])
        incoming.update(results)
        if name == "nips":
            for row in group:
                if row["id"] not in incoming and (record := neurips_record(row, get)):
                    incoming[row["id"]] = record
    state.setdefault("identifiers", {}).update(incoming)
    lookup.update({r["id"]: now.date().isoformat() for name in selected for r in batches[name]})
    assign(rows, state.get("identifiers"))
    return sum(len(batches[name]) for name in selected)


def query_url(name, year):
    return DBLP + "?" + urlencode({"query": query([name], year)})


def refresh(state, rows, cases, surveys, now, get=feeds.fetch, force=False):
    date = now.date().isoformat()
    week = now.strftime("%G-W%V")
    stamp = now.isoformat(timespec="seconds")
    state.setdefault("schema", 1)
    state.setdefault("created", stamp)
    checks = state.setdefault("checks", {})
    snapshots = state.setdefault("snapshots", {})
    history = state.setdefault("weeks", {})
    log = history.setdefault(week, {"events": [], "candidates": [], "errors": [], "start": date})
    log.update(end=stamp)
    state["checked"] = stamp
    assign(rows, state.get("identifiers"))
    targets = set()
    failed = []

    def event(name, key, message, notice=""):
        record = [date, name, key, message, notice]
        if message == "待筛选":
            log["candidates"].append([date, name, key])
        elif record not in log["events"]:
            log["events"].append(record)

    def run(name, task):
        check = checks.setdefault(name, {})
        if not force and name in WEEKLY and check.get("week") == week:
            return
        check["attempt"] = stamp
        try:
            count = task()
        except (OSError, ValueError, KeyError, IndexError, TypeError, RuntimeError,
                ET.ParseError, subprocess.TimeoutExpired, csv.Error) as error:
            failed.append(name)
            check["failed"] = True
            print(f"::warning::{name} failed ({type(error).__name__}). Previous snapshot retained.", flush=True)
            return
        check.update(success=stamp, size=count, week=week, failed=False)
        print(name, count, flush=True)

    def snapshot(name, task):
        def collect():
            previous = snapshots.get(name)
            new = task()
            if name in {"mo", "bl", "catalog"}:
                require(len(new) >= {"mo": 800, "bl": 450, "catalog": 3000}[name] and
                        len(new) >= len(previous or {}) * .9, "快照异常缩小")
            for k, message in changes(previous, new, name, targets):
                event(name, k, message)
            snapshots[name] = new
            return len(new)
        run(name, collect)

    def notices(name, task):
        def collect():
            data, count = task()
            previous = snapshots.get(name)
            state.setdefault("baseline", {}).setdefault(name, data)
            for ident, (number, kind, link, when) in data.items():
                if previous is None or previous.get(ident) == data[ident]:
                    continue
                # Do not report the same announcement again when a second service indexes it.
                if any([number, kind, link] == row[:3] for src in ("rw", "cr", "titles")
                       for row in snapshots.get(src, {}).values()):
                    continue
                event(name, number, "新匹配 · " + kind, link)
            if previous and name != "cr":
                for ident in previous.keys() - data.keys():
                    number = previous[ident][0]
                    if number in targets and not (name == "titles" and number in state.get("missing", [])):
                        event(name, number, "本次未见原标记，需复查")
            if previous and name == "titles":
                data.update({key: row for key, row in previous.items() if row[0] in state.get("missing", [])})
            snapshots[name] = ((previous or {}) | data) if name == "cr" else data
            return count
        run(name, collect)

    run("dblp", lambda: new_identifiers(get, rows, state, now))
    targets.update(r["doi"] for r in [*rows, *surveys] if r.get("doi"))
    since = datetime.fromisoformat(checks.get("cr", {}).get("success", stamp)) - timedelta(days=2)
    notices("rw", lambda: feeds.retraction_watch(get, targets))
    notices("cr", lambda: feeds.crossref(get, targets, since.date().isoformat()))
    def check_titles():
        records, count, missing = feeds.title_notices(get, sorted(targets))
        if "missing" in state:
            for number in sorted(set(missing) - set(state["missing"])):
                event("titles", number, "本次书目未返回，待核对")
            for number in sorted((set(state["missing"]) - set(missing)) & targets):
                event("titles", number, "本次已返回书目")
        state["missing"] = missing
        return records, count

    # Refresh added DOI records even if the rest of this week's survey is complete.
    if checks.get("titles", {}).get("week") == week and log.get("scope") != len(targets):
        checks["titles"].pop("week")
    notices("titles", check_titles)
    snapshot("catalog", lambda: catalog(rows, surveys))
    snapshot("mo", lambda: feeds.observatory(get))
    snapshot("bl", lambda: feeds.blacklight(get))
    snapshot("sri", lambda: feeds.sri(get, cases))
    snapshot("discussion", lambda: feeds.github(get, cases))
    snapshot("inbox", lambda: feeds.submissions(get))

    log["errors"] = [k for k in NAMES if checks.get(k, {}).get("failed")]
    log["scope"] = len(targets)
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weekly", action="store_true", help="Also retry all weekly feeds")
    args = parser.parse_args()
    state = read_state()
    cases = load_cases(taxonomy())
    rows = cases + [p for p in load_leads(cases) if not p["case_id"]]
    now = datetime.now(timezone(timedelta(hours=8)))
    failed = refresh(state, rows, cases, load_surveys(), now, force=args.weekly)
    save(state)
    if failed:
        print("Incomplete:", ", ".join(failed))


def save(state):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    tmp.replace(STATE)


if __name__ == "__main__":
    main()

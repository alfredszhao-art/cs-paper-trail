"""Source-backed current state. Never classify the wording of reports or leads."""
from urllib.parse import parse_qs, urlsplit

EVENTS = {"response", "decision", "sanction", "review", "check", "reversal"}
PUBLICATION_CLOSED = {"retracted", "withdrawn"}


def forum_id(link):
    url = urlsplit(link)
    if url.hostname == "openreview.net" and url.path in ("/forum", "/pdf"):
        ids = parse_qs(url.query).get("id", [])
        if len(ids) == 1:
            return ids[0]


def substantive(timeline):
    return [e for e in timeline if e["type"] != "check"]


def derive(row, tax):
    """Timeline is in recording order. Indices point back to the intact history."""
    history = row["timeline"]
    removed = {key for e in history for key in e.get("supersedes", [])}
    current = [i for i, e in enumerate(history) if e.get("id") not in removed]
    by_type = {}
    for i in current:
        e = history[i]
        by_type.setdefault(e["type"], []).append(i)

    def last(kind):
        return by_type.get(kind, [None])[-1]

    def result(kind):
        i = last(kind)
        return history[i].get("result") if i is not None else None

    # The legacy disposition describes the publication, independently of the
    # evidence level. A source link or a correction is never itself a verdict.
    resolution = row["resolution"]
    closed = resolution in PUBLICATION_CLOSED
    decided = bool(by_type.get("decision") or by_type.get("sanction"))
    resolved = result("review") in {"clarified", "rebutted"}
    flags = []
    if any(history[i]["result"] == "misconduct" for i in by_type.get("decision", [])):
        flags.append("finding")
    if closed:
        flags.append("withdrawn")
    pending = resolution in {"unconfirmed", "investigation", "withdrawal-announced",
                             "withdrawal-requested", "preprint-withdrawn"}
    if last("response") is not None and pending and not (decided or resolved):
        flags.append("responded")
    checks = [i for i in by_type.get("check", []) if history[i].get("result") != "checked"]
    search = max(checks, key=lambda i: (history[i]["checked_on"], i), default=None)
    if (search is not None and history[search]["result"] == "no-decision"
            and not (closed or decided or resolved) and resolution != "investigation"):
        flags.append("no-decision")
    if resolved:
        flags.append("resolved")

    claim = row.get("claim")
    if claim:
        issue = [claim["zh"], claim["en"]]
    else:
        english = tax["kinds"].get(row["kind"]) or ", ".join(tax["issues"][key][1] for key in row["issues"])
        issue = [row["kind"], english]
    paper_id = forum_id(row["paper"])
    cohorts = [key for key, group in tax["cohorts"].items()
               if row["venue"] == group["venue"] and row["year"] == group["year"]
               and paper_id in group["openreview"]]
    checked = [i for i in current if history[i].get("checked_on")]
    return {
        "issue": issue, "flags": flags, "cohorts": cohorts, "openreview": paper_id,
        "current": current, "disposition": last("disposition"), "search": search,
        "last_check": max(checked, key=lambda i: (history[i]["checked_on"], i), default=None),
        "latest": next((i for i in reversed(current) if history[i]["type"] != "check"), None),
    }

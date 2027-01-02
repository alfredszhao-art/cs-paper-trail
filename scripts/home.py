"""Build the public investigation desk from existing records, without loading the index."""
import csv
import json
from decimal import Decimal
from hashlib import sha256
from html import escape
from string import Template

from .catalog import ISSUE, REPO, ROOT, read
from .validate import require, url

FLAME = "PT-2027-I14"
SHINE = "L-5cecc1b82ab3"


def text(zh, en):
    return f'<span data-en="{escape(en)}">{escape(zh)}</span>'


def ref(href, zh, en):
    url(href)
    return f'<a href="{escape(href)}" target="_blank" rel="noopener noreferrer">{text(zh, en)} ↗</a>'


def source(row, key):
    return next(s["url"] for s in row["sources"] if s["id"] == key)


def question_cards(papers, questions):
    """Bind each reading note to its exact public report, independent of assignment focus."""
    seen = set()
    for item in questions:
        key = item["id"]
        require(key not in seen and key in papers, f"Check homepage question ID: {key}")
        seen.add(key)
        paper = papers[key]
        if paper["case_id"] or paper.get("resolution"):
            continue
        report = next((r for r in paper["reports"] if r["url"] == item["source"]), None)
        require(report and report.get("report_type") == "concern", f"Check homepage source for {key}")
        reply = next((r["url"] for r in report.get("links", []) if r["label"] == "后续回应"), None)
        follow = ref(reply, "回应原文", "Reply") if reply else ""
        yield f"""
        <article class="question" data-paper="{key}">
          <div class="byline"><strong>{escape(item['name'])}</strong> {escape(paper['venue'])} {escape(str(paper['year']))}
            {ref(report['url'], *item['by'])}</div>
          <h2>{text(*item['headline'])}</h2>
          <p>{text(*item['detail'])}</p>
          <p class="follow"><strong>{text("后续", "Follow-up")}</strong>{text(*item['follow'])} {follow}</p>
          <div class="references">
            <a data-local href="?view=questions&amp;case={key}">{text("出处与说明", "Sources and context")} →</a>
            {ref(paper['paper'], "论文", "Paper")}
          </div>
        </article>"""


def developments(rows, tax):
    """Choose at most one active source per case, not one example per status."""
    for row in rows:
        events = [row["timeline"][i] for i in row["progress"]["current"]]
        record = next((e for e in reversed(events) if e["type"] in ("reversal", "decision")
                       or (e["type"] == "review" and e["result"] in ("clarified", "rebutted"))), None)
        if record:
            if record["type"] == "decision":
                label = ("正式不端认定", "Misconduct finding") if record["result"] == "misconduct" else ("正式决定", "Decision")
            elif record["type"] == "reversal":
                label = ("原结论已撤销", "Reversal")
            else:
                label = tax["resolution"][record["result"]]
        else:
            record = next((e for e in reversed(events) if e["type"] == "disposition"), None)
            response = next((e for e in reversed(events) if e["type"] == "response"), None)
            if response and (not record or row["resolution"] == "clarified"):
                record = response
                label = (("作者澄清", "Authors’ clarification") if row["resolution"] == "clarified"
                         else ("作者回应", "Author response"))
            elif record:
                label = tax["resolution"][row["resolution"]]
            else:
                continue
        yield row, record, label


def latest_sanction(row, event):
    if event["type"] in ("reversal", "review"):
        return None
    active = (row["timeline"][i] for i in row["progress"]["current"])
    return max((e for e in active if e["type"] == "sanction"),
               key=lambda e: (e.get("occurred_on", ""), e["recorded_at"]), default=None)


def outcome_date(event):
    """Only display sourced event dates. Never sort by ingestion."""
    if event.get("occurred_on"):
        label = {
            "decision": ("调查公告", "Decision published"),
            "reversal": ("撤销公告", "Reversal published"),
            "disposition": ("公开记录", "Public record"),
            "sanction": ("处分公告", "Sanction published"),
        }.get(event["type"], ("公开日期", "Published"))
        return event["occurred_on"], text(*label)
    return "", text("公开日期未记录", "Date not recorded")


def paper_info(row):
    key = row["id"]
    authors = row.get("authors")
    if authors:
        byline = (text("论文署名", "Byline") + " · " + escape(", ".join(authors)) + " " +
                  ref(source(row, row["authors_source"]), "署名出处", "Byline source"))
    else:
        byline = text("档案未收录公开署名。", "No public byline on file.")
    return f"""
        <details class="publication">
          <summary>{text("论文与署名", "Paper and byline")}</summary>
          <div>
            <a href="{escape(row['paper'])}" target="_blank" rel="noopener noreferrer">{escape(row['title'])} ↗</a>
            <p>{byline}</p>
            {ref(ISSUE + "correction.yml&case=" + key, "补充处理结果或纠错", "Add an outcome or correction")}
          </div>
        </details>"""


def update_cards(rows, tax):
    """One card per case. All labels, links and dates come from active events."""
    cards = []
    for row, event, label in developments(rows, tax):
        key, status = row["id"], row["resolution"]
        sanction = latest_sanction(row, event)
        groups = []
        if status in {"withdrawn", "retracted"}:
            groups.extend(("closed", status))
        if sanction or event["type"] in ("decision", "reversal"):
            groups.append("accountability")
        if status in {"corrected", "clarified", "rebutted", "replaced"} or event["type"] == "review":
            groups.append("corrections")
        if not groups:
            groups.append("responses")
        day, kind = outcome_date(event)
        penalty = ""
        if sanction:
            if sanction.get("occurred_on", "") > day:
                day, kind = outcome_date(sanction)
            penalty = (f'<p class="penalty"><strong>{text("处分", "Sanction")} · '
                       f'{escape(sanction["body"])}</strong> '
                       f'{text(sanction["summary"], sanction["summary_en"])} '
                       f'{ref(source(row, sanction["source"]), "处分原文", "Source")}</p>')
        stamp = f'<time datetime="{day}">{day}</time>' if day else ""
        name = escape(row["title"])
        summary = text(event["summary"], event.get("summary_en") or event["summary"])
        if event["summary"] == label[0] or (event["type"] == "disposition" and not event.get("summary_en")):
            summary = text("涉及的疑点", "Concern") + " · " + text(*row["progress"]["issue"])
        if event.get("body"):
            summary = escape(event["body"]) + " · " + summary
        links = ref(source(row, event["source"]), "查阅依据", "Source")
        if event["type"] == "disposition":
            responses = [row["timeline"][i] for i in row["progress"]["current"]
                         if row["timeline"][i]["type"] == "response"]
            if responses:
                reply = responses[-1]
                if status == "withdrawal-requested":
                    summary = text(*row["progress"]["issue"]) + " · " + summary
                else:
                    summary += " " + text(reply["summary"], reply.get("summary_en") or reply["summary"])
                if reply["source"] != event["source"]:
                    links += " " + ref(source(row, reply["source"]), "回应出处", "Response source")
        if key == FLAME:
            links += f' <a data-local href="?view=checks">{text("本站复算", "Our check")} →</a>'
        badge = text(*label)
        if "closed" in groups and event["type"] != "disposition":
            badge = text(*tax["resolution"][status]) + " · " + badge
        cards.append((day, f"""
        <article class="development-item" data-paper="{key}" data-groups="{' '.join(groups)}"
                 data-outcome="{status}">
          <div class="stamp">{stamp}{kind}</div>
          <div class="development-copy">
            <div class="outcome-meta"><strong>{badge}</strong> {escape(row['venue'])} {row['year']}</div>
            <h2>{name}</h2>
            <p>{summary}</p>
            {penalty}
            <div class="references">{links}
              <a data-local class="case-link" href="?view=updates&amp;case={key}">{text("事件档案", "Case history")} →</a>
            </div>
            {paper_info(row)}
          </div>
        </article>"""))
    # Dates without a reliable source stay at the end. Preserve case order within a day.
    for _, card in sorted(cards, key=lambda entry: entry[0], reverse=True):
        yield card


def comparison(folder):
    with (folder / "comparison.csv").open(encoding="utf-8") as handle:
        scores = list(csv.DictReader(handle))
    with (folder / "averages.csv").open(encoding="utf-8") as handle:
        averages = {r["model"]: r for r in csv.DictReader(handle) if r["metric"] == "AP"}
    rows = []
    for model in dict.fromkeys(r["model"] for r in scores):
        rows.append(f'<tbody><tr><th colspan="5" scope="rowgroup">{escape(model)}</th></tr>')
        for score in scores:
            if score["model"] == model:
                cells = "".join(f"<td>{escape(score[k])}</td>" for k in ("dataset", "metric", "published", "seed42", "corrected"))
                rows.append(f"<tr>{cells}</tr>")
        rows.append("</tbody>")

    def gap(key):
        diff = Decimal(averages["FLAME"][key]) - Decimal(averages["SparseViT"][key])
        return f"{diff * 100:.2f}"

    def matches(key):
        return sum(s[key] == s["seed42"] for s in scores)

    return dict(score_rows="".join(rows), total=len(scores), before=matches("published"),
                after=matches("corrected"), old_gap=gap("recomputed_original"), new_gap=gap("recomputed_corrected"))


def homepage(rows, papers, tax):
    case = next(r for r in rows if r["id"] == FLAME)
    by_id = {p["id"]: p for p in papers}
    shine = by_id[SHINE]
    bundle = f"checks/{SHINE}/0012"
    counts = json.loads((ROOT / bundle / "counts.json").read_text(encoding="utf-8"))["counts"]
    questions = read("website/questions.yaml")
    cards = list(question_cards(by_id, questions))
    report = next(r for r in shine["reports"] if r["url"].endswith("AI-Connection-1-265.pdf#page=104"))
    template = Template((ROOT / "website/home.html").read_text(encoding="utf-8"))
    return template.substitute(
        **comparison(ROOT / "checks/L-0e3913571184/0014"),
        flame=FLAME, original=escape(source(case, "original")), response=escape(source(case, "correction")),
        report=escape(source(case, "main")), replay=escape(source(case, "replay")),
        shine=SHINE, shine_paper=escape(shine["paper"]), shine_report=escape(report["url"]),
        checks=f"{REPO}/blob/main/{bundle}/checks.csv",
        sample=int(counts["sample"]), matched=int(counts["sample_cap_pass"]), strict=int(counts["sample_raw_pass"]),
        questions="".join(cards), updates="".join(update_cards(rows, tax)),
    )


def index_page(rows, papers, tax):
    index = (ROOT / "website/index.html").read_text(encoding="utf-8")
    index = index.replace('<base href="../">', '<base href="./">')
    # A cached copy of app.js expects the old page structure. Version these
    # dependencies by content, leaving the public catalog URLs unchanged.
    for name in ("home.js", "home.css", "app.js", "style.css"):
        asset = "website/" + name
        version = sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
        index = index.replace(f'"{asset}"', f'"{asset}?v={version}"')
    return index.replace("<!-- investigations -->", homepage(rows, papers, tax))

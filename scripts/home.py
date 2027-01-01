"""Build the public investigation desk from existing records, without loading the index."""
import csv
import json
from decimal import Decimal
from hashlib import sha256
from html import escape
from string import Template

from .catalog import ISSUE, REPO, ROOT, by_update, read
from .leads import PRIORITY_FOCUS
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
    """Questions are prompts, never an additional source of assignments or verdicts."""
    seen = set()
    for item in questions:
        key = item["id"]
        require(key not in seen and key in papers, f"Check homepage question ID: {key}")
        seen.add(key)
        paper = papers[key]
        if paper["case_id"] or paper.get("resolution"):
            continue
        reports = [r for r in paper["reports"] if r["url"].endswith(item["source"])]
        require(len(reports) == 1, f"Check homepage source for {key}")
        report = reports[0]
        if report.get("focus") not in PRIORITY_FOCUS:
            continue
        kind = item["kind"]
        require(kind in {"table", "code", "data"}, f"Unknown question type: {kind}")
        links = {x["label"]: x["url"] for x in report.get("links", [])}
        doc = ref(links.get("原文定位", paper["paper"]), "论文原文", "Paper")
        references = [doc, ref(report["url"], "质疑出处", "Report")]
        for label, en in [("后续回应", "Reply"), ("指标计算", "Metrics"), ("评测代码", "Code"),
                          ("RevisitNSF 表 2", "RevisitNSF Table 2"), ("表 1", "Table 1")]:
            if label in links:
                references.append(ref(links[label], label, en))
        if key == SHINE:
            references.append(ref(f"{REPO}/issues/12", "已有复核 #12", "Prior check #12"))
        task = {k: paper[k] for k in ("id", "title", "venue", "year", "review_issues") if k in paper}
        task.update(source=report["url"], paper=links.get("原文定位", paper["paper"]), focus=report["focus"])
        yield f"""
        <details class="question" data-kind="{kind}" data-paper="{key}">
          <summary><span class="slug">{escape(item['name'])}<small>{escape(paper['venue'])} {paper['year']}</small></span>
            {text(*item['question'])}</summary>
          <div class="question-body">
            <p>{text(*item['test'])}</p>
            <div class="references">{' '.join(references)}</div>
            <div class="actions">
              <button type="button" data-task="{escape(json.dumps(task, ensure_ascii=False))}" aria-live="polite">{text("复制给 AI 核查", "Copy task for AI")}</button>
              <a data-local href="participate.html?id={key}">{text("讨论与提交", "Discuss or submit")} →</a>
              <a data-local href="?view=work&amp;case={key}">{text("完整记录", "Full record")}</a>
            </div>
          </div>
        </details>"""


def developments(rows, tax):
    """One example per outcome, with the latest relevant, non-superseded source."""
    seen = set()
    for row in by_update(rows):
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
            if not record:
                continue
            label = tax["resolution"][row["resolution"]]
            if row["resolution"] == "clarified":
                response = next((e for e in reversed(events) if e["type"] == "response"), None)
                if response:
                    label = ("作者澄清", "Authors’ clarification")
                    record = response
        if label[0] in seen:
            continue
        seen.add(label[0])
        yield row, record, label


def update_cards(rows, tax):
    for row, event, label in developments(rows, tax):
        key = row["id"]
        name = "FLAME" if key == FLAME else row["title"].split(": ")[0]
        if "occurred_on" in event:
            date = text("公开于", "Public on") + " " + escape(event["occurred_on"])
        else:
            date = text("本站记录于", "Logged on") + " " + escape(event["recorded_at"][:10])
        issuer = escape(event["body"]) + " · " if event.get("body") else ""
        summary = text(event["summary"], event.get("summary_en") or event["summary"])
        if event["summary"] == label[0]:
            summary = text("涉及的疑点", "Concern") + " · " + text(*row["progress"]["issue"])
        cited = ref(source(row, event["source"]), "查阅依据", "Source")
        yield f"""
        <article class="development-item" data-paper="{key}">
          <div class="slug">{text(*label)}<small>{date}</small></div>
          <div>
            <h2>{escape(name)} <small>{escape(row['venue'])} {row['year']}</small></h2>
            <p>{issuer}{summary}</p>
            <div class="references">{cited}
              <a data-local href="?view=updates&amp;case={key}&amp;section=timeline">{text("查看时间线", "Timeline")}</a>
              {ref(ISSUE + "correction.yml&case=" + key, "补充进展", "Send an update")}
            </div>
          </div>
        </article>"""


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
    for name in ("home.js", "home.css", "app.js", "tasks.js"):
        asset = "website/" + name
        version = sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
        index = index.replace(f'"{asset}"', f'"{asset}?v={version}"')
    return index.replace("<!-- investigations -->", homepage(rows, papers, tax))

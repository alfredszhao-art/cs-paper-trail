"""Build the public investigation desk from existing records, without loading the index."""
import csv
import json
from datetime import date
from decimal import Decimal
from hashlib import sha256
from html import escape
from string import Template

from .catalog import ISSUE, REPO, ROOT, read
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
            if not record:
                continue
            label = tax["resolution"][row["resolution"]]
            if row["resolution"] == "clarified":
                response = next((e for e in reversed(events) if e["type"] == "response"), None)
                if response:
                    label = ("作者澄清", "Authors’ clarification")
                    record = response
        yield row, record, label


def latest_sanction(row, event):
    if event["type"] in ("reversal", "review"):
        return None
    active = (row["timeline"][i] for i in row["progress"]["current"])
    return max((e for e in active if e["type"] == "sanction"),
               key=lambda e: (e.get("occurred_on", ""), e["recorded_at"]), default=None)


def cited_url(row, key):
    return key if key.startswith("https://") else source(row, key)


def outcome_date(row, event, note):
    """An exact event date takes priority over a dated source update. Never sort by ingestion."""
    if event.get("occurred_on"):
        label = {
            "decision": ("调查公告", "Decision published"),
            "reversal": ("撤销公告", "Reversal published"),
            "disposition": ("公开记录", "Public record"),
            "sanction": ("处分公告", "Sanction published"),
        }.get(event["type"], ("公开日期", "Published"))
        return event["occurred_on"], text(*label)
    when = note.get("when")
    if not when:
        return "", text("日期待核", "Date unverified")
    day = date.fromisoformat(when["day"]).isoformat()
    return day, ref(cited_url(row, when["url"]), *when["label"])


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


def update_cards(rows, tax, notes=None):
    """Reading notes can add detail and links, never a new case or publication status."""
    cards = []
    for row, event, label in developments(rows, tax):
        key, status = row["id"], row["resolution"]
        note = (notes or {}).get(key, {})
        # Legacy dispositions have no event ID. A replacement must have one.
        if note.get("pin") != [status, event.get("id", event["source"])]:
            note = {}
        sanction = latest_sanction(row, event)
        groups = []
        if status in {"withdrawn", "retracted"}:
            groups.extend(("closed", status))
        if sanction or event["type"] in ("decision", "reversal") or note.get("accountability"):
            groups.append("accountability")
        if status in {"corrected", "clarified", "rebutted", "replaced"} or event["type"] == "review":
            groups.append("corrections")
        if not groups:
            groups.append("pending")
        day, kind = outcome_date(row, event, note)
        penalty = ""
        if sanction:
            if sanction.get("occurred_on", "") > day:
                day, kind = outcome_date(row, sanction, {})
            penalty = (f'<p class="penalty"><strong>{text("处分", "Sanction")} · '
                       f'{escape(sanction["body"])}</strong> '
                       f'{text(sanction["summary"], sanction["summary_en"])} '
                       f'{ref(source(row, sanction["source"]), "处分原文", "Source")}</p>')
        stamp = f'<time datetime="{day}">{day}</time>' if day else ""
        name = text(*note["title"]) if note else escape(row["title"])
        if note:
            summary = text(*note["detail"])
            # Do not link the same statement twice when its sanction enters the case.
            penalty_url = source(row, sanction["source"]) if sanction else None
            links = " ".join(ref(href, zh, en) for link, zh, en in note["links"]
                             if (href := cited_url(row, link)) != penalty_url)
        else:
            summary = text(event["summary"], event.get("summary_en") or event["summary"])
            if event["summary"] == label[0]:
                summary = text("涉及的疑点", "Concern") + " · " + text(*row["progress"]["issue"])
            if event.get("body"):
                summary = escape(event["body"]) + " · " + summary
            links = ref(source(row, event["source"]), "查阅依据", "Source")
        if key == FLAME:
            links += f' <a data-local href="?view=home">{text("本站复算", "Our check")} →</a>'
        badge = text(*label)
        if "closed" in groups and event["type"] != "disposition":
            badge = text(*tax["resolution"][status]) + " · " + badge
        cards.append((day, f"""
        <article class="development-item" data-paper="{key}" data-groups="{' '.join(groups)}"
                 data-outcome="{status}"{'' if 'closed' in groups else ' hidden'}>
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
        questions="".join(cards), updates="".join(update_cards(rows, tax, read("website/outcomes.yaml"))),
        retracted=sum(r["resolution"] == "retracted" for r in rows),
        withdrawn=sum(r["resolution"] == "withdrawn" for r in rows),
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

"""Build the public investigation desk from existing records, without loading the index."""
import csv
import json
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from html import escape
from string import Template

from .catalog import ISSUE, REPO, ROOT, read, timestamp
from .sri import SOURCE as SRI_SOURCE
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


def concern_index(papers):
    """A reading list of sourced questions. No author index, scans or assignment data."""
    groups = read("website/question-topics.yaml")
    labels = {key: g["label"] for key, g in groups.items()}
    topics = {}
    for key, group in groups.items():
        for topic in group["topics"]:
            require(topic not in topics, f"Duplicate question topic: {topic}")
            topics[topic] = key

    # The SRI table has one common URL. Link its archived entries individually
    # and keep the corrections and explanations alongside the flags.
    sri = json.loads((SRI_SOURCE / "index.json").read_text(encoding="utf-8"))
    entries = {p["forum"]: p for p in sri["papers"] if p.get("flags")}
    items = []
    dates = {}
    for paper in papers:
        if paper["case_id"] or paper.get("resolution"):
            continue
        reports = []
        for report in paper["reports"]:
            if report.get("report_type") != "concern":
                continue
            group = topics.get(report.get("topic"), "other")
            if group == "other":
                labels[group] = ["其他问题", "Other concerns"]
            item = {k: report[k] for k in ("topic", "source", "url", "note") if report.get(k)}
            item["group"] = group
            if report.get("recorded_at"):
                dates[paper["id"]] = max(dates.get(paper["id"], 0), timestamp(report["recorded_at"]).timestamp())
            for link in report.get("links", []):
                if link["label"] == "后续回应":
                    item["reply"] = link["url"]
                elif link["label"] == "原文定位":
                    item["page"] = link["url"]
            forum = paper.get("forum")
            if (report["source"] == "ETH Zürich · SRI Lab" and forum in entries
                    and forum in paper.get("sri", [])):
                entry = entries[forum]
                item.update(sri=forum, locator=" · ".join(f["location"] for f in entry["flags"]),
                            note=entry.get("note", ""))
            reports.append(item)
        if reports:
            row = {k: paper[k] for k in ("id", "title", "venue", "year", "paper")}
            row["reports"] = reports
            items.append(row)
    # Interleave sources so a bulk import doesn't fill several consecutive pages.
    counts = Counter()

    def order(row):
        family = row["reports"][0]["source"].split(" · ")[0]
        counts[family] += 1
        return counts[family]

    items.sort(key=lambda row: (-dates.get(row["id"], 0), row["id"]))
    return {"groups": labels, "items": sorted(items, key=order)}


def rank_example(ranks, report):
    table = next(link["url"] for link in report["links"] if link["label"] == "原文定位")
    lines = []
    for zh, en, *scores in ranks:
        require(len(scores) == 5, "Expected five ranks per column in Table 1")
        total = sum(map(Decimal, scores))
        lines.append(f'<li>{text(zh, en)} <code>{" + ".join(map(escape, scores))} = <b>{total}</b></code></li>')
    return f"""
          <details class="evidence-note rank-example">
            <summary>{text("对照原表，看看怎么算", "Check the sums against Table 1")}</summary>
            <p>{text("每张完整选票的名次之和是 1 + 2 + 3 + 4 + 5 = 15。对同一批选票取平均，加总仍应是 15。",
                     "Each full ranking sums to 1 + 2 + 3 + 4 + 5 = 15. Averaging over the same ballots preserves that sum.")}</p>
            <ul>{"".join(lines)}</ul>
            <p>{ref(table, "会议版第 20 页表 1", "Conference paper, p. 20, Table 1")}
              {text("每行算式对应原表一列，从 GCD 加到 Ours。", "Each sum reads down one column from GCD to Ours.")}</p>
          </details>"""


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
        label = item.get("label", ("后续", "Follow-up"))
        example = rank_example(item["ranks"], report) if item.get("ranks") else ""
        yield f"""
        <article class="question" data-paper="{key}">
          <div class="byline"><strong>{escape(item['name'])}</strong> {escape(paper['venue'])} {escape(str(paper['year']))}
            {ref(report['url'], *item['by'])}</div>
          <h2>{text(*item['headline'])}</h2>
          <p>{text(*item['detail'])}</p>
          <p class="follow"><strong>{text(*label)}</strong>{text(*item['follow'])} {follow}</p>
          {example}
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
    if event.get("reported_on"):
        return event["reported_on"], text("来源更新", "Source updated")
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
    priorities = {"accountability": 3, "closed": 2, "corrections": 1, "responses": 0}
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
        if day and event.get("records") and day == (event.get("reported_on") or event.get("occurred_on")):
            links += " " + ref(source(row, event["records"][0]), "日期依据", "Date source")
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
        # A decision (including a reversal) can also concern a retracted paper.
        # Show it once, in the highest applicable group, and retain both filters.
        priority = max(priorities[group] for group in groups if group in priorities)
        cards.append((priority, day, f"""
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
    # Within each group use sourced dates, leaving undated cases last.
    for _, _, card in sorted(cards, key=lambda entry: entry[:2], reverse=True):
        yield card


def brief(key, venue, name, badge, headline, detail, href, day="", reported=False):
    stamp = (f'<time datetime="{day}">{day}</time>' if day else "")
    if reported:
        stamp += text("来源更新", "Source updated")
    return f"""
        <article class="brief" data-paper="{escape(key)}">
          <div class="brief-date">{stamp}</div>
          <div>
            <div class="brief-info"><strong>{text(*badge)}</strong> {escape(venue)} · {escape(name)}</div>
            <h2><a data-local href="{escape(href)}">{text(*headline)}</a></h2>
            <p>{text(*detail)}</p>
          </div>
        </article>"""


def home_updates(rows, tax, checks):
    """Separate the chronological feed from a selection of publication decisions."""
    notes = read("website/highlights.yaml")
    latest = list(checks)
    outcomes = []
    for row, event, label in developments(rows, tax):
        key = row["id"]
        # The lead story already shows this correction. Later actions must remain visible.
        if key == FLAME and event.get("id") == "erratum":
            continue
        day, _ = outcome_date(event)
        sanction = latest_sanction(row, event)
        if sanction and sanction.get("occurred_on", "") > day:
            event = sanction
            day = sanction["occurred_on"]
            label = ("正式处分", "Sanction")
        if not day:
            continue
        decision = event["type"] in ("decision", "sanction", "reversal")
        closed = row["resolution"] in ("withdrawn", "retracted")
        note = notes.get(key, {})
        if note.get("event") != event.get("id"):
            note = {}
        venue = f"{row['venue']} {row['year']}" if note else row["venue"]
        headline = note.get("headline", [row["title"]] * 2)
        detail = note.get("detail", [event["summary"], event.get("summary_en") or label[1]])

        def item(feed):
            return brief(key, venue, note.get("name", str(row["year"])), label, headline, detail,
                         f"?view=home&feed={feed}&case={key}", day, "reported_on" in event)

        latest.append((day, item("latest")))
        if decision or closed:
            outcomes.append((decision, day, item("closed")))
    latest.sort(key=lambda entry: entry[0], reverse=True)
    outcomes.sort(key=lambda entry: entry[:2], reverse=True)
    return "".join(item for _, item in latest[:4]), "".join(item for _, _, item in outcomes[:3])


def home_questions(questions, by_id):
    for q in questions:
        key = q["id"]
        paper = by_id[key]
        if paper["case_id"] or paper.get("resolution"):
            continue
        yield brief(key, f"{paper['venue']} {paper['year']}", q["name"], ("公开质疑", "Public concern"),
                    q["headline"], q["follow"], f"?view=home&feed=concerns&case={key}")


def check_brief(row, day, name, headline, detail, href):
    """Use the public check date, not the conference year or import date."""
    venue = f"{row['venue']} {row['year']}"
    return day, brief(row["id"], venue, name, ("本站复算", "PaperTrail check"), headline, detail, href, day)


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


def homepage(rows, papers, tax, concern_count, version):
    case = next(r for r in rows if r["id"] == FLAME)
    by_id = {p["id"]: p for p in papers}
    shine = by_id[SHINE]
    bundle = f"checks/{SHINE}/0012"
    counts = json.loads((ROOT / bundle / "counts.json").read_text(encoding="utf-8"))["counts"]
    questions = read("website/questions.yaml")
    cards = list(question_cards(by_id, questions))
    report = next(r for r in shine["reports"] if r["url"].endswith("AI-Connection-1-265.pdf#page=104"))
    template = Template((ROOT / "website/home.html").read_text(encoding="utf-8"))
    scores = comparison(ROOT / "checks/L-0e3913571184/0014")
    correction = next(e for e in case["timeline"] if e.get("id") == "erratum")
    archive = ROOT / "sources/archives/records/journal-retractions.jsonl"
    journals = len({json.loads(line)["paper"].lower() for line in archive.read_text(encoding="utf-8").splitlines()})
    checks = [
        check_brief(
            by_id["L-cb07ae600995"], "2027-01-02", "CO₂",
            ("264 个曲线差值中，262 个与拟合公式吻合", "A fitted formula matches 262 of 264 gaps between two curves"),
            ("换种子后，匹配数降为 0。原始训练成绩待核实。",
             "Changing the seed reduced matches to zero. The original training scores remain unverified."),
            "checks/iclr-rng/points.html#co2"),
        check_brief(
            shine, "2027-01-01", "SHINE",
            (f"{counts['sample']} 道评测题中，{counts['sample_cap_pass']} 道连同答案出现在公开微调样本中",
             f"{counts['sample_cap_pass']} of {counts['sample']} questions and answers also appear in public fine-tuning data"),
            ("按公开代码和数据重建了样本。实际训练用过哪些题，还需核对训练日志。",
             "We reconstructed the public recipe. Training logs are needed to establish which examples were actually used."),
            "?view=checks#shine"),
    ]
    recent, closed = home_updates(rows, tax, checks)
    return template.substitute(
        **scores, recent=recent, closed=closed, journals=journals,
        featured_on=correction["occurred_on"],
        public_questions="".join(list(home_questions(questions, by_id))[:3]),
        flame=FLAME, original=escape(source(case, "original")), response=escape(source(case, "correction")),
        report=escape(source(case, "main")), replay=escape(source(case, "replay")),
        shine=SHINE, shine_paper=escape(shine["paper"]), shine_report=escape(report["url"]),
        checks=f"{REPO}/blob/main/{bundle}/checks.csv",
        sample=int(counts["sample"]), matched=int(counts["sample_cap_pass"]), strict=int(counts["sample_raw_pass"]),
        questions="".join(cards), updates="".join(update_cards(rows, tax)),
        concern_count=concern_count, concern_version=version,
    )


def home_files(rows, papers, tax):
    concerns = concern_index(papers)
    data = json.dumps(concerns, ensure_ascii=False, separators=(",", ":")) + "\n"
    yield "data/concerns.json", data
    concern_version = sha256(data.encode()).hexdigest()[:12]
    index = (ROOT / "website/index.html").read_text(encoding="utf-8")
    index = index.replace('<base href="../">', '<base href="./">')
    # A cached copy of app.js expects the old page structure. Version these
    # dependencies by content, leaving the public catalog URLs unchanged.
    for name in ("home.js", "home.css", "app.js", "style.css"):
        asset = "website/" + name
        version = sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
        index = index.replace(f'"{asset}"', f'"{asset}?v={version}"')
    page = homepage(rows, papers, tax, len(concerns["items"]), concern_version)
    yield "index.html", index.replace("<!-- investigations -->", page)

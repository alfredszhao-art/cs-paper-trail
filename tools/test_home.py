"""The front page is a reading aid. Evidence, identity and outcomes come from the catalog."""
import unittest
from hashlib import sha256
from unittest.mock import patch

from scripts.catalog import ROOT, read, taxonomy
from scripts.home import (comparison, concern_index, developments, home_files, home_updates,
                          question_cards, rank_example, update_cards)
from scripts.validate import validate_progress
from scripts.progress import derive


class Home(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tax = taxonomy()

    def record(self, key, resolution, *events):
        # The live cases can acquire new decisions or be reopened at any time.
        row = {
            "id": key, "title": "Example", "venue": "ICML", "year": 2026,
            "paper": "https://example.org/paper", "updated_at": "2026-12-29T00:00:00Z",
            "resolution": resolution, "claim": {"zh": "评审违规", "en": "Review irregularity"},
            "sources": [{"id": e["id"], "url": "https://example.org/" + e["id"]} for e in events],
            "timeline": [{"recorded_at": "2026-12-29T00:00:00Z", "source": e["id"],
                          "summary": "说明", **e} for e in events],
        }
        row["progress"] = derive(row, self.tax)
        return row

    def test_compare_the_two_baselines_and_use_recomputed_averages(self):
        data = comparison(ROOT / "checks/L-0e3913571184/0014")
        self.assertEqual((data["before"], data["after"], data["total"]), (28, 0, 28))
        self.assertEqual((data["old_gap"], data["new_gap"]), ("24.28", "15.96"))
        self.assertEqual(data["score_rows"].count("<tr><td>"), data["total"])

    def test_concern_version_matches_the_published_json_independently_of_stylesheets(self):
        with patch("scripts.home.homepage", return_value="") as homepage:
            files = dict(home_files([], [], {}))
        version = sha256(files["data/concerns.json"].encode()).hexdigest()[:12]
        homepage.assert_called_once_with([], [], {}, 0, version)
        for name in ("home.js", "home.css", "app.js", "style.css"):
            asset = "website/" + name
            digest = sha256((ROOT / asset).read_bytes()).hexdigest()[:12]
            self.assertIn(f'{asset}?v={digest}', files["index.html"])

    def test_home_has_one_feature_and_keeps_the_section_and_search_routes(self):
        home = (ROOT / "website/home.html").read_text(encoding="utf-8")
        search = (ROOT / "website/index.html").read_text(encoding="utf-8")
        for page in (home, search):
            nav = page.split("<nav ", 1)[1].split("</nav>", 1)[0]
            self.assertLess(nav.index("处理进展"), nav.index("重点调查"))
            self.assertLess(nav.index("重点调查"), nav.index("有人质疑"))
            self.assertIn('href="?view=questions"', nav)
        self.assertIn('<section id="home">', home)
        self.assertIn('<section id="updates" hidden>', home)
        self.assertLess(home.index('class="spotlight"'), home.index('id="feed-latest"'))
        for key in ("latest", "closed", "concerns"):
            self.assertIn(f'data-feed="{key}"', home)
            self.assertIn(f'id="feed-{key}"', home)
        self.assertIn('href="archives.html?source=journal-retractions"', home)
        self.assertLess(home.index('option value="latest"'), home.index('option value="priority"'))
        self.assertIn('<section id="checks" hidden>', home)
        self.assertIn('<section id="questions" hidden>', home)

    def test_home_orders_reviews_and_public_events_without_inventing_dates(self):
        rows = [
            self.record("old", "retracted", {"id": "paper", "type": "disposition", "occurred_on": "2021-02-08"}),
            self.record("unknown", "retracted", {"id": "unknown", "type": "disposition"}),
            self.record("request", "withdrawal-requested",
                        {"id": "applied", "type": "disposition", "occurred_on": "2026-12-29"}),
            self.record("source", "withdrawn", {"id": "version", "type": "disposition", "reported_on": "2026-12-24"}),
        ]
        recent, closed = home_updates(rows, self.tax, [("2027-01-02", "REVIEW")])
        self.assertLess(recent.index("REVIEW"), recent.index('data-paper="request"'))
        self.assertLess(recent.index("2026-12-29"), recent.index("2026-12-24"))
        self.assertIn("来源更新", closed)
        self.assertIn('data-paper="old"', closed)
        self.assertNotIn("request", closed)
        self.assertNotIn("REVIEW", closed)
        self.assertNotIn('data-paper="unknown"', recent + closed)

    def test_reversal_removes_editorial_note_for_superseded_finding(self):
        row = self.record("PT-2026-0001", "retracted",
                          {"id": "decision", "type": "decision", "result": "misconduct", "occurred_on": "2021-02-08"},
                          {"id": "revised", "type": "reversal", "supersedes": ["decision"], "occurred_on": "2026-12-29"})
        recent, closed = home_updates([row], self.tax, [])
        for section in (recent, closed):
            self.assertIn("原结论已撤销", section)
            self.assertNotIn("评审串通", section)

    def test_concerns_retain_each_public_source_but_skip_scans_and_promoted_cases(self):
        report = {"report_type": "concern", "topic": "评测实现", "source": "Reader",
                  "url": "https://example.org/report", "note": "质疑",
                  "links": [{"label": "后续回应", "url": "https://example.org/response"}]}
        other = dict(report, source="Another reader", topic="New topic", url="https://example.org/2", links=[])
        scan = dict(report, report_type="tool", source="Scanner")
        paper = {"id": "L-1", "case_id": None, "venue": "ACL", "year": 2025,
                 "title": "Title", "paper": "https://example.org/paper", "reports": [scan, report, other]}
        index = concern_index([paper, dict(paper, id="L-2", case_id="P1"),
                               dict(paper, id="L-3", reports=[scan]), dict(paper, id="L-4", resolution="rebutted")])
        row, = index["items"]
        self.assertEqual(row["id"], "L-1")
        first, second = row["reports"]
        self.assertEqual((first["group"], first["reply"]), ("evaluation", "https://example.org/response"))
        self.assertEqual((second["group"], second["url"]), ("other", "https://example.org/2"))
        self.assertNotIn("reply", second)
        self.assertIn("other", index["groups"])

    def test_sri_flags_keep_the_archived_location_and_correction(self):
        report = {"report_type": "concern", "source": "ETH Zürich · SRI Lab", "topic": "实验曲线与随机序列的对照",
                  "url": "https://example.org/table", "note": "Generic note"}
        paper = {"id": "L-1", "case_id": None, "venue": "ICLR", "year": 2027, "forum": "V1zG5WErz2",
                 "sri": ["V1zG5WErz2"], "title": "Title", "paper": "https://example.org/paper", "reports": [report]}
        item, = concern_index([paper])["items"][0]["reports"]
        self.assertEqual(item["sri"], "V1zG5WErz2")
        self.assertIn("Fig. 2(a)", item["locator"])
        self.assertIn("勘误", item["note"])

    def test_rank_sums_use_the_published_three_decimal_values(self):
        item = next(q for q in read("website/questions.yaml") if q["name"] == "EasyCreator")
        example = rank_example(item["ranks"], {"links": [{"label": "原文定位", "url": "https://example.org/#page=20"}]})
        for total in ("15.874", "16.346", "16.161", "16.320"):
            self.assertIn(f"<b>{total}</b>", example)
        self.assertIn("#page=20", example)

    def test_request_is_not_retraction_and_superseded_announcement_stays_out(self):
        row = self.record(
            "P1", "withdrawal-requested",
            {"id": "announcement", "type": "disposition", "summary": "宣布撤回"},
            {"id": "request", "type": "disposition", "supersedes": ["announcement"]},
        )
        card, = update_cards([row], self.tax)
        self.assertIn("https://example.org/request", card)
        self.assertIn("已申请撤回", card)
        self.assertNotIn("宣布撤回", card)
        self.assertNotIn('data-en="Retracted"', card)
        self.assertIn('data-groups="responses"', card)
        self.assertNotIn("2026-12-29", card)
        self.assertIn("公开日期未记录", card)

    def test_clarification_and_decision_have_different_sources_and_scopes(self):
        rows = [
            self.record("P1", "clarified", {"id": "reply", "type": "response"},
                        {"id": "status", "type": "disposition"}),
            self.record("P2", "retracted", {"id": "decision", "type": "decision",
                        "result": "misconduct", "summary": "仅限评审流程"},
                        {"id": "notice", "type": "disposition"}),
        ]
        cards = "".join(update_cards(rows, self.tax))
        for expected in ("作者澄清", "正式不端认定", "仅限评审流程",
                         "https://example.org/reply", "https://example.org/decision"):
            self.assertIn(expected, cards)
        self.assertNotIn("https://example.org/notice", cards)

    def test_reversal_displaces_a_finding_even_if_the_publication_was_retracted(self):
        row = self.record(
            "P1", "retracted",
            {"id": "decision", "type": "decision", "result": "misconduct"},
            {"id": "notice", "type": "disposition"},
            {"id": "revised", "type": "reversal", "supersedes": ["decision"]},
        )
        (_, event, label), = developments([row], self.tax)
        self.assertEqual(event["id"], "revised")
        self.assertEqual(label[1], "Reversal")

    def test_timeline_keeps_every_case_and_sorts_by_public_evidence_not_ingestion(self):
        def closed(key, day=None):
            fields = {"occurred_on": day} if day else {}
            return self.record(key, "retracted", {"id": "entry", "type": "disposition", **fields})

        rows = [closed("D"), closed("C", "2020-01-02"), closed("B"), closed("A", "2024-11-03")]
        rows[0]["updated_at"] = "2027-01-29T00:00:00Z"
        cards = list(update_cards(rows, self.tax))
        self.assertEqual(len(cards), 4)
        for key, card in zip("ACDB", cards):
            self.assertIn(f'data-paper="{key}"', card)
            self.assertIn('data-groups="closed retracted"', card)
        self.assertNotIn("<time", cards[-1])

    def test_home_prioritizes_existing_decisions_and_outcomes_over_newer_requests(self):
        rows = [
            self.record("request", "withdrawal-requested",
                        {"id": "applied", "type": "disposition", "occurred_on": "2026-12-29"}),
            self.record("correction", "corrected",
                        {"id": "fix", "type": "disposition", "occurred_on": "2026-12-25"}),
            self.record("withdrawal", "withdrawn", {"id": "done", "type": "disposition"}),
            self.record("ruling", "retracted",
                        {"id": "decision", "type": "decision", "result": "misconduct", "occurred_on": "2021-02-08"},
                        {"id": "notice", "type": "disposition"}),
        ]
        cards = list(update_cards(rows, self.tax))
        self.assertEqual(len(cards), len(rows))
        for key, card in zip(("ruling", "withdrawal", "correction", "request"), cards):
            self.assertIn(f'data-paper="{key}"', card)
        self.assertIn('data-groups="closed retracted accountability"', cards[0])

    def test_only_current_official_sanction_is_shown_and_it_can_be_reversed(self):
        row = self.record(
            "P1", "retracted",
            {"id": "paper", "type": "disposition", "occurred_on": "2021-01-26"},
            {"id": "decision", "type": "decision", "result": "misconduct", "occurred_on": "2021-02-08"},
            {"id": "early", "type": "sanction", "body": "Board", "summary": "旧公告", "summary_en": "Old"},
            {"id": "named", "type": "sanction", "body": "Council", "summary": "具名处分",
             "summary_en": "Named sanction", "occurred_on": "2021-07-26"},
        )
        row["authors"] = ["A & B", "Coauthor"]
        row["authors_source"] = "paper"
        card, = update_cards([row], self.tax)
        self.assertIn('datetime="2021-07-26"', card)
        self.assertIn("https://example.org/named", card)
        self.assertIn("具名处分", card)
        self.assertNotIn("旧公告", card)
        self.assertNotIn("Coauthor", card.split("<details")[0])
        self.assertIn("A &amp; B, Coauthor", card)
        row["timeline"].append({"id": "revised", "type": "reversal", "source": "paper",
                                "summary": "撤销原决定", "supersedes": ["decision", "early", "named"]})
        row["progress"] = derive(row, self.tax)
        card, = update_cards([row], self.tax)
        self.assertIn("原结论已撤销", card)
        self.assertNotIn("具名处分", card)
        self.assertNotIn("正式不端认定", card)

    def test_response_without_a_decision_is_visible(self):
        row = self.record("P1", "unconfirmed",
                          {"id": "reply", "type": "response", "summary": "作者说明", "summary_en": "Reply"})
        card, = update_cards([row], self.tax)
        self.assertIn('data-groups="responses"', card)
        self.assertIn("作者说明", card)
        self.assertNotIn("已撤稿", card)

    def test_source_revision_requires_its_own_reference_and_distinct_label(self):
        row = self.record("P1", "withdrawn", {"id": "post", "type": "disposition",
                          "reported_on": "2026-12-24", "records": ["revision"]})
        row["claim"]["id"] = "claim"
        row["timeline"].append({"type": "added"})
        row["sources"].append({"id": "revision", "url": "https://example.org/revision"})
        sources = {s["id"]: s for s in row["sources"]}
        validate_progress(row, sources, self.tax["resolution"])
        card, = update_cards([row], self.tax)
        self.assertIn("来源更新", card)
        self.assertIn('datetime="2026-12-24"', card)
        self.assertIn('https://example.org/revision', card)
        for changes in [{"occurred_on": "2026-12-20"}, {"records": ["unknown"]}, {"records": []}]:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "来源更新日"):
                timeline = [dict(row["timeline"][0], **changes), row["timeline"][1]]
                validate_progress(dict(row, timeline=timeline), sources, self.tax["resolution"])

    def test_pending_and_preprint_actions_are_not_counted_as_conference_outcomes(self):
        for status in ["preprint-withdrawn", "withdrawal-announced", "withdrawal-requested"]:
            with self.subTest(status=status):
                row = self.record("P1", status, {"id": "source", "type": "disposition"})
                card, = update_cards([row], self.tax)
                self.assertIn('data-groups="responses"', card)
                self.assertNotIn('data-groups="closed', card)

    def test_question_needs_a_specific_public_report_but_no_assignment(self):
        item = {"id": "L-123", "name": "A&B", "source": "https://example.org/report#page=2",
                "headline": ["表 1？", "Table 1?"], "detail": ["<质疑>", "Concern"],
                "follow": ["更正", "Correction"], "by": ["复核者", "Reviewer"]}
        report = {"url": item["source"], "report_type": "concern", "focus": "general",
                  "links": [{"label": "后续回应", "url": "https://example.org/reply"}]}
        paper = {"id": "L-123", "case_id": None, "title": "A&B", "paper": "https://example.org/paper",
                 "venue": "ICML", "year": 2026,
                 "reports": [{"url": "https://example.org/unrelated", "focus": "reconstruction"}, report]}

        def cards():
            return list(question_cards({"L-123": paper}, [item]))

        card, = cards()
        for token in ["report#page=2", "A&amp;B", "&lt;质疑&gt;", "更正", "https://example.org/reply"]:
            self.assertIn(token, card)
        self.assertNotIn("unrelated", card)
        paper["case_id"] = "PT-2027-I14"
        self.assertEqual(cards(), [])
        paper.update(case_id=None, resolution="retracted")
        self.assertEqual(cards(), [])
        del paper["resolution"]
        report["report_type"] = "tool"
        with self.assertRaisesRegex(ValueError, "source"):
            cards()
        paper["reports"].pop()
        with self.assertRaisesRegex(ValueError, "source"):
            cards()

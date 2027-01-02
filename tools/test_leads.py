"""A source can be listed before a case exists and linked afterwards."""
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.build import paper_summary
from scripts.leads import load_leads


class PaperLeads(unittest.TestCase):
    def test_credit_is_distinct_from_the_public_source(self):
        (self.root / "one.yaml").write_text(yaml.safe_dump(
            {**self.paper, "source": "Conference", "credit": "匿名"}))
        row, = load_leads([], self.root)
        report, = row["reports"]
        self.assertEqual((report["source"], report["credit"]), ("Conference", "匿名"))

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paper = {"title": "Example Paper", "paper": "https://example.org/paper",
                      "url": "https://example.org/report"}
        (self.root / "one.yaml").write_text(yaml.safe_dump(self.paper))

    def test_focus_selects_a_check_without_promoting_the_evidence(self):
        path = self.root / "one.yaml"
        path.write_text(yaml.safe_dump({"defaults": {"focus": "evaluation"},
                                       "papers": [{**self.paper, "focus": "reconstruction"}]}))
        row, = load_leads([], self.root)
        self.assertEqual(row["reports"][0]["focus"], "reconstruction")
        self.assertEqual(row["status"], "unverified")
        path.write_text(yaml.safe_dump({**self.paper, "focus": "unknown"}))
        with self.assertRaisesRegex(ValueError, "focus"):
            load_leads([], self.root)

    def test_a_detailed_measurement_precedes_the_original_generic_lead_in_the_catalog(self):
        (self.root / "two.yaml").write_text(yaml.safe_dump({
            **self.paper, "url": "https://example.org/trace", "focus": "reconstruction"}))
        row, = load_leads([], self.root)
        self.assertEqual([r["url"] for r in row["reports"]], ["https://example.org/trace", self.paper["url"]])
        self.assertEqual(row["status"], "unverified")

    def test_multiple_public_reports_stay_one_unverified_paper(self):
        batch = {"defaults": {"source": "Checklist"},
                 "papers": [self.paper, {**self.paper, "url": "https://example.org/response"}]}
        (self.root / "two.yaml").write_text(yaml.safe_dump(batch))
        row, = load_leads([], self.root)
        self.assertIsNone(row["case_id"])
        self.assertEqual(row["status"], "unverified")
        self.assertEqual(len(row["reports"]), 2)
        self.assertEqual(row["reports"][1]["source"], "Checklist")

    def test_priority_papers_are_a_subset_counted_once_per_paper(self):
        batch = [
            {**self.paper, "url": "https://example.org/trace", "focus": "reconstruction"},
            {**self.paper, "url": "https://example.org/score", "focus": "evaluation"},
            {**self.paper, "title": "Other", "paper": "https://example.org/other", "focus": "references"},
        ]
        (self.root / "two.yaml").write_text(yaml.safe_dump({"papers": batch}))
        summary = paper_summary(load_leads([], self.root))
        self.assertIn("[2 篇论文线索](leads.md)", summary)
        self.assertIn("[1 篇列入重点调查](index.html?scope=checks)", summary)

    def test_promotion_preserves_link_and_does_not_change_case(self):
        before, = load_leads([], self.root)
        case = {"title": "Other title", "paper": "https://example.org/main", "id": "PT-2026-0027",
                "links": [{"title": "Example paper!"}], "related": [], "evidence_level": "report",
                "acceptance": {"url": "https://example.org/poster"}}
        after, = load_leads([case], self.root)
        self.assertEqual(after["id"], before["id"])
        self.assertEqual(after["case_id"], case["id"])
        self.assertEqual(case["evidence_level"], "report")
        self.assertNotIn("reports", case)

    def test_publication_notes_follow_the_source_not_the_verdict(self):
        info = {"as_of": "2027-01-01", "authors": ["First Author", "Second Author"],
                "profiles": {"Second Author": "example_AA"}, "scholar": "未确认",
                "publication": "撤稿申请", "preprint": "已撤回"}
        (self.root / "two.yaml").write_text(yaml.safe_dump({
            **self.paper, "url": "https://example.org/post", "paper_info": info,
        }))
        row, = load_leads([], self.root)
        self.assertEqual(row["status"], "unverified")
        self.assertNotIn("paper_info", row["reports"][0])
        details = row["reports"][1]["paper_info"]
        self.assertEqual(details["authors"], info["authors"])
        self.assertEqual(details["publication"], "撤稿申请")
        self.assertEqual(details["preprint"], "已撤回")
        self.assertNotIn("resolution", row)
        self.assertEqual(details["scholar_url"], "https://scholar.google.com/scholar?q=%22Example+Paper%22")

    def test_publication_notice_does_not_promote_a_claim_or_override_case(self):
        notice = {**self.paper, "venue": "ACL", "year": 2020, "source": "Proceedings",
                  "url": "https://example.org/notice", "note": "Publication retracted",
                  "recorded_at": "2027-01-01T00:00:00Z", "publication_status": "retracted"}
        (self.root / "two.yaml").write_text(yaml.safe_dump(notice))
        row, = load_leads([], self.root)
        self.assertEqual((row["resolution"], row["status"]), ("retracted", "unverified"))
        self.assertNotIn("publication_status", row["reports"][0])
        self.assertEqual(row["reports"][1]["publication_status"], "retracted")
        case = {**self.paper, "id": "PT-2026-0010", "acceptance": self.paper,
                "links": [], "related": [], "resolution": "preprint-withdrawn"}
        linked, = load_leads([case], self.root)
        self.assertNotIn("resolution", linked)
        self.assertEqual(case["resolution"], "preprint-withdrawn")
        (self.root / "one.yaml").write_text(yaml.safe_dump(
            {**self.paper, "year": 2022, "venue": "ACL", "paper": "https://example.org/other"}))
        with self.assertRaisesRegex(ValueError, "撤稿版本"):
            load_leads([], self.root)

    def test_withdrawal_and_replacement_are_not_retractions(self):
        notice = {**self.paper, "venue": "ICML", "year": 2025, "source": "Proceedings",
                  "note": "Publication change", "recorded_at": "2027-01-01T00:00:00Z"}
        for outcome in ("withdrawn", "replaced"):
            (self.root / "one.yaml").write_text(yaml.safe_dump({**notice, "publication_status": outcome}))
            row, = load_leads([], self.root)
            self.assertEqual((row["resolution"], row["status"]), (outcome, "unverified"))
        (self.root / "two.yaml").write_text(yaml.safe_dump(
            {**notice, "publication_status": "retracted", "url": "https://example.org/second"}))
        with self.assertRaisesRegex(ValueError, "出版状态冲突"):
            load_leads([], self.root)

    def test_author_only_import_does_not_infer_visibility_or_retraction(self):
        (self.root / "one.yaml").write_text(yaml.safe_dump({
            **self.paper, "paper_info": {"authors": ["First Author"]},
        }))
        row, = load_leads([], self.root)
        info = row["reports"][0]["paper_info"]
        self.assertEqual(info["authors"], ["First Author"])
        self.assertNotIn("publication", info)
        self.assertNotIn("scholar", info)

    def test_report_type_distinguishes_tools_discussion_and_explicit_concerns(self):
        path = self.root / "one.yaml"
        row, = load_leads([], self.root)
        self.assertEqual(row["lead_type"], "discussion")
        path.write_text(yaml.safe_dump({**self.paper, "report_type": "tool"}))
        row, = load_leads([], self.root)
        self.assertEqual(row["lead_type"], "tool")
        concern = {**self.paper, "url": "https://example.org/question", "report_type": "concern",
                   "source": "Reader", "topic": "Data split", "note": "A reader questions the split."}
        other = self.root / "two.yaml"
        other.write_text(yaml.safe_dump(concern))
        row, = load_leads([], self.root)
        self.assertEqual(row["lead_type"], "concern")
        self.assertEqual([r["report_type"] for r in row["reports"]], ["tool", "concern"])
        self.assertEqual(row["status"], "unverified")
        self.assertNotIn("focus", row["reports"][1])
        for invalid in [dict(concern, report_type="verdict"), dict(concern, note=""),
                        dict(concern, publication_status="retracted", venue="SIGIR",
                             year=2022, recorded_at="2027-01-01T00:00:00Z")]:
            other.write_text(yaml.safe_dump(invalid))
            with self.assertRaises(ValueError):
                load_leads([], self.root)

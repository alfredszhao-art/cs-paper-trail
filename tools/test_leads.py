"""A source can be listed before a case exists and linked afterwards."""
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.leads import load_leads


class PaperLeads(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paper = {"title": "Example Paper", "paper": "https://example.org/paper",
                      "url": "https://example.org/report"}
        (self.root / "one.yaml").write_text(yaml.safe_dump(self.paper))

    def test_multiple_public_reports_stay_one_unverified_paper(self):
        batch = {"defaults": {"source": "Checklist"},
                 "papers": [self.paper, {**self.paper, "url": "https://example.org/response"}]}
        (self.root / "two.yaml").write_text(yaml.safe_dump(batch))
        row, = load_leads([], self.root)
        self.assertIsNone(row["case_id"])
        self.assertEqual(row["status"], "unverified")
        self.assertEqual(len(row["reports"]), 2)
        self.assertEqual(row["reports"][1]["source"], "Checklist")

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

"""Offline progress, source attribution and separation from ordinary leads."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from scripts import catalog
from scripts.build import feeds, weekly
from scripts.leads import load_leads
from scripts.progress import derive
from scripts.review import HIGH, level
from scripts.validate import validate


TAX = catalog.taxonomy()
CASES = {r["id"][-4:]: r for r in catalog.load_cases(TAX)}


class Progress(unittest.TestCase):
    def setUp(self):
        self.row = copy.deepcopy(CASES["0040"])
        self.row["claim"] = {"id": "rescoring", "zh": "重新评分", "en": "Rescoring"}
        self.row["sources"].extend([
            {"id": "notice", "role": "official", "label": "Proceedings", "url": "https://example.org/p"},
            {"id": "reply", "role": "response", "label": "Reply", "url": "https://example.org/r"},
            {"id": "review", "role": "verification", "label": "Review", "url": "https://example.org/v"},
        ])

    def add(self, kind, source="notice", **fields):
        event = {"type": kind, "id": kind, "source": source, "version": "paper",
                 "claim": "rescoring", "recorded_at": "2027-01-07T01:00:00Z",
                 "summary": "测试", "summary_en": "Example", **fields}
        self.row["timeline"].append(event)
        return event

    def flags(self):
        validate([self.row], TAX)
        return derive(self.row, TAX)["flags"]

    def test_source_required_and_no_classification_by_prose(self):
        self.row.update(evidence_level="finding", limit="Authors responded. Retracted. Misconduct.")
        self.assertEqual(self.flags(), [])
        self.row["resolution"] = "retracted"
        with self.assertRaisesRegex(ValueError, "disposition"):
            self.flags()
        self.add("disposition", resolution="retracted")
        self.assertEqual(self.flags(), ["withdrawn"])
        self.add("decision", result="misconduct", body="Board")
        self.assertEqual(self.flags(), ["finding", "withdrawn"])
        self.add("reversal", supersedes=["decision"])
        self.assertEqual(self.flags(), ["withdrawn"])
        self.assertIn("decision", [e["type"] for e in self.row["timeline"]])
        self.assertNotIn(2, derive(self.row, TAX)["current"])

    def test_check_response_and_later_rebuttal(self):
        self.assertEqual(self.flags(), [])
        self.assertIsNone(derive(self.row, TAX)["last_check"])
        check = self.add("check", checked_on="2027-01-05", result="unavailable", records=["notice"])
        self.assertEqual(self.flags(), [])
        check.update(result="no-decision", records=["notice", "main"])
        self.assertEqual(self.flags(), ["no-decision"])
        self.add("response", "reply", attribution="reported")
        self.assertEqual(self.flags(), ["responded", "no-decision"])
        self.add("review", "review", result="rebutted", supersedes=["check"])
        self.assertEqual(self.flags(), ["resolved"])
        self.assertEqual(len(self.row["timeline"]), 4)
        self.assertEqual(self.row["evidence_level"], "replication")

    def test_reject_missing_or_unrelated_evidence(self):
        for kind, fields in [
            ("check", {"checked_on": "2027-01-04", "result": "no-decision", "records": []}),
            ("check", {"result": "no-decision", "records": ["notice"]}),
            ("check", {"checked_on": "2027-01-04", "result": "no-decision", "records": ["notice", "bad"]}),
            ("decision", {"body": "Board", "result": "misconduct", "source": "main"}),
            ("review", {"result": "rebutted", "source": "reply"}),
            ("response", {"attribution": "direct", "claim": "split-overlap"}),
            ("response", {"attribution": "reported", "version": "unrelated"}),
            ("response", {"source": "reply"}),
            ("sanction", {"body": "Board", "source": "reply"}),
            ("sanction", {}),
            ("reversal", {"supersedes": ["not-yet-recorded"]}),
        ]:
            with self.subTest(kind=kind, fields=fields), self.assertRaises(ValueError):
                self.add(kind, **fields)
                self.flags()
            self.row["timeline"].pop()

    def test_no_automatic_green(self):
        self.add("response", "reply", attribution="direct")
        self.assertEqual(self.flags(), ["responded"])
        self.add("disposition", "reply")
        for outcome in ["corrected", "clarified", "rebutted"]:
            self.row["resolution"] = outcome
            self.assertEqual(self.flags(), [])

    def test_check_keeps_feed_date_body_and_weekly_digest_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(catalog, "ROOT", Path(tmp)):
            path = Path(tmp) / self.row["path"]
            (path / "evidence").mkdir(parents=True)
            (path / "case.yaml").write_text(yaml.safe_dump({"id": self.row["id"], **{
                k: self.row[k] for k in ["added_at", "claim", "issues", "paper", "venue", "year", "kind",
                                         "resolution", "evidence_level", "title"]}}))
            (path / "evidence/sources.yaml").write_text(yaml.safe_dump(self.row["sources"]))

            def build():
                (path / "timeline.yaml").write_text(yaml.safe_dump(self.row["timeline"]))
                return catalog.load_cases(TAX)

            before = build()
            self.add("check", checked_on="2027-01-03", result="no-decision", records=["notice"])
            after = build()
            self.assertEqual(after[0]["progress"]["flags"], ["no-decision"])
            self.assertEqual(after[0]["updated_at"], before[0]["updated_at"])
            self.assertEqual(feeds(after), feeds(before))
            self.assertEqual(dict(weekly(after)), dict(weekly(before)))

    def test_cohort_is_by_forum_not_title_or_venue_alone(self):
        key = "sri-iclr-2027-accepted"
        cohort = [r for r in CASES.values() if key in r["progress"]["cohorts"]]
        self.assertEqual(len(cohort), 12)
        self.assertEqual({r["progress"]["openreview"] for r in cohort}, set(TAX["cohorts"][key]["openreview"]))
        self.assertFalse(CASES["0016"]["progress"]["cohorts"])
        self.assertEqual(CASES["0016"]["year"], 2027)
        copycat = {**CASES["0013"], "paper": "https://example.org/forum?id=RT78MFtfKQ"}
        self.assertFalse(derive(copycat, TAX)["cohorts"])
        for key in ["0011", "0013"]:
            self.assertNotIn("withdrawn", CASES[key]["progress"]["flags"])

    def test_conference_retraction_is_separate_from_preprint_withdrawal(self):
        row = CASES["0010"]
        event = row["timeline"][row["progress"]["disposition"]]
        self.assertEqual((event["version"], event["resolution"]), ("proceedings", "retracted"))
        self.assertEqual(row["progress"]["flags"], ["withdrawn"])
        earlier = {**row, "resolution": "preprint-withdrawn", "timeline": row["timeline"][:-1]}
        self.assertEqual(earlier["timeline"][-1]["resolution"], earlier["resolution"])
        self.assertNotIn("withdrawn", derive(earlier, TAX)["flags"])

    def test_pir_needs_review_and_both_identifiers(self):
        pir = catalog.read("leads/paper-broadside.yaml")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = {k: self.row[k] for k in ["paper", "title"]}
            (root / "a.yaml").write_text(yaml.safe_dump({**legacy, "url": "https://example.org/lead"}))

            def load(**fields):
                (root / "b.yaml").write_text(yaml.safe_dump({**pir, **fields}))
                generic, scoped = load_leads([self.row], root)
                self.assertEqual(generic["case_id"], self.row["id"])
                return scoped

            self.assertIsNone(load()["case_id"])
            self.assertIsNone(load(claim="rescoring")["case_id"])
            with self.assertRaisesRegex(ValueError, "论文标识"):
                load(case_id=self.row["id"])
            with self.assertRaisesRegex(ValueError, "论文标识"):
                load(claim="rescoring", paper="https://example.org/other", case_id=self.row["id"])
            linked = load(claim="rescoring", case_id=self.row["id"])
            self.assertEqual(linked["case_id"], self.row["id"])
            self.assertEqual(linked["status"], "unverified")
            self.assertEqual(self.flags(), [])

    @patch("scripts.review.subprocess.run")
    @patch("scripts.review.git")
    def test_sensitive_timeline_is_protected_on_low_evidence_cases(self, git, run):
        run.return_value.returncode = 0
        for kind in ["decision", "sanction", "response", "review", "reversal", "disposition"]:
            git.side_effect = ["evidence_level: report", "- type: " + kind]
            self.assertIn(level("rev", "case"), HIGH)
        git.side_effect = ["evidence_level: report\nresolution: retracted"]
        self.assertIn(level("rev", "case"), HIGH)
        git.side_effect = ["evidence_level: report", "- type: check"]
        self.assertNotIn(level("rev", "case"), HIGH)

"""Policy examples use synthetic metadata only, never post Issues or reviews."""
import unittest
from unittest.mock import patch

from scripts.review import approvals, check


def vote(name, state="APPROVED", head="current", kind="User"):
    return {"user": {"login": name, "type": kind}, "state": state, "commit_id": head}


class ReviewPolicy(unittest.TestCase):
    def test_only_current_distinct_active_votes(self):
        votes = [vote("a"), vote("a"), vote("b"), vote("b", "COMMENTED"),
                 vote("old", head="past"), vote("bot", kind="Bot"), vote("submitter"),
                 vote("c"), vote("c", "CHANGES_REQUESTED"), vote("d"), vote("d", "DISMISSED")]
        self.assertEqual(approvals(votes, "current", "submitter"), {"a", "b"})

    @patch("scripts.review.git", return_value="cases/2026/PT-2026-0001/case.yaml\0")
    @patch("scripts.review.level")
    @patch("scripts.review.api")
    def test_high_evidence_in_either_revision(self, api, level, git):
        pr = {"number": 1, "head": {"sha": "current"}, "user": {"login": "submitter"}}
        for pair in [("author", "report"), ("report", "action"), ("finding", None)]:
            level.side_effect = pair
            api.return_value = [vote("a"), vote("a")]
            with self.assertRaisesRegex(ValueError, "1/2"):
                check("base", "merged", pr)
        level.side_effect = ["author", "author"]
        api.return_value = [vote("a"), vote("b")]
        check("base", "merged", pr)

    @patch("scripts.review.git", return_value="cases/2027/PT-2027-I42/case.yaml\0")
    @patch("scripts.review.level", side_effect=[None, "report"])
    @patch("scripts.review.api", return_value={"pull_request": {}})
    def test_reject_pr_number(self, api, level, git):
        with self.assertRaisesRegex(ValueError, "#42"):
            check("base", "merged", {})
        api.assert_called_once_with("issues/42")

    @patch("scripts.review.level", return_value="report")
    @patch("scripts.review.git")
    def test_only_one_report_and_no_shared_edits(self, git, level):
        prefix = "cases/2026/PT-2026-0028/"
        for other in ("timeline.yaml", "verifications/0074/report.md"):
            git.return_value = prefix + "verifications/0073/report.md\0" + prefix + other + "\0"
            with self.assertRaisesRegex(ValueError, "一份复核"):
                check("base", "merged", {})

    @patch("scripts.review.level", return_value="report")
    @patch("scripts.review.api", return_value={"number": 73})
    @patch("scripts.review.git")
    def test_report_and_attachments_share_one_issue(self, git, api, level):
        prefix = "cases/2026/PT-2026-0028/verifications/0073/"
        git.side_effect = [prefix + "report.md\0" + prefix + "data.csv\0", ""]
        check("base", "merged", {})
        api.assert_called_once_with("issues/73")

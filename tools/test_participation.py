"""Exercise the derived work queue. No external services or case code."""
import json
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import read, verification
from scripts.participation import participation, workload


class Participation(unittest.TestCase):
    def test_only_a_public_link_is_required_for_a_lead(self):
        form = read(".github/ISSUE_TEMPLATE/report.yml")
        inputs = {f["id"]: f.get("validations", {}).get("required", False) for f in form["body"]}
        self.assertEqual(inputs, {"link": True, "credit": False, "note": False})

    def test_linked_paper_keeps_its_thread_but_is_not_assigned(self):
        base = dict(title="A paper", venue="ICML", paper="https://example.org/paper", year=2026)
        report = dict(source="Reader", url="https://github.com/org/repo/issues/4", topic="复现")
        case = dict(**base, id="PT-2026-0011", kind="核算", sources=[dict(id="main", url=report["url"])])
        paper = dict(**base, id="L-111111111111", reports=[report])
        archived = dict(paper, id="L-222222222222", case_id=case["id"])
        rows = json.loads(participation([case], [paper, archived]))
        self.assertEqual([r["id"] for r in rows], [case["id"], paper["id"], archived["id"]])
        self.assertNotIn("work", rows[0])
        self.assertEqual(rows[1]["work"], "gpu")
        self.assertEqual(rows[2]["case_id"], case["id"])
        self.assertNotIn("work", rows[2])

    def test_suggestions_use_the_source_and_topic(self):
        self.assertEqual(workload({"url": "https://github.com/org/project/issues/1"}), "cpu")
        self.assertEqual(workload({"url": "https://x.com/example/status/4"}), "read")
        self.assertEqual(workload({"url": "https://huggingface.co/spaces/name/log"}), "gpu")

    def test_report_credit_is_per_contribution_and_optional(self):
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / "verifications/0123"
            directory.mkdir(parents=True)
            for name in ("", "小李", "匿名"):
                (directory / "report.md").write_text(
                    '---\nrecorded_at: "2027-01-01T00:00:00Z"\ncredit: "' + name +
                    '"\n---\n# Check\nDetails\n', encoding="utf-8")
                self.assertEqual(verification(Path(root), directory).get("credit", ""), name)

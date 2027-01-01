"""Exercise the derived work queue. No external services or case code."""
import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from scripts.catalog import read, verification
from scripts.participation import index_reviews, participation, workload


class Participation(unittest.TestCase):
    def test_review_index_joins_numbers_without_publishing_issue_text_or_private_files(self):
        paper = dict(id="L-111111111111", venue="ICML", year=2026, title="Paper", paper="https://example.org",
                     reports=[dict(source="source", url="https://example.org/post")])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "checks" / paper["id"] / "0012"
            folder.mkdir(parents=True)
            (folder / "bundle.txt").write_text("README.md\ncheck.py\n")
            (folder / "README.md").write_text("scope")
            (folder / "check.py").write_text("raise Exception('never execute evidence')")
            (folder / "local.log").write_text("never bundle this")
            snapshot = root / ".cache/papertrail/reports.tsv"
            snapshot.parent.mkdir(parents=True)
            snapshot.write_text("12\t[PaperTrail report] L-111111111111\n"
                                "15\t[PaperTrail report] L-111111111111\n"
                                "16\t[PaperTrail claim] L-111111111111\n"
                                "17\t[PaperTrail report] L-111111111111 extra\n"
                                "18\t[PaperTrail report] L-000000000000\n")
            files = dict(index_reviews([], [paper], root))
            self.assertEqual(dict(index_reviews([], [paper], root)), files)
            with ZipFile(BytesIO(files["checks/L-111111111111/0012.zip"])) as archive:
                self.assertEqual(archive.namelist(), ["README.md", "check.py"])
                self.assertEqual(archive.read("README.md"), b"scope")
            row, = json.loads(participation([], [paper]))
            self.assertEqual(row["review_issues"], [
                {"number": 15, "bundle": False}, {"number": 12, "bundle": True}])
            snapshot.unlink()
            self.assertEqual(dict(index_reviews([], [paper], root)), files)
            self.assertEqual(paper["review_issues"], [{"number": 12, "bundle": True}])

    def test_review_zip_rejects_local_paths_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paper = {"id": "L-111111111111"}
            folder = root / "checks" / paper["id"] / "0012"
            folder.mkdir(parents=True)
            (folder / "README.md").write_text("scope")
            (root / "private.txt").write_text("private")
            (folder / "link.txt").symlink_to(root / "private.txt")
            for item in ("../private.txt", "link.txt", ".env", "README.md", "run.exe"):
                (folder / "bundle.txt").write_text("README.md\n" + item + "\n")
                with self.subTest(name=item), self.assertRaises(ValueError):
                    list(index_reviews([], [paper], root))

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

    def test_suggests_a_reproducible_measurement_even_when_a_scan_was_first(self):
        scan = dict(url="https://example.org/refs", focus="references", topic="Citations")
        generic = dict(url="https://huggingface.co/spaces/test/model", topic="Replication")
        evaluation = dict(url="https://example.org/data", focus="evaluation", topic="Check split")
        result = dict(url="https://example.org/check", focus="reconstruction", topic="Test results",
                      locator="Table 2", note="Check the correction",
                      links=[dict(label="Correction", url="https://example.org/correction")])
        base = dict(id="L-111111111111", venue="ICML", year=2026, title="Paper", paper="https://example.org")
        for reports, best in (([scan], scan), ([scan, generic], generic),
                              ([generic, scan, evaluation], evaluation),
                              ([generic, evaluation, result], result), ([result, evaluation, scan], result)):
            row, = json.loads(participation([], [dict(base, reports=reports)]))
            self.assertEqual((row["source"], row.get("focus")), (best["url"], best.get("focus")))
            if best is result:
                self.assertEqual(row["work"], "cpu")
                self.assertEqual(row["lead"], {k: result[k] for k in ("locator", "note", "links")})

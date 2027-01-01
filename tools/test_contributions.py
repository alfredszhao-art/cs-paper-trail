"""Exercise the actual templates in a disposable directory, with no network calls."""
import shutil
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from scripts import catalog
from scripts.build import feeds, weekly
from scripts.new import create
from scripts.validate import validate


class Contributions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.tax = catalog.taxonomy()
        shutil.copytree(catalog.ROOT / "templates", self.root / "templates")
        root = patch.object(catalog, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)
        self.now = datetime.fromisoformat("2027-01-05T10:30:00+08:00")
        self.folder = create(self.root, 42, now=self.now)

    def test_case_draft_and_duplicate_issue(self):
        self.assertEqual(self.folder, self.root / "cases/2027/PT-2027-I42")
        row = catalog.load_cases(self.tax)[0]
        self.assertEqual(row["id"], self.folder.name)
        self.assertEqual(row["added_at"], self.now.isoformat())
        self.assertEqual(row["timeline"][0]["recorded_at"], row["added_at"])
        with self.assertRaisesRegex(ValueError, "title"):
            validate([row], self.tax)
        with self.assertRaisesRegex(ValueError, "#42"):
            create(self.root, 42, now=self.now.replace(year=2028))
        with self.assertRaisesRegex(ValueError, "#42"):
            create(self.root, 42, self.folder.name)

    def test_independent_reports_flow_to_updates(self):
        original = (self.folder / "timeline.yaml").read_bytes()
        for number, hour in [(73, 12), (74, 11)]:
            draft = create(self.root, number, self.folder.name, self.now.replace(hour=hour))
            report = draft / "report.md"
            self.assertEqual(draft.name, f"{number:04d}")
            with self.assertRaisesRegex(ValueError, "标题"):
                catalog.load_cases(self.tax)
            text = report.read_text().replace("\n#\n", f"\n# Test {number}\n")
            report.write_text(text)
            with self.assertRaisesRegex(ValueError, "正文"):
                catalog.load_cases(self.tax)
            report.write_text(text + "\nTest body.\n")
        row = catalog.load_cases(self.tax)[0]
        self.assertEqual((self.folder / "timeline.yaml").read_bytes(), original)
        self.assertEqual(row["evidence_level"], "report")
        self.assertEqual([x["source"] for x in row["timeline"]],
                         ["main", "verification-0074", "verification-0073"])
        self.assertEqual(row["updated_at"], self.now.replace(hour=12).isoformat())
        self.assertIn("Test 73", feeds([row]))
        summary = dict(weekly([row]))["index/weekly/2027-W01.md"]
        for num in (73, 74):
            self.assertIn(f"verifications/00{num}/report.md", summary)
        with self.assertRaisesRegex(ValueError, "#73"):
            create(self.root, 73)

    def test_report_issue_cannot_double_as_case_issue(self):
        # Even a manually renamed directory has to pass the shared check.
        draft = create(self.root, 73, self.folder.name, self.now)
        path = draft / "report.md"
        path.write_text(path.read_text().replace("\n#\n", "\n# Test\nBody\n"))
        draft.rename(draft.with_name("0042"))
        row = catalog.load_cases(self.tax)[0]
        row.update(title="Test", year=2027, paper="https://example.org/p", venue="ICML",
                   kind="Test", finding="Test", limit="Test", directions=["ml"],
                   issues=["evaluation"], methods=["code"],
                   acceptance={"kind": "论文集", "url": "https://example.org/a", "label": "Test"})
        row["sources"][0].update(label="Test", url="https://example.org/r")
        with self.assertRaisesRegex(ValueError, "#42"):
            validate([row], self.tax)

"""Paper metadata is independent of source reports and case outcomes."""
import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.bibliography import add_bibliography


class BibliographyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "bylines").mkdir()
        (self.root / "groups").mkdir()
        self.url = "https://openreview.net/forum?id=Sample"
        self.team = {"name": "Sample Lab", "home": "https://example.org/lab",
                     "papers": [{"paper": self.url, "project": "https://example.org/project"}]}

    def save(self, path, data):
        (self.root / path).write_text(yaml.safe_dump(data), encoding="utf-8")

    def test_join_by_paper_only(self):
        self.save("groups/lab.yaml", self.team)
        self.save("bylines/book.yaml", [{"paper": self.url, "authors": ["A", "B"]}])
        rows = [{"title": "Same title", "paper": "https://openreview.net/pdf?id=Sample", "reports": []},
                {"title": "Same title", "paper": "https://example.org/other", "reports": []}]
        add_bibliography(rows, self.root)
        self.assertEqual(rows[0]["byline"], {"authors": ["A", "B"], "source": self.url})
        self.assertEqual(rows[0]["groups"][0]["basis"], "project")
        self.assertEqual(rows[0]["groups"][0]["source"], "https://example.org/project")
        self.assertNotIn("byline", rows[1])
        self.assertNotIn("groups", rows[1])

    def test_preserve_existing_byline_and_reports(self):
        self.team["publications"] = "https://example.org/papers"
        del self.team["papers"][0]["project"]
        self.save("groups/lab.yaml", self.team)
        self.save("bylines/book.yaml", [{"paper": self.url, "authors": ["Alternate"]}])
        report = {"paper_info": {"authors": ["Original"]}, "source": "reader"}
        paper = {"paper": self.url, "reports": [report], "case_id": None}
        add_bibliography([paper], self.root)
        self.assertNotIn("byline", paper)
        self.assertEqual(paper["reports"], [report])
        self.assertIsNone(paper["case_id"])
        self.assertEqual(paper["groups"][0]["basis"], "publications")
        self.assertEqual(paper["groups"][0]["source"], self.team["publications"])

    def test_group_home_alone_cannot_associate_a_paper(self):
        del self.team["papers"][0]["project"]
        self.save("groups/lab.yaml", self.team)
        with self.assertRaisesRegex(ValueError, "项目页"):
            add_bibliography([], self.root)

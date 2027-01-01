"""The reading view follows paper identity and preserves version-specific bylines."""
import unittest

from scripts.connection import REPORT, connection_page, connection_rows


class Connection(unittest.TestCase):
    def setUp(self):
        self.report = dict(url=REPORT + "85", topic="核对", note="摘要", locator="报告第 85 页",
                           recorded_at="2027-01-01T00:00:00Z",
                           links=[dict(label="报告合作图 06", url=REPORT + "38")])
        self.paper = dict(id="L-1", title="Example", paper="https://example.org/1",
                          venue="ICLR", year=2026, case_id=None, reports=[self.report])

    def test_preprint_is_not_added_to_the_search_byline(self):
        self.report["paper_info"] = dict(authors=["A"], preprint_byline={
            "authors": ["B", "A"], "source": "https://example.org/preprint"})
        self.paper["reports"].append(dict(url="https://example.org/discussion", recorded_at="2026-12-31T20:00:00Z"))
        row, = connection_rows([], [self.paper])
        self.assertEqual((row["page"], row["group"], row["kind"]), (85, "06", "补充"))
        self.assertEqual(row["authors"], ["A"])
        self.assertEqual(row["alternate"]["authors"], ["B", "A"])

    def test_a_case_supplies_only_its_own_byline(self):
        case = dict(id="PT-2026-0011", paper=self.paper["paper"], authors=["A"], authors_source="main",
                    sources=[dict(id="main", url="https://example.org/version")])
        self.paper["case_id"] = case["id"]
        row, = connection_rows([case], [self.paper])
        self.assertEqual((row["kind"], row["id"], row["authors"]), ("档案", case["id"], ["A"]))
        self.paper["paper"] = "https://example.org/related"
        row, = connection_rows([case], [self.paper])
        self.assertFalse(row["authors"])

    def test_inline_records_do_not_break_out_of_script(self):
        self.report["note"] = "</script><b>unexpected</b>"
        self.assertNotIn(self.report["note"], connection_page([], [self.paper]))

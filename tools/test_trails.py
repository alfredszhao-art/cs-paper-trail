"""The reading index stays separate from the catalog and keeps report bylines intact."""
import csv
import io
import json
import unittest
from collections import Counter

from scripts.connection import REPORT
from scripts.trails import catalog_records, report_records, report_csv, trail_files


class Trails(unittest.TestCase):
    def test_original_index_only(self):
        rows = list(report_records([]))
        self.assertEqual(Counter(r["cat"] for r in rows),
                         {"journal": 161, "conference": 68, "reject": 15, "withdraw": 17, "preprint": 4})
        self.assertFalse(any(r["main"] for r in rows))
        self.assertEqual(set(r["group"] for r in rows if r["group"]), set(range(1, 16)))
        names = {key: name for r in rows for key, name in zip(r["ident"], r["a"])}
        self.assertEqual(len(names), 1850)
        self.assertLess(len(set(names.values())), len(names))
        self.assertEqual(len(list(csv.reader(io.StringIO(report_csv(rows))))), 266)

    def test_linked_lead_is_one_record_and_does_not_change_case_byline(self):
        case = dict(id="PT-1", title="Study", authors=["A"], paper="https://example.org/a",
                    venue="Test", year=2026)
        lead = dict(id="L-1", case_id=case["id"], authors=["B"], paper="https://example.org/b",
                    reports=[dict(url=REPORT + "85", topic="test")])
        row, = catalog_records([case], [lead])
        self.assertEqual(row["a"], ["A"])
        self.assertEqual(row["aliases"], ["L-1"])
        linked, = (p for p in report_records([lead]) if p["main"])
        self.assertEqual((linked["id"], linked["main"]), ("R85", "PT-1"))

    def test_inline_data_cannot_close_script(self):
        name = "</script><b>unexpected</b>"
        case = dict(id="PT-1", title=name, paper="https://example.org/", venue="Test", year=2026)
        page = dict(trail_files([case], []))["trails.html"]
        self.assertNotIn(name, page)
        data = json.loads(page.split('id="records">')[1].split("</script>")[0])
        self.assertEqual(data[0]["t"], name)

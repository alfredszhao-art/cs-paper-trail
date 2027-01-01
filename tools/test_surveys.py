"""The journal index is searchable without manufacturing conference acceptances."""
import csv
import io
import json
import unittest

from scripts.surveys import load_surveys, survey_records
from scripts.trails import report_records, trail_files


class Surveys(unittest.TestCase):
    def test_cross_source_index(self):
        files = dict(trail_files([], []))
        items = json.loads(files["data/cs-surveys.json"])
        rows = list(survey_records(items, list(report_records([]))))
        table = list(csv.DictReader(io.StringIO(files["data/cs-surveys.csv"].lstrip("\ufeff"))))
        self.assertEqual([r["DOI"] for r in table], [item["doi"] for item in items])
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertEqual({r["kind"] for r in rows}, {"期刊", "预印本"})
        self.assertFalse(any(r.get("pg") for r in rows))
        sample, = (r for r in rows if r["t"].startswith("EmbSAM:"))
        self.assertEqual(len(sample["src"]), 2)
        self.assertEqual(sample["main"], "R268")
        self.assertIn("作者", sample["note"])
        corrected, = (r for r in rows if r["id"] == "J-10.1038/s41467-026-74463-5")
        self.assertIn("未用于作图或分析", corrected["note"])

    def test_doi_source_and_report_join(self):
        item = next(x for x in load_surveys() if "page" not in x)
        for bad in ([item, item], [dict(item, page=311)], [dict(item, blacklight="https://example.org/")],
                    [{k: v for k, v in item.items() if k not in {"blacklight", "observatory"}}]):
            with self.assertRaises(ValueError):
                list(survey_records(bad, list(report_records([]))))

import csv
import io
import json
import unittest

from scripts.sri import sri_files


class SriSource(unittest.TestCase):
    def test_archive_keeps_all_papers_and_links_only_same_year_and_venue(self):
        paper = {"id": "L-1", "forum": "ZO5cn4IfaN", "venue": "ICLR", "year": 2024}
        other = [dict(paper, year=2025), dict(paper, venue="ICML")]
        site = dict(sri_files([], [paper, *other]))
        self.assertTrue(all("sri" not in x for x in other))
        self.assertEqual(paper["sri"], ["ZO5cn4IfaN"])
        body = site["eth-sri.html"]
        data = json.loads(site["data/eth-sri.json"])
        rows = list(csv.DictReader(io.StringIO(site["data/eth-sri.csv"].lstrip("\ufeff"))))
        self.assertEqual(len(rows), len(data["papers"]))
        self.assertEqual(body.count("<section id="), len(rows))
        self.assertEqual(body.count('data-kind="detail"'), len(data["findings"]))
        self.assertIn("case=L-1", body)
        self.assertEqual(sum(bool(r["站内详情"]) for r in rows), 1)
        pair = [r for r in rows if r["原报告分组"] == "u5PBzl1YZJ"]
        self.assertEqual(len(pair), 2)
        self.assertEqual(len({r["图证备份"] for r in pair}), 1)
        self.assertIn("iclr2027-irregularities/u5PBzl1YZJ/", pair[0]["图证备份"])

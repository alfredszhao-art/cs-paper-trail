"""Regression tests for the acceptance and deduplication rules."""
import copy
import json
import unittest

from tools.build import ROOT, validate


class Eligibility(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "data/cases.json").read_text())
        self.item = copy.deepcopy(self.rows[0])

    def test_all_entries(self):
        validate(self.rows)
        self.assertTrue(any(r.get("outcome") == "录用后撤回" for r in self.rows))

    def test_requires_acceptance_reference(self):
        for value in (None, {}, {"kind": "投稿", "url": self.item["paper"], "label": "投稿"},
                      {"kind": "论文集", "url": "https://arxiv.org/abs/1234.56789", "label": "预印本"}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate([{**self.item, "acceptance": value}])

    def test_excluded(self):
        for fields in ({"track": "投稿"}, {"track": "演示"}, {"outcome": "拒稿"},
                       {"outcome": "撤回"}, {"outcome": "未录用"}, {"id": "C062"}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                validate([{**self.item, **fields}])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate([self.item, {**self.rows[1], "related": [self.item["paper"]]}])


if __name__ == "__main__":
    unittest.main()

"""Regression tests for the acceptance and deduplication rules."""
import copy
import unittest

from scripts.catalog import load_cases, taxonomy
from scripts.validate import validate as validate_rows


TAX = taxonomy()


def validate(rows):
    validate_rows(rows, TAX)


class Eligibility(unittest.TestCase):
    def setUp(self):
        self.rows = load_cases(TAX)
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

    def test_issue_number_is_unique_across_years(self):
        rows = copy.deepcopy(self.rows[:2])
        for row, year in zip(rows, [2026, 2027]):
            row.pop("legacy_id", None)
            row["id"] = f"PT-{year}-I42"
            row["path"] = f"cases/{year}/{row['id']}"
            row["added_at"] = str(year) + row["added_at"][4:]
            validate([row])
        with self.assertRaisesRegex(ValueError, "#42"):
            validate(rows)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate([self.item, {**self.rows[1], "related": [self.item["paper"]]}])


if __name__ == "__main__":
    unittest.main()

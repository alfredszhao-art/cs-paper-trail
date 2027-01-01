"""The front page is a reading aid. Evidence, identity and outcomes come from the catalog."""
import unittest

from scripts.catalog import ROOT, taxonomy
from scripts.home import comparison, developments, question_cards, update_cards
from scripts.progress import derive


class Home(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tax = taxonomy()

    def record(self, key, resolution, *events):
        # The live cases can acquire new decisions or be reopened at any time.
        row = {
            "id": key, "title": "Example", "venue": "ICML", "year": 2026,
            "paper": "https://example.org/paper", "updated_at": "2026-12-29T00:00:00Z",
            "resolution": resolution, "claim": {"zh": "评审违规", "en": "Review irregularity"},
            "sources": [{"id": e["id"], "url": "https://example.org/" + e["id"]} for e in events],
            "timeline": [{"recorded_at": "2026-12-29T00:00:00Z", "source": e["id"],
                          "summary": "说明", **e} for e in events],
        }
        row["progress"] = derive(row, self.tax)
        return row

    def test_compare_the_two_baselines_and_use_recomputed_averages(self):
        data = comparison(ROOT / "checks/L-0e3913571184/0014")
        self.assertEqual((data["before"], data["after"], data["total"]), (28, 0, 28))
        self.assertEqual((data["old_gap"], data["new_gap"]), ("24.28", "15.96"))
        self.assertEqual(data["score_rows"].count("<tr><td>"), data["total"])

    def test_request_is_not_retraction_and_superseded_announcement_stays_out(self):
        row = self.record(
            "P1", "withdrawal-requested",
            {"id": "announcement", "type": "disposition", "summary": "宣布撤回"},
            {"id": "request", "type": "disposition", "supersedes": ["announcement"]},
        )
        card, = update_cards([row], self.tax)
        self.assertIn("https://example.org/request", card)
        self.assertIn("已申请撤回", card)
        self.assertNotIn("宣布撤回", card)
        self.assertNotIn('data-en="Retracted"', card)
        self.assertIn("2026-12-29", card)

    def test_clarification_and_decision_have_different_sources_and_scopes(self):
        rows = [
            self.record("P1", "clarified", {"id": "reply", "type": "response"},
                        {"id": "status", "type": "disposition"}),
            self.record("P2", "retracted", {"id": "decision", "type": "decision",
                        "result": "misconduct", "summary": "仅限评审流程"},
                        {"id": "notice", "type": "disposition"}),
        ]
        cards = "".join(update_cards(rows, self.tax))
        for expected in ("作者澄清", "正式不端认定", "仅限评审流程",
                         "https://example.org/reply", "https://example.org/decision"):
            self.assertIn(expected, cards)
        self.assertNotIn("https://example.org/notice", cards)

    def test_reversal_displaces_a_finding_even_if_the_publication_was_retracted(self):
        row = self.record(
            "P1", "retracted",
            {"id": "decision", "type": "decision", "result": "misconduct"},
            {"id": "notice", "type": "disposition"},
            {"id": "revised", "type": "reversal", "supersedes": ["decision"]},
        )
        (_, event, label), = developments([row], self.tax)
        self.assertEqual(event["id"], "revised")
        self.assertEqual(label[1], "Reversal")

    def test_specific_source_and_eligibility_survive_new_reports(self):
        item = {"id": "L-123", "kind": "table", "name": "A&B", "source": "report#page=2",
                "question": ["表 1？", "Table 1?"], "test": ["<复核>", "Test"]}
        report = {"url": "https://example.org/report#page=2", "focus": "evaluation"}
        paper = {"id": "L-123", "case_id": None, "title": "A&B", "paper": "https://example.org/paper",
                 "venue": "ICML", "year": 2026,
                 "reports": [{"url": "https://example.org/unrelated", "focus": "reconstruction"}, report]}

        def cards():
            return list(question_cards({"L-123": paper}, [item]))

        card, = cards()
        self.assertIn("report#page=2", card)
        self.assertNotIn("unrelated", card)
        self.assertIn("A&amp;B", card)
        self.assertIn("&lt;复核&gt;", card)
        paper["case_id"] = "PT-2027-I14"
        self.assertEqual(cards(), [])
        paper.update(case_id=None, resolution="retracted")
        self.assertEqual(cards(), [])
        del paper["resolution"]
        report["focus"] = "general"
        self.assertEqual(cards(), [])
        paper["reports"].pop()
        with self.assertRaisesRegex(ValueError, "source"):
            cards()

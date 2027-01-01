import copy
import json
import unittest
from datetime import datetime
from unittest.mock import patch

from scripts.identifiers import direct, match
from scripts.monitor import changes, refresh
from scripts.monitor_pages import alerts
from scripts.monitor_sources import blacklight, crossref, proceedings, title_notices


class Monitoring(unittest.TestCase):
    def test_doi_match_needs_edition_and_unambiguous_version(self):
        rows = [dict(id="A", venue="CVPR", year=2025, title="A title!")]
        header = "stream,year,book,title,p,doi\n"

        def line(path, year=2025, book="CVPR"):
            return (f"https://dblp.org/streams/conf/cvpr,{year},{book},A Title.,"
                    f"https://dblp.org/rec/conf/cvpr/A25,https://doi.org/{path}\n")
        other = line("10.5555/Z", 2023) + line("10.1109/B", book="CVPR Workshops") + line("10.48550/arXiv.222")
        self.assertFalse(match(rows, [header + other]))
        good = header + other + line("10.1109/A")
        self.assertEqual(match(rows, [good])["A"]["doi"], "10.1109/a")
        self.assertFalse(match(rows, [good + line("10.1109/B")]))
        self.assertEqual(direct("https://doi.org/10.1109/A?x=1"), "10.1109/a")
        self.assertFalse(direct("https://example.org/10.1109/A"))

    def test_response_change_disappearance_and_unreviewed_additions(self):
        before = {"10.1000/a": ["a", "来源记录"], "10.1000/b": ["b", "来源记录"]}
        after = {"10.1000/a": ["aa", "作者回应"], "10.1000/c": ["c", "来源记录"]}
        self.assertFalse(list(changes(None, before, "mo", before)))
        self.assertFalse(list(changes(before, before, "mo", before)))
        diff = dict(changes(before, after, "mo", before))
        self.assertIn("作者回应", diff["10.1000/a"])
        self.assertIn("未列出", diff["10.1000/b"])
        self.assertEqual(diff["10.1000/c"], "待筛选")
        data = blacklight(lambda _: "paper_link,summary,note,source_data_link\nhttps://doi.org/10.1000/a,a,b,c\n")
        self.assertEqual(data["10.1000/a"][1], "有回应或说明")

    def test_crossref_matches_original_not_notice(self):
        response = {"message": {"items": [{"DOI": "10.1111/notice",
                    "update-to": [{"DOI": "10.1111/A", "type": "correction"}]}]}}
        got, n = crossref(lambda _: json.dumps(response), {"10.1111/a"}, "2026-01-01")
        self.assertEqual(n, 1)
        self.assertEqual(next(iter(got.values()))[:3], ["10.1111/a", "更正", "10.1111/notice"])
        data = {"message": {"items": [{"DOI": "10.1111/a", "title": ["Notice of Retraction: Example"]}]}}
        got, _, missing = title_notices(lambda _: json.dumps(data), ["10.1111/a"])
        self.assertEqual(missing, [])
        self.assertEqual(alerts({"snapshots": {"titles": got}})["10.1111/a"][0]["label"], "题名含撤稿标记")
        with self.assertRaises(ValueError):
            proceedings(lambda _: "", "https://example.org/a.html")

    @patch("builtins.print")
    def test_calendar_replay_partial_failure_and_recovery(self, output):
        now = datetime.fromisoformat("2027-01-03T09:37:00+08:00")
        later = datetime.fromisoformat("2027-01-04T09:37:00+08:00")
        state = {}
        records = {f"10.1000/{i}": ["hash", "来源记录"] for i in range(851)}
        inventory = {str(i): ["first", "站内记录"] for i in range(3001)}
        remote = {"10.1000/1": ["10.1000/1", "撤稿", "10.1000/notice", ""]}
        with patch("scripts.monitor.feeds") as feed, patch("scripts.monitor.catalog", return_value=inventory):
            feed.retraction_watch.return_value = ({}, 70000)
            feed.crossref.return_value = ({}, 0)
            feed.title_notices.return_value = ({}, 0, [])
            feed.observatory.return_value = records
            feed.blacklight.return_value = copy.deepcopy(records)
            feed.sri.return_value = feed.arxiv.return_value = feed.github.return_value = feed.submissions.return_value = {}
            surveys = [{"doi": "10.1000/1"}]
            self.assertFalse(refresh(state, [], [], surveys, now))
            self.assertEqual(state["weeks"]["2026-W53"]["events"], [])
            refresh(state, [], [], surveys, now)
            self.assertEqual(feed.observatory.call_count, 1)
            feed.observatory.return_value = {}
            feed.retraction_watch.return_value = (remote, 70001)
            feed.crossref.return_value = (remote, 1)
            self.assertEqual(refresh(state, [], [], surveys, later), ["mo"])
            self.assertEqual(state["snapshots"]["mo"], records)
            self.assertEqual(state["checks"]["mo"]["success"], now.isoformat())
            self.assertEqual(len(state["weeks"]["2027-W01"]["events"]), 1)
            feed.observatory.return_value = {**records, "10.1000/1": ["changed", "作者回应"]}
            self.assertFalse(refresh(state, [], [], surveys, later))
            refresh(state, [], [], surveys, later)
            self.assertEqual(len(state["weeks"]["2027-W01"]["events"]), 2)
            self.assertFalse(state["weeks"]["2027-W01"]["errors"])
            self.assertEqual(state["baseline"]["rw"], {})

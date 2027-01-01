import json
import os
import unittest
from datetime import datetime
from unittest.mock import patch

from scripts.channels import bind, official
from scripts.watch_channels import arxiv, forum_snapshot, forums, listing, metadata, public_status, toc, update


class ChannelTests(unittest.TestCase):
    def test_identifiers_and_authority(self):
        rows = [{"id": "X", "paper": "https://arxiv.org/abs/2407.12345v3"},
                {"id": "Y", "paper": "https://openreview.net/forum?id=fghIJKL"}]
        bind(rows, {})
        self.assertEqual(rows[0]["arxiv"], "2407.12345")
        self.assertEqual(rows[1]["forum"], "fghIJKL")
        self.assertFalse(official("https://proceedings.mlr.press@example.org/v2/a.html"))
        self.assertFalse(official("https://example.org/?next=https://proceedings.mlr.press/"))
        self.assertEqual(listing("https://proceedings.neurips.cc/paper_files/paper/2025/hash/ab-Abstract.html"),
                         "https://proceedings.neurips.cc/paper_files/paper/2025/vol38-main-conference")

    def test_private_replies_and_fields_do_not_affect_fingerprint(self):
        root = {"id": "public1", "forum": "public1", "readers": ["everyone"], "mdate": 2}
        hidden = {**root, "id": "hidden", "readers": ["reviewers"]}
        restricted = {**root, "content": {"decision": {"readers": ["chairs"], "value": "secret"}}}
        self.assertEqual(forum_snapshot("public1", [root]), forum_snapshot("public1", [restricted, hidden]))
        self.assertIsNone(forum_snapshot("public1", [hidden]))
        reply = {**root, "id": "reply", "content": {"decision": {"value": "Accept"}}}
        data = forum_snapshot("public1", [root, reply])
        self.assertEqual(data[1], "公开回复 1 条 · 有公开决定")
        self.assertNotIn("Accept", str(data))
        with patch.dict(os.environ, {}, clear=True), patch("scripts.watch_channels.request") as call:
            self.assertEqual(forums(["public1"]), ({}, "pending"))
            call.assert_not_called()

    def test_entries_are_isolated(self):
        first = '<div class="paper"><p>Paper Title A</p><a href="v267/a.html">abs</a></div>'
        second = first.replace("a.html", "b.html").replace("Title A", "Title B")
        entries = toc(first + second, "proceedings.mlr.press")
        amended = toc(first + second.replace("Title B", "Withdrawn Title B"), "proceedings.mlr.press")
        self.assertEqual(entries["a.html"], amended["a.html"])
        self.assertNotEqual(entries["b.html"], amended["b.html"])
        self.assertIsNone(metadata("<title>Just a moment</title>", {"title": "Paper Title A"}))

    def test_version_and_withdrawal(self):
        body = ('<feed><entry><id>https://arxiv.org/abs/2407.12345v2</id><title>Example</title>'
                '<updated>2026-12-12</updated><comment>Withdrawn by authors</comment></entry></feed>')
        with patch("scripts.watch_channels.fetch", return_value=body):
            results = dict(arxiv(["2407.12345", "2407.12346"]))
        self.assertEqual(list(results), ["2407.12345"])
        self.assertIn("撤回", results["2407.12345"][1])

    @patch("builtins.print")
    def test_rerun_preserves_failed_and_only_retries_missing(self, output):
        state = {"checks": {}, "weeks": {"2026-W53": {"events": []}}}
        now = datetime.fromisoformat("2027-01-01T10:00:00+08:00")
        rows = [{"id": k, "arxiv": k} for k in ("a", "b")]
        update(state, rows, "arxiv", lambda _: ({"a": ["1", "v1"], "b": ["1", "v1"]}, ""), now)
        self.assertFalse(state["weeks"]["2026-W53"]["events"])
        state["weeks"]["2027-W01"] = {"events": []}
        update(state, rows, "arxiv", lambda _: ({"b": ["1", "v1"]}, ""), now)
        self.assertEqual(state["channels"]["arxiv"]["a"][2], "v1")
        self.assertTrue(state["checks"]["arxiv"]["failed"])

        def recover(due):
            self.assertEqual(list(due), ["a"])
            return {"a": ["2", "v2"]}, ""
        update(state, rows, "arxiv", recover, now)
        update(state, rows, "arxiv", lambda _: self.fail(), now)
        self.assertEqual(state["weeks"]["2027-W01"]["events"][0][3], "v1 → v2")
        self.assertFalse(state["checks"]["arxiv"]["failed"])

    @patch("builtins.print")
    def test_secondary_index_requires_forum_edition_and_title(self, output):
        state = {"checks": {}, "weeks": {"2026-W53": {"events": []}}}
        now = datetime.fromisoformat("2027-01-01T10:00:00+08:00")
        records = [{"id": "case", "venue": "ICLR", "forum": "ABC123", "year": 2026, "title": "Title"}]
        data = {"cols": ["year", "id", "title", "status"], "rows": [[2026, "ABC123", "Title", "Accepted"]]}
        def refresh():
            public_status(state, records, now, force=True, get=lambda _: json.dumps(data))
        refresh()
        data["rows"][0] = [2025, "ABC123", "Title", "Withdrawn"]
        refresh()
        self.assertTrue(state["checks"]["sri_status"]["failed"])
        data["rows"][0] = [2026, "ABC123", "Other", "Withdrawn"]
        refresh()
        self.assertEqual(state["snapshots"]["sri_status"]["ABC123"], "Accepted")
        self.assertFalse(state["weeks"]["2026-W53"]["events"])
        data["rows"][0] = [2026, "ABC123", "Title", "Withdrawn"]
        refresh()
        self.assertEqual(state["weeks"]["2026-W53"]["events"][0][1:3], ["sri_status", "case"])
        self.assertNotIn("openreview", state["checks"])

    def test_neurips_publication_doi(self):
        from scripts.identifiers import neurips_record
        url = "https://proceedings.neurips.cc/paper_files/paper/2025/hash/be690ea16f005c174f6c4102a5970e67-Abstract-Conference.html"
        row = {"venue": "NeurIPS", "year": 2025, "title": "TTRL: Test-Time Reinforcement Learning", "paper": url}
        body = ('<meta name="citation_title" content="TTRL: Test-Time Reinforcement Learning">'
                '<meta name="citation_doi" content="10.52202/085713-4376">')
        self.assertEqual(neurips_record(row, lambda _: body)["doi"], "10.52202/085713-4376")
        self.assertIsNone(neurips_record({**row, "year": 2024}, lambda _: self.fail()))
        self.assertIsNone(neurips_record(row, lambda _: body.replace("TTRL", "Unrelated")))
        self.assertIsNone(neurips_record(row, lambda _: body.replace("10.52202", "10.48550")))

    def test_cvf_program_excludes_ambiguous_and_cross_edition_titles(self):
        from scripts.watch_channels import cvf_program
        listing_url = "https://openaccess.thecvf.com/CVPR2025?day=all"
        papers = {"url": {"title": "Paper A", "venue": "CVPR", "year": 2025}}
        entry = {"name": "Paper A", "authors": [{"fullname": "A"}]}
        with patch("scripts.watch_channels.public_page") as get:
            get.return_value = json.dumps({"results": [entry]})
            self.assertIn("url", cvf_program(listing_url, papers))
            self.assertEqual(cvf_program(listing_url.replace("2025", "2024"), papers), {})
            get.return_value = json.dumps({"results": [entry, entry]})
            self.assertEqual(cvf_program(listing_url, papers), {})

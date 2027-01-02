import csv
import io
import json
import unittest

from scripts.archives import archive_files, matcher


class ArchiveTests(unittest.TestCase):
    def test_keep_ambiguous_and_distinct_claims_separate(self):
        first = dict(id="L-1", paper="https://doi.org/10.1234/abc", reports=[{"url": "https://example.org/A"}])
        second = dict(first, id="L-2", reports=[{"url": "https://example.org/B"}])
        match = matcher([], [first, second])
        record = dict(source="https://example.org/A", paper=first["paper"])
        self.assertEqual(match(record), "L-1")
        self.assertIsNone(match(dict(record, source="https://example.org/C")))
        single = matcher([], [first])
        self.assertIsNone(single(dict(record, collection="broadside", source="https://example.org/B")))

    def test_both_exports_retain_caveats_and_source_links(self):
        source = "https://opencvopen.cv/zh/index.html#p8559"
        entry = {"id": "L-1", "paper": "https://example.org/p", "reports": [{"url": source}]}
        site = dict(archive_files([], [entry]))
        archive = json.loads(site["data/archives.json"])
        self.assertEqual(archive["total"], len(archive["records"]))
        self.assertEqual(sum(c["count"] for c in archive["collections"]), archive["total"])
        self.assertEqual(archive["total"], sum(1 for _ in csv.DictReader(io.StringIO(site["data/archives.csv"]))))
        self.assertEqual(entry["archive_count"], 1)
        self.assertEqual(entry["archive_source"], "irregular")
        flags = json.loads(site["data/archives/irregular.json"])
        self.assertEqual({r["id"] for r in flags if "较弱" in r["state"]}, {"p2362", "p59656"})
        self.assertEqual(sum(r.get("trail") == "L-1" for r in flags), 1)
        self.assertEqual(sum("误报" in r["state"] for r in json.loads(site["data/archives/refchecker.json"])), 59)
        self.assertIn('href="?source=broadside"', site["archives.html"])
        self.assertIn("已更正", site["data/archives/blacklight.json"])

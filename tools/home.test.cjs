const { test } = require("node:test");
const assert = require("node:assert/strict");
const { frontView, paperQuery, reportMatches, concernPage, recordText } = require("../website/home.js");

test("home sections never hide a shared search, case, facet or progress link", () => {
  const view = q => frontView(new URLSearchParams(q), ["venue", "year", "issues", "lead_type"]);
  for (const query of ["", "lang=zh", "lang=en", "utm_source=post", "feed=closed", "view=home&feed=concerns"]) {
    assert.equal(view(query), "home");
  }
  assert.equal(view("view=home&feed=closed&case=PT-2026-0001"), null);
  assert.equal(view("show=closed&order=latest"), "updates");
  assert.equal(view("order=priority"), "updates");
  assert.equal(view("lang=zh&more=1"), "questions");
  assert.equal(view("topic=all&conf=ACL"), "questions");
  assert.equal(view("view=updates&topic=all"), "updates");
  assert.equal(view("view=updates&show=accountability"), "updates");
  assert.equal(view("view=checks&lang=en"), "checks");
  assert.equal(view("view=questions&topic=figures&conf=ICLR&page=4"), "questions");
  assert.equal(view("view=questions&topic=data&reply=1&case=L-123"), null);
  assert.equal(view("view=updates&show=pending&case=PT-2026-0011"), null);
  assert.equal(view("lang=en&utm_source=post&view=questions"), "questions");
  assert.equal(view("view=updates"), "updates");
  for (const query of ["lead_type=tool", "view=search", "view=progress", "q=FLAME", "q=", "case=C011",
    "view=questions&scope=checks", "view=checks&venue=ICML", "year=2026", "issues=baselines",
    "author=Name", "group=lab", "sort=recent", "scope=cases&status=finding"]) {
    assert.equal(view(query), null, query);
  }
});

test("concern filters apply to the same report and count each paper once", () => {
  const rows = [
    {venue: "ACL", reports: [{group: "data"}, {group: "figures", reply: "https://example.org"}]},
    {venue: "ICLR", reports: [{group: "data", reply: "https://example.net"}]}
  ];
  assert.deepEqual(concernPage(rows, "all", "", false, 1).rows, rows);
  assert.equal(concernPage(rows, "data", "ACL", true, 1).total, 0);
  assert.deepEqual(concernPage(rows, "figures", "", true, 1).rows, [rows[0]]);
  assert.deepEqual(concernPage(rows, "data", "", true, 1).rows, [rows[1]]);
});

test("paging clamps old links after the list shrinks and never drops a paper", () => {
  const rows = Array.from({length: 12}, (_, id) => ({id, reports: [{group: "data"}]}));
  const page = n => concernPage(rows, "all", "", false, n);
  for (const n of [null, "NaN", 0, -3, 1.5]) assert.equal(page(n).current, 1);
  assert.equal(page(90).current, 2);
  assert.deepEqual([...page(1).rows, ...page("2").rows], rows);
});

test("search indexes content, including nested source URLs, without JSON keys or nulls", () => {
  const content = recordText({title: "A‑B", year: 2027, byline: null,
    reports: [{note: "图 3", url: "https://example.org/#fig3"}]});
  assert.equal(content, "a-b 2027 图 3 https://example.org/#fig3");
});

test("paper identifiers survive PDF paths, versions, shares and pasted typography", () => {
  for (const url of ["https://arxiv.org/abs/2606.06891", "arXiv:2606.06891v2",
    "https://arxiv.org/pdf/2606.06891v2.pdf#page=1", "https://arxiv.org/html/2606.06891v1"]) {
    assert.equal(paperQuery(url), "2606.06891");
  }
  assert.equal(paperQuery("  Stream3D‑VLM "), "Stream3D-VLM");
  assert.equal(paperQuery("https://doi.org/10.1007/978-3-032-37211-6_8?src=mail"), "10.1007/978-3-032-37211-6_8");
  assert.equal(paperQuery("https://openreview.net/forum?id=1BLni5Uxsd&noteId=abc"), "1BLni5Uxsd");
  assert.equal(paperQuery("https://openreview.net/pdf?id=1BLni5Uxsd"), "1BLni5Uxsd");
});

test("leave unrelated links, malformed IDs and report anchors intact", () => {
  for (const url of ["https://arxiv.org.example.org/pdf/2606.06891", "https://openreview.net/forum?id=a",
    "https://openreview.net/profile?id=1BLni5Uxsd", "https://doi.org/10.1234/%XY",
    "https://github.com/paper/repo/issues/12#issuecomment-15", "https://x.com/i/web/status/123"]) {
    assert.equal(paperQuery(url), url);
  }
});

test("a link preview matches the local catalog without selecting an arbitrary paper", () => {
  const report = "https://example.org/report";
  const rows = [
    {id: "P1", paper: "https://arxiv.org/abs/2606.06891", source: report, title: "One"},
    {id: "L1", case_id: "P1", paper: "https://arxiv.org/abs/2606.06891v2", source: report, title: "One"},
    {id: "P2", paper: "https://example.org/other", source: report, title: "Two"}
  ];
  assert.deepEqual([...reportMatches(rows, "https://arxiv.org/pdf/2606.06891v2.pdf")], [["P1", "One"]]);
  assert.deepEqual([...reportMatches(rows, report).keys()], ["P1", "P2"]);
  assert.equal(reportMatches(rows, report + "#different").size, 0);
});

const { test } = require("node:test");
const assert = require("node:assert/strict");
const { frontView, paperQuery } = require("../website/home.js");

test("home sections never hide a shared search, case, facet or progress link", () => {
  const view = q => frontView(new URLSearchParams(q), ["venue", "year", "issues"]);
  assert.equal(view("lang=zh"), "updates");
  assert.equal(view("show=accountability"), "updates");
  assert.equal(view("view=home&lang=en"), "home");
  assert.equal(view("view=updates&show=pending&case=PT-2026-0011"), null);
  assert.equal(view("lang=en&utm_source=post&view=work"), "work");
  assert.equal(view("view=updates"), "updates");
  for (const query of ["view=search", "view=progress", "q=FLAME", "q=", "case=C011",
    "view=work&scope=checks", "view=home&venue=ICML", "year=2026", "issues=baselines",
    "author=Name", "group=lab", "sort=recent", "scope=cases&status=finding"]) {
    assert.equal(view(query), null, query);
  }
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

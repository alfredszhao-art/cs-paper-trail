"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const T = require("../website/tasks.js");
const rows = Array.from({length: 48}, (_, i) => ({
  id: "L-" + i.toString(16).padStart(12, "0"), venue: i % 2 ? "ICML" : "CVPR", year: 2026,
  title: "Study " + i, work: i < 20 ? "cpu" : "gpu", topic: "复算",
  paper: "https://example.org/paper", source: "https://example.org/check"
}));
const where = {mode: "read"};

test("machine partitions are disjoint, stable and contain only eligible work", () => {
  const all = [...rows, {...rows[0], case_id: "PT-2026-0001"}, {id: "PT-2026-0001"}];
  const parts = [1, 2, 3, 4].map(part => T.eligible(all, {...where, part, parts: 4}));
  assert.deepEqual(parts.flat().map(r => r.id).sort(), rows.map(r => r.id));
  assert.deepEqual(T.eligible([...all].reverse(), {...where, part: 1, parts: 4}), parts[0].reverse());
  assert.equal(T.eligible(all, {mode: "cpu", venue: "ICML"}).length, 10);
  assert.equal(T.eligible(all, {mode: "gpu"}).length, 28);
  assert.throws(() => T.eligible(all, {...where, part: 5, parts: 4}));
  assert.throws(() => T.eligible(all, {mode: "other"}));
});

test("duplicate, closed, stale and oversized claims do not occupy a second slot", () => {
  const now = Date.parse("2027-01-01T10:00:00Z");
  const claim = (number, batch, login = "reader") => ({
    title: new URL(T.claimURL(batch)).searchParams.get("title"), number, user: {login},
    state: "open", created_at: new Date(now - 1000).toISOString()
  });
  const active = T.claimed([
    claim(5, [rows[0], rows[7]], "second"), claim(2, rows.slice(0, 5)), claim(3, [rows[5]]),
    {...claim(1, [rows[0]], "first"), state: "closed"},
    {...claim(4, [rows[6]], "stale"), created_at: "2026-12-30T10:00:00Z"},
    {...claim(8, [rows[8]], "pull"), pull_request: {}},
    {...claim(9, rows.slice(10, 15), "flood"), title: "[PaperTrail claim] " + rows.slice(10, 16).map(x => x.id).join(" ")}
  ], now);
  assert.equal(active.size, 6);
  assert.equal(active.get(rows[0].id).number, 2);
  assert.equal(active.get(rows[7].id).name, "second");
  assert.equal(T.eligible(rows, where, active).length, 42);
  assert.throws(() => T.claimURL(rows));
});

test("batches avoid repeats and carry the public sources and a per-paper return link", () => {
  const batch = T.pick(rows, 5, new Set(rows.slice(0, 43).map(r => r.id)));
  assert.deepEqual(batch.map(r => r.id).sort(), rows.slice(43).map(r => r.id));
  assert.throws(() => T.pick(rows, 9));
  const task = T.task(batch[0], "gpu");
  assert.equal(new URL(task.submit).searchParams.get("id"), task.id);
  assert.ok(T.prompt(task).includes(task.source));
  assert.match(task.instruction, /不自动发帖/);
});

test("post types and linked record IDs stay distinct, including across archival", () => {
  const parent = {id:"PT-2027-I123"};
  const linked = {...rows[0], case_id:parent.id};
  const ids = T.related([linked, parent, rows[1]], parent);
  assert.deepEqual(ids, [linked.id, parent.id]);
  for (const kind of ["comment", "report", "response"]) {
    const draft = T.draft(linked.id, kind, "细节 & #3");
    assert.equal(T.topic({title:draft.title}, ids), kind);
    assert.equal(T.topic({title:draft.title + "a"}, ids), null);
    assert.equal(T.topic({title:draft.title, pull_request:{}}, ids), null);
    assert.equal(new URL(draft.url).searchParams.get("body"), draft.text);
    assert.ok(draft.text.includes(linked.id));
  }
  assert.throws(() => T.draft("L-1", "response", ""));
  assert.throws(() => T.draft(parent.id, "claim", ""));
  const long = T.draft(parent.id, "comment", "长".repeat(1900));
  assert.ok(long.paste);
  assert.equal(new URL(long.url).searchParams.get("body"), "");
  assert.ok(long.text.includes("长".repeat(1900)));
});

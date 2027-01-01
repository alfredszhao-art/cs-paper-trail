"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const T = require("../website/tasks.js");
const rows = Array.from({length: 48}, (_, i) => ({
  id: "L-" + i.toString(16).padStart(12, "0"), venue: i % 2 ? "ICML" : "CVPR", year: 2026,
  title: "Study " + i, work: i < 20 ? "cpu" : "gpu", topic: "复算", focus: "evaluation",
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

test("ordinary draws skip old and recent reviews, a targeted follow-up still respects a live claim", () => {
  const older = {...rows[0], review_issues:[{number:12,bundle:true}]};
  const recent = {title:"[PaperTrail report] " + rows[1].id};
  const list = [older,rows[1],rows[2]];
  const reported = T.reported([recent, {...recent,title:recent.title + " other"},
    {title:"[PaperTrail report] " + rows[2].id,pull_request:{}}]);
  assert.deepEqual(T.eligible(list, where, new Map(), reported), [rows[2]]);
  assert.deepEqual(T.eligible(list, {...where, id:older.id}), [older]);
  assert.deepEqual(T.eligible(list, {...where, id:rows[1].id}, new Map(), reported), [rows[1]]);
  assert.deepEqual(T.eligible(list, {...where, id:older.id}, new Map([[older.id, {}]])), []);
  assert.equal(T.task(older,"read").previous[0].issue,T.issues + "/12");
});

test("handoff links stay bound to the right report and keep untrusted text inert", () => {
  const row = {...rows[0], title:"Untrusted title", review_issues:[{number:12,bundle:true}]};
  const issue = {number:12,title:"[PaperTrail report] " + row.id,updated_at:"2027-01-01T12:00:00Z",
    body:"original\r\n\r\n![tracking](https://example.org/pixel)\n# new title\r<script>alert(1)</script>"};
  const md = T.handoff(row,issue);
  assert.ok(md.includes(T.issues + "/12"));
  assert.ok(md.includes("/checks/" + row.id + "/0012.zip"));
  assert.ok(md.includes("\n    ![tracking]") && md.includes("\n    # new title\n    <script>"));
  assert.doesNotMatch(T.handoff(row,{...issue,number:13}),/0012.zip/);
  const prompt = T.continuePrompt(row,12);
  assert.ok(prompt.includes(T.skill) && prompt.includes(T.issues + "/12"));
  assert.doesNotMatch(prompt, /tracking|Untrusted title|--publish/);
  assert.throws(() => T.handoff(rows[1],issue));
  assert.throws(() => T.handoff(row,{...issue,pull_request:{}}));
  assert.throws(() => T.continuePrompt(row,"12;other"));
  assert.throws(() => T.continuePrompt({...row,id:"bogus"},12));
});

test("a busy two-day queue can span more than five pages", async () => {
  let calls=0;
  const items = await T.recent(async url => {
    assert.equal(new URL(url).searchParams.get("page"), String(++calls));
    return Array.from({length:calls < 6 ? 100 : 2}, () => ({created_at:new Date().toISOString()}));
  });
  assert.equal(calls,6);
  assert.equal(items.length,502);
});

test("fresh draws prioritize result reconstruction and preserve directed follow-ups", () => {
  const reconstruction = {...rows[2], focus:"reconstruction",
    lead:{locator:"Table 2", note:"Published control", links:[{label:"Correction",url:"https://example.org/fix"}]}};
  const evaluation = {...rows[1], focus:"evaluation"};
  const refs = {...rows[3], focus:"references"};
  const generic = {...rows[0], focus:"general"};
  const unknown = {...rows[4], focus:undefined};
  const list = [refs, generic, evaluation, reconstruction, unknown];
  const pool = T.eligible(list, where);
  assert.deepEqual(T.pick(pool, 5), [reconstruction, evaluation]);
  assert.deepEqual(T.pick([generic, unknown, refs], 3), []);
  assert.deepEqual(T.eligible([generic, unknown, refs], where), []);
  assert.deepEqual(T.pick(pool, 1, new Set([reconstruction.id])), [evaluation]);
  assert.deepEqual(T.eligible([refs], where), []);
  assert.deepEqual(T.eligible(list, {...where, id:refs.id}), [refs]);
  assert.deepEqual(T.pick(T.eligible(list, where, new Map([[reconstruction.id, {}]]),
    new Set([evaluation.id])), 1), []);
  assert.deepEqual(T.pick(T.eligible(list, {...where, venue:"ICML"}), 1), [evaluation]);
  const task = T.task(reconstruction, "cpu", false, true);
  assert.deepEqual(task.lead, reconstruction.lead);
  assert.ok(T.prompt(T.task(reconstruction, "read")).includes("https://example.org/fix"));
});

"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {tmpdir} = require("node:os");
const {spawnSync} = require("node:child_process");
const T = require("../website/tasks.js");
const cli = path.resolve(__dirname, "../scripts/agent.cjs");
const row = {id:"L-0123456789ab", venue:"ICML", year:2026, title:"Example", work:"cpu",
  topic:"Table", focus:"evaluation", paper:"https://example.org/paper", source:"https://example.org/check"};
const result = {id:row.id, scope:"v1 Table 2", outcome:"match", method:"Recomputed sum",
  expected:"3", observed:"1 + 2 = 3", limitations:"One row only", evidence:row.paper};

// Exercise the real CLI and stdin protocol. The only executable on PATH is this fake gh.
function fakeGitHub() {
  const fs = require("node:fs"), assert = require("node:assert/strict");
  const db = JSON.parse(fs.readFileSync("server.json"));
  const [, , api, host, github, flag, method, url, ...args] = process.argv;
  assert.deepEqual([api, host, github, flag], ["api", "--hostname", "github.com", "--method"]);
  const base = "/repos/alfredszhao-art/cs-paper-trail/issues";
  const input = method === "GET" ? null : JSON.parse(fs.readFileSync(0, "utf8"));
  assert.deepEqual(args, input ? ["--input", "-"] : []);
  let value;
  if (method === "GET" && url === "/user") value = db.user;
  else if (method === "GET" && url.startsWith(base + "?")) {
    assert.ok(url.includes("state=open"));
    value = db.issues.filter(i => i.state === "open");
    // A new Issue may be readable by number before it appears in the list.
    if (db.missing && db.writes.includes("POST")) {
      value = value.filter(i => i.user.id !== db.user.id);
      db.missing--;
    }
  } else if (method === "POST" && url === base) {
    value = {...input, state:"open", user:db.user, created_at:new Date().toISOString(), number:db.issues.length+10};
    if (db.race) db.issues.push({...value, number:1, user:{id:9,login:"other"}});
    db.issues.push(value);
  } else {
    value = db.issues.find(i => base + "/" + i.number === url);
    assert.ok(value);
    if (method === "PATCH") Object.assign(value, input);
    else assert.equal(method, "GET");
  }
  if (input) db.writes.push(method);
  const drop = db.drop === method;
  if (drop) delete db.drop;
  fs.writeFileSync("server.json", JSON.stringify(db));
  if (drop) process.exit(1);
  console.log(JSON.stringify(value));
}

function fixture(t, settings = {}) {
  const cwd = fs.mkdtempSync(path.join(tmpdir(), "pt-agent-"));
  t.after(() => fs.rmSync(cwd, {recursive:true, force:true}));
  const write = (name, text) => fs.writeFileSync(path.join(cwd, name), text, {mode:0o700});
  const read = name => fs.readFileSync(path.join(cwd, name), "utf8");
  const save = data => write("server.json", JSON.stringify(data));
  const server = () => JSON.parse(read("server.json"));
  save({issues:[], writes:[], user:{id:2, login:"reader"}, ...settings});
  write("gh", "#!" + process.execPath + "\n(" + fakeGitHub.toString() + ")();");
  write("data.json", JSON.stringify([row, {...row, id:"L-abcdef012345", case_id:"PT-2026-0001"}]));
  write("checker.cjs", [
    'const fs = require("node:fs"); const task = JSON.parse(fs.readFileSync(0,"utf8"));',
    'if (process.env.GH_TOKEN || process.env.GITHUB_TOKEN || !task.resultFormat || task.id !== "' + row.id + '") process.exit(1);',
    'fs.appendFileSync("ran", "x"); console.log(JSON.stringify(' + JSON.stringify(result) + '));'
  ].join("\n"));
  function call(args, input = result, error) {
    const p = spawnSync(process.execPath, [cli, ...args.split(" "), "--data", "data.json",
      ...(/^(run|preview) /.test(args) ? ["--", process.execPath, "checker.cjs"] : [])], {
      cwd, encoding:"utf8", input:JSON.stringify(input), timeout:12000,
      env:{PATH:cwd, GH_TOKEN:"not-for-checker", GITHUB_TOKEN:"not-for-checker"}
    });
    if (error) {
      assert.equal(p.status, 1, p.stdout);
      assert.match(p.stderr, error);
    } else {
      assert.equal(p.status, 0, p.stderr);
      return JSON.parse(p.stdout);
    }
  }
  return {server, save, call, read, write};
}

const job = " --publish --job first";
test("preview runs the trusted checker offline, public work requires explicit opt-in", t => {
  const {call, server} = fixture(t, {drop:"GET"});
  const preview = call("preview --mode cpu");
  assert.equal(preview.status, "preview");
  assert.equal(preview.draft.title, "[PaperTrail report] " + row.id);
  call("claim --job first", null, /requires --publish/);
  call("run --job first", null, /requires --publish/);
  call("submit --job ..", null, /--job NAME/);
  assert.equal(server().drop, "GET");
});
test("one command turns one claim into an open, unreviewed discussion and can be retried", t => {
  const {call, server, read} = fixture(t);
  const posted = call("run" + job + " --no-credit --mode cpu --venue ICML --part 2/2");
  assert.equal(posted.status, "submitted");
  assert.equal(posted.issue, T.issues + "/10");
  assert.deepEqual(call("run" + job), posted);
  assert.deepEqual(call("status --job first"), posted);
  assert.deepEqual(call("release" + job), posted);
  const {issues, writes} = server();
  assert.deepEqual(writes, ["POST", "PATCH"]);
  assert.equal(read("ran"), "x");
  assert.equal(issues.length, 1);
  assert.equal(issues[0].state, "open");
  assert.match(issues[0].body, /未经人工核验.*\n\n归档不署名/);
  assert.match(issues[0].body, /1 \+ 2 = 3/);
  assert.equal(T.topic(issues[0], [row.id]), "report");
  assert.equal(T.claimed(issues).size, 0);
  call("claim --publish --job second", null, /No matching/);
});
test("interactive agent, validation failures, retry, and literal Markdown", t => {
  const {call, server} = fixture(t);
  const claim = call("claim" + job);
  assert.equal(claim.task.id, row.id);
  assert.match(claim.task.instruction, /只返回 JSON/);
  assert.equal(claim.task.submit, undefined);
  assert.deepEqual(call("claim" + job), claim);
  for (const invalid of [{id:"L-000000000000"}, {outcome:"fraud"}, {observed:""}, {extra:"x"},
    {method:"ghp_" + "x".repeat(22)}, {evidence:"https://secret@example.org/"}])
    call("submit" + job, {...result, ...invalid}, /field|evidence/i);
  assert.deepEqual(server().writes, ["POST"]);
  const done = call("submit" + job, {...result, outcome:"uncertain", observed:"@reader\n![img](https://example.org)"});
  assert.equal(done.issue, claim.issue);
  assert.match(server().issues[0].body, /\n    @reader\n    !\[img\]/);
  assert.deepEqual(call("submit" + job), done);
  assert.deepEqual(server().writes, ["POST", "PATCH"]);
});
test("one run waits for a newly created claim to appear without repeating the POST", t => {
  const {call, server, read} = fixture(t, {missing:2});
  assert.equal(call("run" + job).status, "submitted");
  assert.equal(server().missing, 0);
  assert.deepEqual(server().writes, ["POST", "PATCH"]);
  assert.equal(read("ran"), "x");
});
for (const method of ["POST", "PATCH"]) test("lost " + method + " receipt does not repeat work or posts", t => {
  const {call, server, read} = fixture(t, {drop:method});
  call("run" + job, null, /SAME --job/);
  assert.equal(call("run" + job).status, "submitted");
  assert.deepEqual(server().writes, ["POST", "PATCH"]);
  assert.equal(read("ran"), "x");
});
test("a losing claim releases only its own issue and never starts its checker", t => {
  const {call, read, server} = fixture(t, {race:true, missing:1});
  call("run" + job, null, /lost/);
  assert.throws(() => read("ran"), /ENOENT/);
  assert.equal(call("status --job first").status, "released");
  assert.deepEqual(server().issues.map(i => i.state), ["open", "closed"]);
});
test("explicit release is idempotent and leaves no active task or report", t => {
  const {call, server} = fixture(t);
  call("claim" + job);
  assert.equal(call("release" + job).status, "released");
  assert.equal(call("run" + job).status, "released");
  assert.deepEqual(server().writes, ["POST", "PATCH"]);
  assert.equal(T.claimed(server().issues).size, 0);
});
test("manual claims, the account limit and an unreadable queue prevent new work", t => {
  const {call, save, server} = fixture(t);
  const db = server();
  const manual = {number:1, title:T.claimTitle([row]), user:{id:4, login:"other"},
    created_at:new Date().toISOString(), state:"open"};
  save({...db, issues:[manual]});
  call("run" + job, null, /No matching/);
  const five = Array.from({length:5}, (_, i) => ({id:"L-00000000000" + i}));
  save({...db, issues:[{...manual, user:db.user, title:T.claimTitle(five)}]});
  call("run" + job, null, /five active claims/);
  save({...db, issues:Array(100).fill(manual)});
  call("run" + job, null, /Incomplete queue/);
  assert.deepEqual(server().writes, []);
});
test("a switch of login during a check preserves the result until the original account resumes", t => {
  const {call, write, server, save} = fixture(t);
  const initial = server().user;
  write("checker.cjs", [
    'const fs = require("node:fs"); const db = require("./server.json");',
    'db.user = {id:99,login:"different"}; fs.writeFileSync("server.json", JSON.stringify(db));',
    'console.log(JSON.stringify(' + JSON.stringify(result) + '));'
  ].join("\n"));
  call("run" + job, null, /account changed/);
  assert.equal(call("status --job first").status, "ready");
  assert.deepEqual(server().writes, ["POST"]);
  save({...server(), user:initial});
  write("checker.cjs", "process.exit(10)");
  assert.equal(call("run" + job).status, "submitted");
  assert.deepEqual(server().writes, ["POST", "PATCH"]);
});
test("a stale, edited, foreign or locked claim cannot be overwritten", t => {
  const {call, save, server} = fixture(t);
  call("claim" + job);
  const db = server();
  for (const change of [{created_at:"2000-01-01T00:00:00Z"}, {user:{id:3}}, {body:"human edit"},
    {title:"changed"}, {locked:true}, {pull_request:{}}]) {
    save({...db, issues:[{...db.issues[0], ...change}]});
    call("submit" + job, result, /expired|owner|edited|unavailable/);
    assert.deepEqual(server().writes, ["POST"]);
  }
  save({...db, user:{login:"switch", id:4}});
  call("release" + job, null, /account/);
});
test("checker failure keeps the claim for retry, with no public error dump", t => {
  const {call, write, server} = fixture(t);
  write("checker.cjs", 'console.error("sensitive local log"); process.exit(3);');
  call("run" + job, null, /Checker failed/);
  assert.deepEqual(server().writes, ["POST"]);
  assert.equal(call("status --job first").status, "claimed");
  assert.equal(call("submit" + job, {...result, outcome:"blocked"}).status, "submitted");
});
test("copied agent steps use only selected filters, a bounded count and unique job names", () => {
  const prompt = T.agentPrompt({mode:"cpu",venue:"ACM MM"}, 3, "012345abcdef", true);
  assert.equal(prompt.match(/claim --publish/g).length, 3);
  assert.equal(prompt.match(/release --publish/g).length, 3);
  assert.equal(prompt.match(/submit --publish/g).length, 3);
  assert.match(prompt, /--venue "ACM MM" --en/);
  assert.equal(new Set(prompt.match(/--job pt-[a-z0-9-]+/g)).size, 3);
  assert.throws(() => T.agentPrompt({mode:"cpu", venue:'$(echo bad)'}, 1, "012345abcdef"));
  assert.throws(() => T.agentPrompt({mode:"read"}, 99, "012345abcdef"));
});

test("local drafts use the submission checks, and optional handoff fields survive publishing", t => {
  const {call,server} = fixture(t,{drop:"GET"});
  const detailed = {...result, reproduce:"Read pinned table\nCompare two splits", artifacts:"https://example.org/code/v2",
    next:"Check the original sample log"};
  const draft = spawnSync(process.execPath,[cli,"draft"],{input:JSON.stringify(detailed),encoding:"utf8",env:{PATH:""}});
  assert.equal(draft.status,0,draft.stderr);
  assert.match(draft.stdout,/\n    Read pinned table\n    Compare two splits/);
  call("draft --publish",detailed,/Read-only/);
  call("handoff --issue ..",null,/--issue NUMBER/);
  call("handoff --issue 12 --publish",null,/Read-only/);
  assert.equal(server().drop,"GET");
  const f = fixture(t);
  f.call("claim" + job);
  for (const invalid of [{artifacts:"file:///tmp/secrets"}, {artifacts:"https://example.org/file?token=private"},
                         {reproduce:"ghp_" + "x".repeat(25)}, {next:""}, {next:42}])
    f.call("submit" + job, {...detailed,...invalid}, /field|evidence/i);
  assert.deepEqual(f.server().writes,["POST"]);
  f.call("submit" + job, detailed);
  const post=f.server().issues[0];
  assert.equal(draft.stdout,"# " + post.title + "\n\n" + post.body + "\n");
  assert.ok(post.body.includes(detailed.artifacts) && post.body.includes(detailed.next));
});

test("explicit follow-up claims use the requested paper and never replace a previous report", t => {
  const old={number:12,state:"open",title:"[PaperTrail report] " + row.id,body:"earlier report",user:{login:"alice",id:5}};
  const {call,server,write}=fixture(t,{issues:[old]});
  write("data.json",JSON.stringify([{...row,review_issues:[{number:12,bundle:true}]}]));
  call("preview --mode read",null,/No matching/);
  call("claim" + job,null,/No matching/);
  call("claim" + job + " --id L-111111111111",null,/No matching/);
  const claim=call("claim" + job + " --id " + row.id);
  assert.equal(claim.task.previous.length,1);
  assert.equal(claim.task.previous[0].issue,T.issues + "/12");
  assert.ok(claim.task.previous[0].zip.endsWith("/0012.zip"));
  call("claim" + job + " --id L-111111111111",null,/different paper/);
  assert.equal(call("submit" + job).issue,claim.issue);
  assert.deepEqual(server().issues[0],old);
  assert.deepEqual(server().writes,["POST","PATCH"]);
});

test("a general queue cannot create a public claim or run a checker", t => {
  const {call, server, write} = fixture(t);
  write("data.json", JSON.stringify([{...row, focus:"general"}, {...row, id:"L-111111111111", focus:"references"}]));
  call("run" + job, null, /No matching/);
  assert.deepEqual(server().writes, []);
});

test("a difference requires reproducible steps and a material impact before the claim can be edited", t => {
  const {call, server} = fixture(t);
  const finding = {...result, outcome:"difference", observed:"The test split includes training samples"};
  call("claim" + job);
  call("submit" + job, {...finding, reproduce:"Join IDs"}, /impact and reproduce/);
  call("submit" + job, {...finding, impact:"Ranking reversed"}, /impact and reproduce/);
  assert.deepEqual(server().writes, ["POST"]);
  call("submit" + job, {...finding, impact:"Ranking reversed", reproduce:"Join IDs and rescore disjoint subset"});
  assert.match(server().issues[0].body, /Ranking reversed/);
});

"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const origin = "https://alfredszhao-art.github.io";
const report = {
  id:"L-111111111111", scope:"Table 4", outcome:"match", detail:"Checked.\n@someone\n![image](https://example.org/)",
  evidence:"https://example.org/report", consent:true, token:"test-token"
};
const env = {ISSUES_TOKEN:"server-secret", TURNSTILE_SECRET:"verification-secret", LIMIT:{limit:async () => ({success:true})}};

async function post(payload, bindings = env, from = origin) {
  const {default: worker} = await import("../anonymous/worker.mjs");
  const request = new Request("https://relay.invalid/report", {method:"POST", headers:{
    "Origin":from, "Content-Type":"application/json", Cookie:"private", "CF-Connecting-IP":"192.0.2.1"
  }, body:JSON.stringify(payload)});
  return worker.fetch(request, bindings);
}
const good = {success:true, hostname:"alfredszhao-art.github.io", action:"papertrail"};

test("closed by default, validates origin, consent, sizes and report type before sending", async t => {
  const stub = t.mock.method(globalThis, "fetch", async () => {throw Error("unexpected outbound request");});
  assert.equal((await post(report, {})).status, 503);
  assert.equal((await post(report, env, "https://elsewhere.invalid")).status, 403);
  for (const change of [{consent:false}, {id:"fake"}, {evidence:"file:///private"}, {scope:" "},
    {detail:"x".repeat(16500)}, {outcome:"response"}, {outcome:"difference", evidence:""}]) {
    assert.equal((await post({...report, ...change})).status, 400);
  }
  assert.equal(stub.mock.callCount(), 0);
});

test("challenge hostname, action, result, throttling and record membership all gate publishing", async t => {
  let verdict = good;
  const stub = t.mock.method(globalThis, "fetch", async url =>
    url.includes("siteverify") ? Response.json(verdict) : new Response("L-222222222222\n"));
  for (const data of [{success:false}, {...good, hostname:"other.github.io"}, {...good, action:"other"}]) {
    verdict = data;
    assert.equal((await post(report)).status, 403);
  }
  verdict = good;
  assert.equal((await post(report, {...env, LIMIT:{limit:async () => ({success:false})}})).status, 429);
  assert.equal((await post(report)).status, 400);
  assert.equal(stub.mock.calls.filter(c => c.arguments[0].startsWith("https://api.github.com")).length, 0);
});

test("anonymous publication sends only a bounded, inert report and returns a receipt", async t => {
  const sent = [];
  t.mock.method(globalThis, "fetch", async (url, opts) => {
    sent.push([url, opts]);
    if (url.includes("siteverify")) return Response.json(good);
    if (url.includes("record-ids.txt")) return new Response(report.id + "\n");
    return Response.json({number:123, other:"private"}, {status:201});
  });
  const response = await post({...report, author:"private", repo:"arbitrary", title:"not permitted"});
  assert.equal(response.status, 201);
  assert.deepEqual(await response.json(), {number:123});
  assert.equal(sent[0][1].body.get("response"), report.token);
  assert.equal(sent[0][1].body.has("remoteip"), false);
  const [url, options] = sent[2];
  assert.equal(url, "https://api.github.com/repos/alfredszhao-art/cs-paper-trail/issues");
  assert.equal(options.headers.Authorization, "Bearer " + env.ISSUES_TOKEN);
  assert.ok(!/private|192\.0\.2\.1|test-token|arbitrary/.test(JSON.stringify(options)));
  const data = JSON.parse(options.body);
  assert.equal(data.title, "[PaperTrail report] " + report.id);
  assert.ok(data.body.includes("\n    @someone\n    ![image]"));
});

const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {test} = require("node:test");
const {runInNewContext} = require("node:vm");

const browser = {};
runInNewContext(readFileSync(require.resolve("../website/search.js"), "utf8"), browser);
const {reportQuery} = browser;
const post = "https://x.com/juebulangfei/status/2138154154115940706";
const question = "https://www.zhihu.com/question/336304380";
const answer = question + "/answer/758288798";

test("X shares use the entire status ID, including in supplementary links", () => {
  const text = JSON.stringify({links: [{url: post}]});
  for (const share of [post + "/photo/1", post + "?s=20", post.replace("x.com", "mobile.twitter.com"),
    "https://x.com/i/web/status/2138154154115940706"]) {
    assert.ok(reportQuery(share).matches(text));
  }
  assert.ok(!reportQuery(post.slice(0, -1)).matches(text));
  assert.ok(!reportQuery(post).matches("https://www.zhihu.com/answer/2138154154115940706"));
});

test("a Zhihu question includes its answers, an answer excludes its siblings", () => {
  const other = question + "/answer/766527822";
  assert.ok(reportQuery(question + "?utm_source=wechat").matches(answer));
  assert.ok(reportQuery(answer + "/?share=1").matches("https://www.zhihu.com/en/answer/758288798"));
  assert.ok(reportQuery("https://zhihu.com/answer/758288798").matches(answer));
  assert.ok(!reportQuery(answer).matches(other));
  assert.ok(!reportQuery(question.slice(0, -1)).matches(answer));
});

test("prefer the original report over cross-references without reordering the data", () => {
  const first = {source: "知乎", url: question + "/answer/761651809", links: [{url: answer}]};
  const second = {source: "知乎", url: answer, topic: "离线数据与真实推荐场景"};
  const reports = Object.freeze([first, second]);
  assert.equal(reportQuery(answer).preferred(reports), second);
  assert.equal(reportQuery(answer).preferred([first]), first);
  assert.equal(reportQuery("").preferred(reports), null);
  assert.equal(reportQuery("RecSys").preferred(reports), null);
});

test("ordinary text uses all terms per record and respects the selected source in previews", () => {
  const first = {source: "GitHub", url: "https://github.com/example/project"};
  const second = {source: "知乎", url: answer};
  const reports = [first, second];
  const query = reportQuery("  RecSys  知乎 ");
  assert.ok(query.matches(JSON.stringify({title: "recsys", reports})));
  assert.ok(!query.matches("recsys"));
  assert.equal(query.preferred(reports), second);
  assert.equal(reportQuery("", "知乎").preferred(reports), second);
  assert.equal(reportQuery("知乎", "GitHub").preferred(reports), first);
});

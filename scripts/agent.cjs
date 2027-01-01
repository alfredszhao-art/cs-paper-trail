#!/usr/bin/env node
// One opt-in job. The checker receives data on stdin and never chooses a GitHub target.
"use strict";
const fs = require("node:fs");
const {randomUUID} = require("node:crypto");
const {spawnSync} = require("node:child_process");
const {setTimeout: delay} = require("node:timers/promises");
const {parseArgs} = require("node:util");
const T = require("../website/tasks.js");

const help = [
  "node scripts/agent.cjs preview [filters] [-- checker args...]",
  "node scripts/agent.cjs handoff --issue NUMBER [--en] > review.md",
  "node scripts/agent.cjs draft [--no-credit] < result.json > review.md",
  "node scripts/agent.cjs claim --job NAME --publish [filters] [--no-credit]",
  "node scripts/agent.cjs submit --job NAME --publish < result.json",
  "node scripts/agent.cjs run --job NAME --publish [filters] [--no-credit] -- checker args...",
  "node scripts/agent.cjs release --job NAME --publish",
  "node scripts/agent.cjs status --job NAME",
  "Filters: --mode read|cpu|gpu --venue ICML --part 1/4 --data FILE --en --id L-0123456789ab",
  "Default draws only include flagged measurement or evaluation checks without reports. Use --id to follow up.",
  "Use one job name per paper. Retry with the same name from the same directory.",
  "Only --publish writes to GitHub. Your gh account is public even with --no-credit.",
  "Checkers are trusted local executables, not sandboxed. See AGENT_GUIDE.md."
].join("\n");
const fields = {
  scope: "范围 / Scope", method: "方法 / Method", expected: "预期 / Expected",
  observed: "实际 / Observed", limitations: "局限 / Limitations", evidence: "公开依据 / Evidence"
};
const optional = {
  impact: "实质影响 / Impact", reproduce: "复算步骤 / Reproduction", artifacts: "复核材料 / Materials", next: "下一步 / Next check"
};
const resultFormat = {
  id: "exact task id", outcome: Object.keys(T.outcomes).join("|"),
  scope: "primary claim, version and location", method: "what you checked, including counterevidence and corrections",
  expected: "public claim or control", observed: "what you actually found",
  limitations: "uncertainty and missing materials", evidence: "one public HTTPS URL",
  impact: "required for difference: affected primary result, changed comparison and what still holds",
  reproduce: "required for difference: pinned inputs, steps or commands, control and output",
  artifacts: "optional: existing public HTTPS URL for shareable scripts or results",
  next: "optional: one outstanding question, evidence needed and how to interpret it"
};

function report(job, raw) {
  let result;
  try { result = JSON.parse(raw); } catch { throw Error("Expected one JSON result on stdout"); }
  if (result?.id !== job.task.id || typeof result.outcome !== "string" ||
      !Object.hasOwn(T.outcomes, result.outcome) || Object.keys(result).some(k => !Object.hasOwn(resultFormat, k)))
    throw Error("Wrong task ID, outcome or extra fields. Follow resultFormat.");
  if (result.outcome === "difference" && (!result.impact || !result.reproduce))
    throw Error("A material difference needs impact and reproduce. Do not submit minor discrepancies.");
  const lines = ["Agent 自动提交 · 未经人工核验 / Automated check · unreviewed",
    job.noCredit ? "归档不署名 / No archive credit" : "署名 / Credit · GitHub poster",
    T.outcomes[result.outcome].join(" / ")];
  for (const [key, label] of Object.entries({...fields, ...optional})) {
    if (Object.hasOwn(optional, key) && !Object.hasOwn(result, key)) continue;
    const text = result[key];
    if (typeof text !== "string" || !text.trim() || text.length > 2000 ||
        /[\u0000-\u0009\u000b-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(text) ||
        /(?:gh[pousr]_|github_pat_|sk-)[\w-]{16,}|-----BEGIN .*PRIVATE KEY-----|https?:\/\/[^\s/]+@|[?&](?:x-amz-signature|access_token|token|api_key)=/i.test(text))
      throw Error("Missing, oversized or unsafe result field: " + key);
    if ((key === "evidence" || key === "artifacts") && (!/^https:\/\/[^\s]+$/.test(text) || !URL.canParse(text)
        || new URL(text).username || new URL(text).password))
      throw Error("Supply a public HTTPS evidence or materials URL without credentials");
    // Indent every untrusted line as literal text, including Markdown, images and mentions.
    lines.push(label + "\n\n    " + text.trim().replaceAll("\n", "\n    "));
  }
  const draft = T.draft(job.task.id, "report", lines.join("\n\n"));
  return {title: draft.title, body: draft.text};
}

function check(command, task) {
  const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^(GH_|GITHUB_)/i.test(k)));
  const p = spawnSync(command[0], command.slice(1), {env, input: JSON.stringify(task) + "\n",
    encoding: "utf8", maxBuffer: 65536, timeout: 3600000, killSignal: "SIGKILL"});
  if (p.status !== 0) throw Error("Checker failed or timed out. No report sent. Retry or release the claim.");
  return p.stdout;
}

const issues = new URL(T.api).pathname;
function github(path, method = "GET", data) {
  const args = ["api", "--hostname", "github.com", "--method", method, path];
  if (data) args.push("--input", "-");
  const p = spawnSync("gh", args, {input: JSON.stringify(data), encoding: "utf8",
    timeout: 25000, maxBuffer: 12 * 1024 * 1024});
  if (p.status !== 0) {
    const reason = p.error?.code || p.stderr.match(/HTTP \d{3}/)?.[0] || "request failed";
    throw Error("GitHub " + method + " (" + reason + "). Check gh auth status. Retry with the SAME --job.");
  }
  return JSON.parse(p.stdout);
}
const recent = () => T.recent(url => github(issues + new URL(url).search));
const samePost = (i, post) => i.title === post.title && i.body?.replaceAll("\r\n", "\n") === post.body;

// GitHub can serve an Issue by number before listing it. Retry only the reads.
async function waitForListing(matches) {
  let items = await recent();
  for (const ms of [1000, 2000, 4000, 8000]) {
    if (items.some(matches)) break;
    await delay(ms);
    items = await recent();
  }
  return items;
}

async function queue(opt) {
  return opt.data ? JSON.parse(fs.readFileSync(opt.data, "utf8")) :
    await T.get(T.site + "data/participation.json", AbortSignal.timeout(60000)).catch(() => {
      throw Error("Cannot load the published queue. Check Pages or build locally and use --data _site/data/participation.json");
    });
}

async function choose(opt, items) {
  const [part, parts] = opt.part.split("/").map(Number);
  const rows = await queue(opt);
  const pool = T.eligible(rows, {...opt, part, parts}, T.claimed(items), T.reported(items));
  const row = opt.id ? pool[0] : T.pick(pool, 1)[0];
  if (!row) throw Error("No matching tasks free for a material check. Try another venue or partition.");
  if (opt.id) {
    row.review_issues ||= [];
    for (const i of items) {
      if (T.topic(i, [row.id]) === "report" && !row.review_issues.some(r => r.number === i.number))
        row.review_issues.push({number:i.number});
    }
  }
  return {...T.task(row, opt.mode, opt.en, true), resultFormat,
    output: "Return only one JSON object as specified by resultFormat. Use public facts only. Never include secrets, private data or raw logs."};
}

function receipt(job) {
  return {status: job.status, id: job.task.id, issue: job.number ? T.issues + "/" + job.number : null};
}

async function work(action, opt, command, file) {
  let job = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : null;
  if (job && opt.id && opt.id !== job.task.id) throw Error("Job already belongs to a different paper");
  const save = status => {
    job.status = status;
    fs.writeFileSync(file + ".tmp", JSON.stringify(job) + "\n", {mode: 0o600});
    fs.renameSync(file + ".tmp", file);
  };
  if (!job && !["claim", "run"].includes(action)) throw Error("Unknown job in this directory");
  if (job && (action === "status" || ["submitted", "released"].includes(job.status))) return receipt(job);
  const user = github("/user");
  if (!user.login || !user.id || (job && job.owner !== user.id)) throw Error("GitHub account does not match job");
  if (!job) {
    const items = await recent();
    if ([...T.claimed(items).values()].filter(c => c.name === user.login).length >= T.batchLimit)
      throw Error("Account already has five active claims");
    const task = await choose(opt, items);
    const claim = {title: T.claimTitle([task]), body: [
      "Agent 认领 48 小时，完成后在此提交结果。 / Agent check pending for up to 48 hours.",
      T.site + "participate.html?id=" + task.id, "<!-- papertrail-agent:" + randomUUID() + " -->"
    ].join("\n\n")};
    job = {task, owner: user.id, claim, noCredit: Boolean(opt["no-credit"])};
    // Persist the unique marker before POST. A lost response must never produce a second issue.
    save("pending");
    const created = github(issues, "POST", claim);
    job.number = created.number;
    save("pending");
  } else if (!job.number) {
    const matches = i => i.user?.id === user.id && !i.pull_request && samePost(i, job.claim);
    const found = (await waitForListing(matches)).find(matches);
    if (!found) throw Error("Claim not confirmed. Check your GitHub issues before using a new job name.");
    job.number = found.number;
    save("pending");
  }
  if (!Number.isSafeInteger(job.number) || job.number < 1) throw Error("Invalid issue number");
  const path = issues + "/" + job.number;
  function verify() {
    const i = github(path);
    if (i.number !== job.number || i.user?.id !== user.id || i.pull_request)
      throw Error("Issue owner or number changed");
    if (job.post && samePost(i, job.post)) { save("submitted"); return false; }
    if (!samePost(i, job.claim)) throw Error("Claim edited. Refusing to overwrite it.");
    if (i.state === "closed") { save("released"); return false; }
    if (i.state !== "open" || i.locked) throw Error("Issue is unavailable");
    return true;
  }
  function release() {
    if (github(path, "PATCH", {state: "closed"}).state !== "closed")
      throw Error("Release not confirmed. Retry with the same job name.");
    save("released");
  }
  async function ownsClaim() {
    const items = job.status === "pending" ? await waitForListing(i => i.number === job.number) : await recent();
    const owner = T.claimed(items).get(job.task.id);
    // Don't leave a losing claim queued to become active when the winner finishes.
    if (owner?.number < job.number && verify()) {
      release();
      throw Error("Race lost. Released the duplicate claim. Choose a new job name.");
    }
    if (owner?.number !== job.number || owner.name !== user.login)
      throw Error("Claim expired, lost or not visible. Retry with the SAME --job or release. No report sent.");
  }
  if (!verify()) return receipt(job);
  if (action === "release") { release(); return receipt(job); }
  await ownsClaim();
  if (job.status === "pending") {
    if (!verify()) return receipt(job);
    save("claimed");
  }
  if (action === "claim") return {...receipt(job), task: job.task};
  if (!job.post) {
    const raw = action === "run" ? check(command, job.task) : fs.readFileSync(0, "utf8");
    if (opt["no-credit"]) job.noCredit = true;
    job.post = report(job, raw);
    save("ready");
    // A check can take a long time. Confirm the lease again before writing.
    await ownsClaim();
  }
  if (github("/user").id !== job.owner) throw Error("GitHub account changed during check");
  if (verify()) {
    const updated = github(path, "PATCH", job.post);
    if (!samePost(updated, job.post)) throw Error("Report not confirmed. Retry with the same job name.");
    save("submitted");
  }
  return receipt(job);
}

async function main(args) {
  const at = args.indexOf("--");
  const command = at < 0 ? [] : args.splice(at).slice(1);
  const action = args.shift();
  const {values: opt} = parseArgs({args, options: {
    mode: {type:"string", default:"read"}, venue: {type:"string"}, part: {type:"string", default:"1/1"},
    id: {type:"string"}, issue: {type:"string"},
    data: {type:"string"}, job: {type:"string"}, publish: {type:"boolean"}, "no-credit": {type:"boolean"},
    en: {type:"boolean"}, help: {type:"boolean"}
  }});
  if (!action || action === "--help" || opt.help) { console.log(help); return; }
  if (!/^[1-9]\d*\/[1-9]\d*$/.test(opt.part)) throw Error("Use --part i/n, starting with 1/1");
  if (opt.id !== undefined && !/^L-[a-f0-9]{12}$/.test(opt.id)) throw Error("Invalid paper ID");
  if (opt.issue !== undefined && action !== "handoff") throw Error(help);
  if (action === "handoff" || action === "draft") {
    if (opt.publish || opt.job !== undefined || command.length) throw Error("Read-only command. " + help);
    if (action === "handoff") {
      if (!/^[1-9]\d{0,14}$/.test(opt.issue)) throw Error("Use --issue NUMBER");
      const issue = await T.get(T.api + "/" + opt.issue);
      const row = (await queue(opt)).find(r => T.topic(issue, [r.id]) === "report");
      if (!row || issue.number !== Number(opt.issue) || (opt.id && opt.id !== row.id))
        throw Error("Expected a PaperTrail report for a known paper.");
      process.stdout.write(T.handoff(row, issue, opt.en));
    } else {
      const raw = fs.readFileSync(0, "utf8");
      const id = JSON.parse(raw)?.id;
      if (typeof id !== "string" || !/^L-[a-f0-9]{12}$/.test(id) || (opt.id && opt.id !== id)) throw Error("Invalid paper ID");
      const post = report({task:{id}, noCredit:opt["no-credit"]}, raw);
      process.stdout.write("# " + post.title + "\n\n" + post.body + "\n");
    }
    return;
  }
  if (action === "preview" && !opt.publish) {
    const task = await choose(opt, []);
    return {status: "preview", task, ...(command.length && {draft: report({task, noCredit: opt["no-credit"]}, check(command, task))})};
  }
  if (!["claim", "run", "submit", "status", "release"].includes(action)
      || !opt.job || !/^[a-z0-9][a-z0-9_-]{0,63}$/i.test(opt.job)
      || (action === "run") !== Boolean(command.length)) throw Error(help);
  if (action !== "status" && !opt.publish) throw Error("Public GitHub action requires --publish. Use preview to try locally.");
  const dir = ".cache/papertrail";
  fs.mkdirSync(dir, {recursive: true, mode: 0o700});
  const file = dir + "/" + opt.job + ".json";
  const lock = file + ".lock";
  try { fs.writeFileSync(lock, String(process.pid), {flag: "wx", mode: 0o600}); }
  catch (error) {
    if (error.code === "EEXIST") throw Error("Job busy. Check the process in " + lock + " before clearing a stale lock.");
    throw error;
  }
  try { return await work(action, opt, command, file); }
  finally { fs.unlinkSync(lock); }
}

main(process.argv.slice(2)).then(value => {
  if (value) console.log(JSON.stringify(value));
}).catch(error => { console.error(error.message); process.exitCode = 1; });

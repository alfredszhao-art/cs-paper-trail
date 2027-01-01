// Optional signed-out report relay. No cookies, request logs, identity fields or user-selected destinations.
const site = new URL("https://alfredszhao-art.github.io/cs-paper-trail/");
const issues = "https://api.github.com/repos/alfredszhao-art/cs-paper-trail/issues";
const outcomes = new Map([
  ["difference", "主要结果存在差异，待核对 / Material discrepancy to check"],
  ["match", "结果一致 / Matches"],
  ["uncertain", "暂不能判断 / Inconclusive"],
  ["blocked", "运行受阻 / Blocked"]
]);

/** @param {Request | Response} message @param {number} max */
async function bounded(message, max) {
  const reader = message.body?.getReader();
  if (!reader) throw Error("Missing body");
  let bytes = 0, text = "";
  const decoder = new TextDecoder("utf-8", {fatal: true});
  for (;;) {
    const {value, done} = await reader.read();
    if (done) return text + decoder.decode();
    bytes += value.byteLength;
    if (bytes > max) {
      await reader.cancel();
      throw Error("Limit");
    }
    text += decoder.decode(value, {stream: true});
  }
}

/** @param {unknown} value @param {number} max */
function valid(value, max) {
  return typeof value === "string" && value.trim().length > 0 && value.length <= max;
}

/** @param {string} raw */
function submission(raw) {
  const {token, id, outcome, scope, detail, evidence, consent} = JSON.parse(raw);
  if (!valid(token, 2048) || !valid(id, 40) || !valid(outcome, 20) || !outcomes.has(outcome)
      || !/^(L-[a-f0-9]{12}|PT-\d{4}-(\d{4}|I[1-9]\d*))$/.test(id) || consent !== true
      || !valid(scope, 180) || /[\r\n]/.test(scope) || !valid(detail, 2000)) throw Error("Invalid report");
  if (outcome === "difference" && !evidence) throw Error("Missing public evidence");
  if (evidence !== "") {
    if (!valid(evidence, 800) || /\s/.test(evidence)) throw Error("Invalid URL");
    const url = new URL(evidence);
    if (url.protocol !== "https:" || url.username || url.password) throw Error("Invalid URL");
  }
  // Indented code keeps user-supplied images, mentions and links inert in the bot's Issue.
  const rawText = [scope, detail, evidence].filter(Boolean).join("\n\n");
  const quoted = rawText.replace(/\r\n?/g, "\n").split("\n").map(line => "    " + line).join("\n");
  const body = site.href + "?case=" + id + "\n\n匿名投稿，未经核实 / Anonymous, unverified\n\n" +
    outcomes.get(outcome) + "\n\n" + quoted;
  return {token, id, issue: {title: "[PaperTrail report] " + id, body}};
}

/** @param {number} status @param {number} [number] */
function reply(status, number) {
  const headers = {
    "Access-Control-Allow-Origin": site.origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "no-store"
  };
  return Response.json(number ? {number} : {}, {status, headers});
}

/** @type {ExportedHandler<Env>} */
const worker = {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== "/report" || request.headers.get("Origin") !== site.origin) return reply(403);
    if (request.method === "OPTIONS") return reply(200);
    if (request.method !== "POST") return reply(405);
    if (request.headers.get("Content-Type")?.split(";")[0] !== "application/json") return reply(415);
    if (!env.ISSUES_TOKEN || !env.TURNSTILE_SECRET || !env.LIMIT) return reply(503);

    let data;
    try {
      data = submission(await bounded(request, 16384));
    } catch { return reply(400); }
    const signal = AbortSignal.timeout(14000);
    try {
      const verify = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
        method: "POST", signal, redirect: "error",
        body: new URLSearchParams({secret: env.TURNSTILE_SECRET, response: data.token})
      });
      if (!verify.ok) return reply(503);
      const verdict = JSON.parse(await bounded(verify, 8192));
      if (verdict.success !== true || verdict.hostname !== site.hostname || verdict.action !== "papertrail") return reply(403);
      // Shared per-location limit, without a persistent identifier for a visitor.
      if (!(await env.LIMIT.limit({key: "public-reports"})).success) return reply(429);
      const ids = await fetch(site.href + "data/record-ids.txt", {signal, redirect: "error", cf: {cacheTtl: 300}});
      if (!ids.ok) return reply(503);
      if (!(await bounded(ids, 2_000_000)).split("\n").includes(data.id)) return reply(400);
      const created = await fetch(issues, {
        method: "POST", signal, redirect: "error",
        headers: {"Authorization": "Bearer " + env.ISSUES_TOKEN, "Content-Type": "application/json",
          "User-Agent": "PaperTrail-Anonymous", "Accept": "application/vnd.github+json"},
        body: JSON.stringify(data.issue)
      });
      if (created.status !== 201) return reply(502);
      const {number} = JSON.parse(await bounded(created, 131072));
      return Number.isSafeInteger(number) && number > 0 ? reply(201, number) : reply(502);
    } catch { return reply(503); }
  }
};
export default worker;

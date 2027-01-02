"use strict";
const T = PaperTrailTasks;
const $ = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const en = params.get("lang") === "en";
const tr = (zh, english) => en ? english : zh;
const local = (id, action = "") => "participate.html?" + new URLSearchParams({
  id, ...(action && {action}), ...(en && {lang: "en"})
});
const paperPage = id => "./?case=" + encodeURIComponent(id) + (en ? "&lang=en" : "");
function node(tag, text, cls) {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
function link(label, url, cls) {
  const a = node("a", label, cls);
  const target = new URL(url, document.baseURI);
  if (target.origin === location.origin) a.href = target.href;
  else if (target.protocol === "https:") {
    a.href = target.href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
  }
  return a;
}
function button(label, onClick, cls) {
  const b = node("button", label, cls);
  b.type = "button";
  b.onclick = onClick;
  return b;
}
function download(file, text, type = "text/plain") {
  const a = node("a");
  a.download = file;
  a.href = URL.createObjectURL(new Blob([text], {type: type + ";charset=utf-8"}));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
async function copy(text, button) {
  const original = button.textContent;
  try {
    await navigator.clipboard.writeText(text);
    button.textContent = tr("已复制", "Copied");
    setTimeout(() => { button.textContent = original; }, 1800);
  } catch {
    const field = node("textarea");
    field.readOnly = true;
    field.value = text;
    field.setAttribute("aria-label", tr("手动复制", "Copy manually"));
    button.after(field);
    field.select();
  }
}
function assignment(row, mode) {
  return button(tr("复制给 AI", "Copy for an agent"), e => {
    const task = T.task(row, mode, en);
    copy(T.prompt(task, en), e.currentTarget);
  });
}
function citation(row) {
  return node("div", [row.id, row.venue, row.year].filter(Boolean).join(" · "), "kicker");
}
function references(row) {
  const actions = node("div", undefined, "actions");
  actions.append(link(tr("论文 ↗", "Paper ↗"), row.paper),
    link(tr("原始线索 ↗", "Source ↗"), row.source),
    link(tr("档案详情", "Catalog entry"), paperPage(row.id)));
  return actions;
}
const savedBatch = "papertrail.current-batch";
function dashboard(rows) {
  $("pool").hidden = false;
  const form = $("assign"), venue = $("venue"), box = $("batch"), draw = $("draw");
  const seen = new Set();
  let reserved = new Map(), reported = new Set(), checked = null, batch = [], mode = "read";
  const current = () => ({mode: form.elements.mode.value, venue: venue.value});
  const candidates = () => T.eligible(rows, current(), reserved, reported);
  $("auto").onclick = e => {
    const key = Array.from(crypto.getRandomValues(new Uint8Array(6)), n => n.toString(16).padStart(2, "0")).join("");
    try {
      const requested = Number($("count").value);
      const count = Math.min(requested, candidates().length);
      if (count) copy(T.agentPrompt(current(), count, key, en), e.currentTarget);
    } catch {
      $("notice").textContent = tr("请切换到全部会议再复制指令。", "Choose All venues before copying.");
    }
  };
  function choices() {
    const selected = venue.value;
    const choices = T.eligible(rows, {mode: current().mode});
    const venues = [...new Set(choices.map(r => r.venue).filter(Boolean))].sort();
    venue.replaceChildren(new Option(tr("全部会议", "All venues"), ""),
      ...venues.map(v => new Option(v, v)));
    if (venues.includes(selected)) venue.value = selected;
  }
  function available() {
    const n = candidates().length;
    $("availability").textContent = n
      ? tr("有 " + n + " 篇论文可供重点核查。请先确认实际算力需求。",
        n + " candidates with specific concerns about measurements or evaluation. Verify costs before starting.")
      : tr("暂无符合条件的重点任务。可更换筛选条件或接续已有复核。",
        "No matching priority checks. Change filters or continue an existing review.");
    draw.disabled = !n;
    $("auto").disabled = !n;
  }
  function showBatch() {
    box.replaceChildren();
    if (checked === null) box.append(node("p", tr("已恢复本标签页上次分配的任务。开始前请刷新认领。", "Your last batch was restored. Refresh claims before starting."), "muted"));
    if (checked === false) box.append(node("p", tr("未能读取 GitHub 认领状态，仅给出本地建议。运行前请先查重。",
      "GitHub claims are unavailable. These are local suggestions. Check before running."), "warning"));
    if (!batch.length) {
      box.append(node("p", tr("暂无可分配的论文，试试其他筛选。", "No available papers. Try another filter.")));
      return;
    }
    const free = batch.filter(r => !reserved.has(r.id) && !reported.has(r.id));
    const actions = node("div", undefined, "actions");
    if (free.length) actions.append(link(tr("在 GitHub 认领 ↗", "Reserve on GitHub ↗"), T.claimURL(free), "action primary"));
    actions.append(button(tr("下载任务 JSONL", "Download JSONL"), () => {
      const lines = batch.map(r => JSON.stringify(T.task(r, mode, en)));
      download("papertrail-" + mode + ".jsonl", lines.join("\n") + "\n", "application/x-ndjson");
    }), button(tr("刷新认领", "Check claims"), () => refresh(false)));
    box.append(actions, node("p", tr("在 GitHub 确认发帖后刷新认领。重叠时以最早生效的编号为准，48 小时或关帖后释放。只分发任务，不自动执行。",
      "Publish the Issue, then refresh. The earliest valid Issue gets the slot for 48 hours or until closed. Nothing runs automatically."), "muted"));
    for (const row of batch) {
      const card = node("article", undefined, "task-card"), links = references(row);
      card.append(citation(row), node("h3", row.title), node("p", row.topic),
        node("p", T.modes[mode][Number(en)]));
      if (row.lead?.locator) card.append(node("p", row.lead.locator, "muted"));
      const claim = reserved.get(row.id);
      if (reported.has(row.id)) card.append(node("p", tr("已有新报告，请先看讨论。", "A report is available. Check the discussion first."), "muted"));
      if (claim) card.append(link(tr("已认领 · ", "Reserved · ") + claim.name + " #" + claim.number +
        " · " + tr("到期 ", "until ") + new Date(claim.until).toLocaleString(), T.issues + "/" + claim.number));
      links.append(assignment(row, mode), link(tr("提交结果", "Report results"), local(row.id, "report"), "action"),
        link(tr("讨论与回应", "Discuss"), local(row.id), "action"));
      card.append(links);
      box.append(card);
    }
    draw.textContent = tr("换一批", "Pick again");
  }
  async function refresh(replace) {
    form.querySelectorAll("input,select,button").forEach(n => n.disabled = true);
    box.replaceChildren(node("p", tr("正在查询公开认领…", "Checking public reservations…")));
    try {
      const recent = await T.recent();
      reserved = T.claimed(recent);
      reported = T.reported(recent);
      checked = true;
    } catch {
      checked = false;
    }
    if (replace) {
      const pool = candidates();
      mode = current().mode;
      if (!pool.some(r => !seen.has(r.id))) seen.clear();
      batch = T.pick(pool, Number($("count").value), seen);
      batch.forEach(r => seen.add(r.id));
      try { sessionStorage.setItem(savedBatch, JSON.stringify({mode, ids: batch.map(r => r.id)})); } catch {}
    }
    form.querySelectorAll("input,select,button").forEach(n => n.disabled = false);
    available();
    showBatch();
    if (replace && innerWidth < 700) box.scrollIntoView({block: "start"});
  }
  form.onchange = e => {
    if (e.target.name === "mode") choices();
    box.replaceChildren();
    draw.textContent = tr("分配任务", "Pick tasks");
    available();
  };
  form.onsubmit = e => { e.preventDefault(); refresh(true); };
  choices();
  available();
  try {
    const previous = JSON.parse(sessionStorage.getItem(savedBatch));
    if (previous && Object.hasOwn(T.modes, previous.mode) && Array.isArray(previous.ids)) {
      mode = previous.mode;
      batch = T.eligible(rows, {mode}).filter(r => previous.ids.includes(r.id)).slice(0, T.batchLimit);
      if (batch.length) {
        form.elements.mode.value = mode;
        batch.forEach(r => seen.add(r.id));
        choices();
        available();
        showBatch();
      }
    }
  } catch {}
  if (en) {
    $("find").placeholder = "Paper title, record ID, review # or link";
    $("example").href += "&lang=en";
  }
  const reviewed = rows.filter(r => r.review_issues?.length)
    .sort((a, b) => b.review_issues[0].number - a.review_issues[0].number);
  $("review-count").textContent = tr("上次构建收录了 " + reviewed.length + " 条有复核报告的论文记录。新报告请看论文讨论页，报告内容仍待核。",
    reviewed.length + " records with reviews at the last build. Check discussions for new reports. Reviews are unverified.");
  function find() {
    const s = $("find").value.toLowerCase().trim(), box = $("matches");
    box.replaceChildren();
    if (!s && !$("reviewed").checked) return;
    const matches = ($("reviewed").checked ? reviewed : rows).filter(r =>
      [r.title, r.paper, r.id, r.source].some(v => v.toLowerCase().includes(s)) ||
      r.review_issues?.some(x => "#" + x.number === s));
    let pos = 0;
    function more() {
      for (const r of matches.slice(pos, pos + 10)) {
        const reviews = r.review_issues || [];
        const note = reviews.length ? " · #" + reviews[0].number +
          (reviews.some(x => x.bundle) ? tr(" · 含复算包", " · Files") : "") : "";
        box.append(link(r.title + " · " + r.id + note, local(r.id)));
      }
      pos += 10;
      if (pos < matches.length) box.append(button(tr("查看更多", "Show more"), e => { e.currentTarget.remove(); more(); }));
    }
    more();
    if (!matches.length) {
      if ($("reviewed").checked) box.append(node("p", tr("未找到已索引的报告，取消勾选可查全部论文。", "No indexed reviews found. Clear the filter to search all papers.")));
      else box.append(link(tr("尚未收录？提交公开链接 ↗", "Missing a paper? Share a link ↗"), T.issues + "/new?template=report.yml"));
    }
  }
  $("find").oninput = $("reviewed").onchange = find;
  $("continue").onclick = () => { $("reviewed").checked = true; find(); $("find").focus(); };
  if (params.get("reviews") === "1") $("continue").click();
}

const types = {
  comment: tr("发表评论", "Comment"),
  report: tr("提交复核结果", "Report a check"),
  response: tr("作者澄清", "Author response")
};
function field(parent, title, kind, required = false, max = 2000) {
  const label = node("label", title);
  const el = node(kind === "textarea" || kind === "select" ? kind : "input");
  if (el.tagName === "INPUT") el.type = kind;
  if (kind === "textarea") el.rows = 4;
  if (kind !== "select") el.maxLength = max;
  el.required = required;
  label.append(el);
  parent.append(label);
  return el;
}

function composer(row) {
  const form = $("compose"), controls = $("fields"), actions = $("send"), info = $("feedback");
  const anon = $("anonymous"), {sitekey, endpoint} = anon.dataset;
  const relay = sitekey && /^https:\/\/[^/]+\/report$/.test(endpoint);
  const tabs = $("tabs"), saved = {};
  let current, submitAnonymous = false, pending = false, widget, proof;
  const outcomes = Object.fromEntries(Object.entries(T.outcomes).map(([key, labels]) => [key, tr(...labels)]));
  function show(kind) {
    if (pending) return;
    if (!saved[kind]) {
      const group = node("div"), fields = {group};
      if (kind === "report") {
        fields.outcome = field(group, tr("这次查到什么？", "Outcome"), "select", true);
        fields.outcome.append(new Option(tr("选择本次核查结果", "Choose an outcome"), ""));
        for (const [key, value] of Object.entries(outcomes)) fields.outcome.append(new Option(value, key));
        fields.scope = field(group, tr("核查范围 · 版本、图表、实验或代码位置", "Scope · version, figure, experiment or code"), "text", true, 180);
      }
      if (kind === "response") group.append(node("p", tr(
        "请说明与论文的关系，提供可以公开核对的依据。署名和身份为发帖者自述。",
        "Describe your role and link public evidence where possible. Authorship is self-declared.")));
      const label = kind === "report" ? tr("复算步骤、主要结果受到的影响、仍成立的结论、反证与局限", "Steps, impact on the main result, what still holds, counterevidence and limits") :
        kind === "response" ? tr("澄清、解释或更正", "Clarification or correction") : tr("问题、补充或不同解释", "Question, evidence or a different interpretation");
      fields.detail = field(group, label, "textarea", true);
      if (kind !== "comment") {
        const proofLabel = kind === "report"
          ? tr("公开依据链接（报告重大差异时必填）", "Public evidence URL (required for a material discrepancy)")
          : tr("公开依据链接（可选）", "Public evidence URL (optional)");
        fields.proof = field(group, proofLabel, "url", false, 800);
        fields.proof.placeholder = "https://…";
        fields.proof.pattern = "https://.+";
      }
      if (kind === "report") {
        fields.outcome.onchange = () => { fields.proof.required = fields.outcome.value === "difference"; };
        fields.credit = field(group, tr("报告署名", "Report credit"), "select");
        fields.credit.append(
          new Option(tr("GitHub 账号", "GitHub username"), "github"),
          new Option(tr("姓名或笔名", "Name or pseudonym"), "named"),
          new Option(tr("归档不署名 · GitHub 账号仍公开", "No archive credit · GitHub login stays public"), "omit"),
          new Option(relay ? tr("免登录匿名提交", "Submit without signing in") :
            tr("匿名导出 · 交由他人代发", "Anonymous export for a trusted intermediary"), "anonymous"));
        fields.name = field(group, tr("公开署名", "Public display name"), "text", false, 80);
        fields.credit.onchange = () => renderActions(fields);
      }
      saved[kind] = fields;
    }
    current = kind;
    for (const b of tabs.children) b.setAttribute("aria-pressed", String(b.dataset.kind === kind));
    controls.replaceChildren(saved[kind].group);
    renderActions(saved[kind]);
  }

  function renderActions(f) {
    if (widget !== undefined) window.turnstile.remove(widget);
    widget = undefined;
    proof = "";
    actions.replaceChildren();
    anon.replaceChildren();
    info.replaceChildren();
    const credit = f.credit?.value;
    submitAnonymous = credit === "anonymous";
    anon.hidden = !submitAnonymous;
    if (f.name) {
      f.name.parentElement.hidden = credit !== "named";
      f.name.required = credit === "named";
    }
    if (submitAnonymous) {
      if (relay) {
        anon.append(node("p", tr("通过项目代发账号公开发布，无需 GitHub 登录。平台仍可能处理网络信息。请删去身份线索和跟踪链接。",
          "The project account posts publicly without your GitHub login. Providers may process network metadata. Remove identifying details and tracking links."), "warning"));
        const check = node("div");
        const consent = node("label", undefined, "consent"), agree = node("input");
        agree.type = "checkbox";
        agree.required = true;
        consent.append(agree, tr("同意立即公开上述内容", "I agree to publish this report immediately"));
        anon.append(check, consent);
        const submit = node("button", tr("匿名公开提交", "Publish without signing in"), "primary");
        submit.disabled = true;
        actions.append(submit);
        const render = () => {
          if (!check.isConnected) return;
          widget = window.turnstile.render(check, {sitekey, action: "papertrail", size: "flexible",
            callback: token => { proof = token; submit.disabled = false; },
            "expired-callback": () => { proof = ""; submit.disabled = true; },
            "error-callback": () => { proof = ""; submit.disabled = true; }});
        };
        if (window.turnstile) render();
        else {
          const script = node("script");
          script.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
          script.onload = render;
          script.onerror = () => { info.textContent = tr("验证服务不可用，仍可下载。", "Challenge unavailable. You can still download."); };
          document.head.append(script);
        }
      } else {
        actions.append(button(tr("复制代发内容", "Copy for intermediary"), e => {
          const result = contents(f);
          if (!result) return;
          const draft = T.draft(row.id, "report", result.text);
          copy(draft.title + "\n\n" + draft.text, e.currentTarget);
        }));
        anon.append(node("p", tr("免登录代发尚未启用。此模式只在本机生成不署名报告，不发帖。请检查正文和链接中的身份信息，再交给信任的人代发。",
          "Account-free posting is not enabled. This mode only exports an unsigned report locally. Remove identifying details and ask a trusted person to post it."), "warning"));
      }
    } else {
      actions.append(node("button", tr("到 GitHub 确认发布 ↗", "Review on GitHub ↗"), "primary"));
      actions.append(node("small", tr("GitHub 会公开账号和正文。", "Your GitHub username and text will be public.")));
    }
    if (current === "report") actions.append(button(tr("下载报告", "Download report"), () => {
      const data = contents(f);
      if (!data) return;
      const draft = T.draft(row.id, "report", data.text);
      download(row.id + ".md", "# " + draft.title + "\n\n    " + draft.text.replaceAll("\n", "\n    "), "text/markdown");
    }));
  }

  function contents(f) {
    const values = [f.scope, f.detail, f.name].filter(Boolean);
    for (const el of values) el.setCustomValidity(el.required && !el.value.trim() ? tr("请填写内容", "Enter text") : "");
    // Downloading a local copy never requires consent to publish.
    if (![...f.group.querySelectorAll("input,textarea,select")].every(el => el.reportValidity())) return;
    const data = {id: row.id, detail: f.detail.value.trim(), evidence: f.proof?.value.trim() || ""};
    const lines = [];
    if (current === "report") {
      const credit = f.credit.value;
      const name = credit === "named" ? f.name.value.trim() : credit === "github" ?
        tr("GitHub 发帖账号", "GitHub poster") : tr("匿名", "Anonymous");
      data.outcome = f.outcome.value;
      data.scope = f.scope.value.trim();
      lines.push(tr("署名 · ", "Credit · ") + name, outcomes[data.outcome], data.scope);
    }
    if (current === "response") lines.push(tr("作者澄清（身份自述）", "Author response (self-identified)"));
    lines.push(data.detail, data.evidence);
    return {data, text: lines.filter(Boolean).join("\n\n")};
  }

  for (const [kind, title] of Object.entries(types)) {
    const tab = button(title, () => show(kind));
    tab.dataset.kind = kind;
    tabs.append(tab);
  }
  form.noValidate = true;
  form.oninput = () => { info.replaceChildren(); };
  form.onsubmit = async e => {
    e.preventDefault();
    if (pending) return;
    const result = contents(saved[current]);
    if (!result) return;
    if (submitAnonymous) {
      if (!relay || !proof || !form.reportValidity()) return;
      pending = true;
      const payload = {...result.data, token: proof, consent: true};
      const controls = [...form.querySelectorAll("button,input,select,textarea"), ...tabs.children];
      for (const el of controls) el.disabled = true;
      info.textContent = tr("正在提交…", "Submitting…");
      try {
        const response = await fetch(endpoint, {method: "POST", credentials: "omit", redirect: "error",
          referrerPolicy: "no-referrer", signal: AbortSignal.timeout(20000),
          headers: {"Content-Type": "application/json"}, body: JSON.stringify(payload)});
        if (!response.ok) throw Error("Relay unavailable");
        const receipt = await response.json();
        if (!Number.isSafeInteger(receipt.number) || receipt.number < 1) throw Error("Invalid response");
        info.replaceChildren(link(tr("已公开提交 · 查看 #", "Published · View #") + receipt.number, T.issues + "/" + receipt.number));
        for (const tab of tabs.children) tab.disabled = false;
        delete saved[current];
        anon.replaceChildren();
        actions.replaceChildren();
      } catch {
        for (const el of controls) el.disabled = false;
        renderActions(saved[current]);
        info.textContent = tr("未确认提交成功。先查看讨论以免重复，再重试或下载报告。", "Posting not confirmed. Check the discussion before retrying or download the report.");
      } finally { pending = false; }
      return;
    }
    const draft = T.draft(row.id, current, result.text);
    if (draft.paste) {
      info.replaceChildren(node("p", tr("正文较长，请复制到 GitHub 的正文框。", "Long post. Copy it into the GitHub body field.")),
        button(tr("复制全文", "Copy full text"), e => copy(draft.text, e.currentTarget)), " ",
        link(tr("打开 GitHub ↗", "Open GitHub ↗"), draft.url));
    } else {
      info.replaceChildren(link(tr("打开预填草稿 ↗", "Open prefilled draft ↗"), draft.url),
        tr("　确认发布后刷新下方评论。", "　Refresh the thread after publishing."));
      window.open(draft.url, "_blank", "noopener,noreferrer");
    }
  };
  show(Object.hasOwn(types, params.get("action")) ? params.get("action") : "comment");
}

function userLine(entry) {
  const date = new Date(entry.created_at).toLocaleDateString(en ? "en" : "zh");
  return node("small", (entry.user?.login || "GitHub") + " · " + date);
}

function continueButton(row, number) {
  return button(tr("复制给 AI 接着查", "Copy follow-up for AI"),
    e => copy(T.continuePrompt(row, number, en), e.currentTarget));
}

function previousChecks(rows, ids) {
  const box = $("previous");
  for (const row of rows.filter(r => ids.includes(r.id))) {
    for (const review of row.review_issues || []) {
      if (box.hidden) {
        box.hidden = false;
        box.append(node("h3", tr("已有复核 · 待核", "Existing reviews · unverified")),
          node("small", tr("先看最新回复和更正，再接着查。复制的指令只生成本地草稿。运行脚本前请先审阅。",
            "Read replies and corrections first. The prompt produces a local draft only. Inspect scripts before running them.")));
      }
      const urls = T.reviewLinks(row, review.number), actions = node("div", undefined, "actions");
      actions.append(link("#" + review.number + tr(" 报告与回复 ↗", " Report and replies ↗"), urls.issue),
        continueButton(row, review.number));
      if (urls.files) actions.append(link(tr("查看复算过程 ↗", "Read the steps ↗"), urls.files),
        link(tr("下载复算包 ZIP", "Download ZIP"), urls.zip));
      box.append(actions);
    }
  }
}

function thread(issue, kind, row) {
  const url = T.issues + "/" + issue.number;
  const root = node("article", undefined, "thread");
  const title = node("div", undefined, "section-title");
  const label = kind === "response" ? tr("作者澄清 · 身份自述", "Author response · self-identified") :
    kind === "report" ? tr("复核结果 · 待核", "Check · unreviewed") : tr("公开评论", "Comment");
  title.append(link("#" + issue.number + " · " + label, url), userLine(issue));
  // GitHub text is untrusted. Never inject HTML, external images or user-controlled link targets.
  const body = (issue.body || "").replaceAll("\r\n", "\n");
  const first = body.split("\n")[0];
  const text = first.startsWith(T.site + "?case=") ? body.slice(first.length).trim() : body;
  const replies = node("div");
  root.append(title, node("p", text, "copy"), replies);
  const tools = node("div", undefined, "actions");
  if (kind === "report") {
    tools.append(button(tr("下载复核记录 .md", "Download review .md"), () =>
      download(row.id + "-" + issue.number + ".md", T.handoff(row, issue, en), "text/markdown")));
    if (!row.review_issues?.some(r => r.number === issue.number))
      tools.append(continueButton(row, issue.number));
  }
  const reply = issue.locked ? link(tr("查看已锁定讨论 ↗", "View locked thread ↗"), url) :
    link(tr("回复此帖 ↗", "Reply on GitHub ↗"), url + "#issuecomment-new");
  tools.append(reply);
  if (issue.comments) {
    let page = 1;
    const more = button(tr("展开回复", "Show replies") + " (" + issue.comments + ")", async () => {
      more.disabled = true;
      try {
        const items = await T.get(T.api + "/" + issue.number + "/comments?per_page=30&page=" + page);
        for (const item of items) {
          const part = node("div", undefined, "reply");
          part.append(userLine(item), " ", link("↗", url + "#issuecomment-" + item.id),
            node("p", item.body, "copy"));
          replies.append(part);
        }
        more.hidden = items.length < 30 || page * 30 >= issue.comments;
        more.textContent = tr("更多回复", "More replies");
        page++;
      } catch {
        more.textContent = tr("重试加载，或到 GitHub 查看 ↗", "Retry or view replies on GitHub ↗");
      } finally { more.disabled = false; }
    }, "reply-button");
    tools.prepend(more);
  }
  root.append(tools);
  return root;
}

function discussion(rows, row) {
  const ids = T.related(rows, row), box = $("threads");
  const byId = new Map(rows.map(r => [r.id, r]));
  previousChecks(rows, ids);
  const fallback = node("div", undefined, "actions");
  for (const id of ids) {
    const q = 'is:issue in:title "' + id + '"';
    fallback.append(link(tr("GitHub 全部讨论 ↗ ", "All on GitHub ↗ ") + id, T.issues + "?q=" + encodeURIComponent(q)));
  }
  async function reload() {
    $("refresh").disabled = true;
    box.replaceChildren(node("p", tr("正在读取公开讨论…", "Loading public discussion…")), fallback);
    let incomplete = false;
    const found = new Map();
    for (const id of ids) {
      try {
        const result = await T.get(T.search(id));
        if (result.incomplete_results || result.items.length < result.total_count) incomplete = true;
        for (const issue of result.items) {
          const kind = T.topic(issue, ids);
          if (kind) found.set(issue.number, {kind, issue, paper: byId.get(issue.title.split(" ").at(-1))});
        }
      } catch { incomplete = true; }
    }
    box.replaceChildren();
    if (incomplete) box.append(node("p", tr("GitHub 结果不完整或暂不可用。请通过下方链接查看原帖。", "GitHub results are partial or unavailable. Use the links below."), "warning"));
    else if (!found.size) box.append(node("p", tr("暂未查到本页发起的讨论。新帖可能稍后才显示。", "No posts from this page found yet. New posts may take time to appear."), "muted"));
    const responses = [...found.values()].filter(r => r.kind === "response").length;
    $("jump").hidden = !found.size;
    $("jump").textContent = tr("查看 " + found.size + " 条讨论", "View " + found.size + " threads") +
      (responses ? tr(" · " + responses + " 条作者自述", " · " + responses + " self-identified author posts") : "") + " ↓";
    const sorted = [...found.values()].sort((a, b) => b.issue.updated_at.localeCompare(a.issue.updated_at));
    for (const item of sorted) box.append(thread(item.issue, item.kind, item.paper));
    box.append(fallback);
    $("refresh").disabled = false;
  }
  $("refresh").onclick = reload;
  reload();
}

async function start() {
  const changeLang = new URLSearchParams(params);
  changeLang.set("lang", en ? "zh" : "en");
  $("lang").href = "?" + changeLang;
  if (en) {
    document.documentElement.lang = "en";
    document.title = "Participate · PaperTrail";
    for (const el of document.querySelectorAll("[data-en]")) el.textContent = el.dataset.en;
    $("lang").textContent = "中文";
    $("home").href = "./?view=search&lang=en";
    $("priority").href += "&lang=en";
    $("queue").href += "?lang=en";
  }
  const response = await fetch("data/participation.json");
  if (!response.ok) throw Error("Catalog unavailable");
  const rows = await response.json();
  $("loading").hidden = true;
  const id = params.get("id");
  if (!id) return dashboard(rows);
  const row = rows.find(r => r.id === id);
  if (!row) {
    $("notice").append(tr("未找到该编号。请先", "Unknown record. "),
      link(tr("选择论文", "Choose a paper"), $("queue").href));
    return;
  }
  $("record").hidden = false;
  document.title = row.id + " · " + tr("复核与讨论", "Checks and discussion") + " · PaperTrail";
  const links = references(row);
  links.append(assignment(row, row.work || "read"));
  $("paper-info").append(citation(row), node("h1", row.title), node("p", row.topic, "intro"), links);
  composer(row);
  discussion(rows, row);
}
start().catch(() => {
  $("loading").hidden = false;
  $("loading").replaceChildren(tr("未能载入。请刷新重试，或前往 ", "Could not load. Retry or visit "),
    link("GitHub Issues", T.issues));
});

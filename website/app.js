"use strict";
const repo = "https://github.com/alfredszhao-art/cs-paper-trail";
const $ = id => document.getElementById(id);
let params = new URL(location.href).searchParams;
let en = params.has("lang") ? params.get("lang") === "en" : !navigator.language.startsWith("zh");
const t = (zh, eng) => (en ? eng : zh);
const formatCount = new Intl.NumberFormat("en-US").format;

const captions = {
  brandScope: ["计算机顶会学术打假", "CS conference investigations"],
  findPaper: ["查论文", "Search"],
  library: ["资料库", "Archives"],
  investigations: ["重点调查", "Investigations"],
  questions: ["有人质疑", "Public concerns"],
  updates: ["处理进展", "Updates"],
  tools: ["调查工具与数据", "Tools and data"],
  breakdown: ["收录统计与证据分布", "Coverage and evidence"],
  publicNotice: ["看到有人公开质疑论文？贴原帖链接即可。GitHub 会显示你的账号和帖子，请勿提交私信、私人信息或未公开评审。",
    "One public link is enough. GitHub displays your account and post. Omit private messages, personal details and confidential reviews."],
  publicURL: ["公开链接", "Public link"],
  whatToCheck: ["论文名、图表位置或疑点（选填）", "Title, figure or concern (optional)"],
  preview: ["预览线索", "Preview lead"],
  draft: ["待提交内容", "Your draft"],
  confirmOnGitHub: ["下一步将把内容带到 GitHub 表单，在那里确认后才会公开。",
    "The next step transfers this draft to GitHub. It becomes public only after you submit it there."],
  edit: ["返回修改", "Edit"],
  openDraft: ["到 GitHub 确认 ↗", "Continue to GitHub ↗"],
  trails: ["串联线索", "Build a trail (中文)"],
  archives: ["外部调查资料库", "Source archives"],
  sriArchive: ["ETH 存档", "SRI archive (中文)"],
  connection: ["合著图谱", "Co-authorship (中文)"],
  participate: ["参与复核", "Contribute"],
  byAuthor: ["作者", "Author"],
  byGroup: ["课题组", "Research group"],
  progress: ["案件进展", "Case progress"],
  paperVenue: ["论文与会议", "Paper · venue"],
  reportedIssue: ["公开质疑", "Reported issue"],
  development: ["最新进展", "Latest development"],
  checked: ["最近核查", "Last checked"],
  monitor: ["监控周报", "Weekly watch"],
  sources: ["来源", "Sources"],
  standards: ["收录标准", "Standards"],
  linksShort: ["关联", "Links"],
  links: ["跨论文关联", "Cross-paper links"],
  title: ["查论文", "Search CS papers"],
  mission: [
    "检索公开质疑、讨论、工具标记和出版记录。收录不代表认定不端。",
    "Search public concerns, discussions, automated flags and publication records. Inclusion is not a finding of misconduct."
  ],
  scopeAll: ["全部记录", "All records"],
  csPapers: ["期刊与预印本 ↗", "Journals & preprints (中文) ↗"],
  scopeCases: ["事件档案", "Case files"],
  scopeLeads: ["论文线索", "Paper leads"],
  scopeChecks: ["重点调查", "Priority leads"],
  subsetNote: [
    "重点调查线索已计入论文线索，事件档案另计。",
    "Priority leads are included in paper leads. Case files are counted separately."
  ],
  distribution: ["事件档案证据分布", "Evidence breakdown (case files)"],
  filters: ["筛选", "Filters"],
  reset: ["清除全部", "Clear all"],
  download: ["导出 JSON", "Export JSON"],
  sortBy: ["排序", "Sort"],
  sortCases: ["事件档案优先", "Case files first"],
  recent: ["最近更新", "Recently updated"],
  newest: ["会议年份（新到旧）", "Year (newest)"],
  oldest: ["会议年份（旧到新）", "Year (oldest)"],
  name: ["论文标题 A–Z", "Title A–Z"],
  colVenue: ["会议 / 编号", "Venue / ID"],
  colRecord: ["论文与公开记录", "Paper & record"],
  colStatus: ["证据状态", "Status"],
  guide: ["参与指南", "Contribute"],
  hint: [
    "多个条件取交集。共同特征本身不能证明不端。",
    "Filters intersect. Shared features alone do not establish misconduct."
  ],
  lead: ["提供原帖", "Share a link"],
  linked: ["跨论文关联索引 ↗", "Cross-paper index ↗"],
  browseCases: ["事件档案页", "Cases index"],
  browseLeads: ["按会议浏览论文线索", "Paper leads by venue"],
  allData: ["档案 JSON", "Cases JSON"],
  leadData: ["线索 JSON", "Leads JSON"],
  correct: ["纠错或回应", "Correct or respond"]
};

const axes = {
  lead_type: ["线索类型", "Lead type"],
  venue: ["会议", "Conference"],
  year: ["会议年份", "Year"],
  origin: ["线索来源", "Lead source"],
  resolution: ["处理结果", "Outcome"],
  evidence_level: ["证据状态", "Evidence"],
  issues: ["问题类型", "Issue"],
  methods: ["检测方法", "Method"],
  directions: ["研究方向", "Field"],
  impact: ["影响范围", "Impact"],
  feature: ["共同特征", "Shared feature"],
  disciplines: ["学科", "Discipline"]
};

const commonAxes = ["lead_type", "venue", "year", "origin", "resolution"];
const caseFilters = Object.keys(axes).filter(key => !commonAxes.includes(key));
const colors = {
  report: "#94632b",
  replication: "#25637a",
  author: "#3d6b52",
  action: "#584d85",
  finding: "#8f3b31"
};

const PAGE_SIZE = 30;
const FACET_PREVIEW = 6;
const openFacets = new Set(["lead_type", "venue", "year", "origin", "resolution", "evidence_level", "issues"]);
const expandedFacets = new Set();

let data = [];
let tax = {};
let matches = [];
let searchable = new Map();
let limit = PAGE_SIZE;
let copyTimer = null;
const linked = new Map();
const aliases = new Map();
const totalDistinct = new Map();

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function anchor(text, href, external = true) {
  const node = el("a", text);
  try {
    const target = new URL(href, document.baseURI);
    if (target.protocol === "https:") {
      node.href = target.href;
      if (external) {
        node.target = "_blank";
        node.rel = "noopener noreferrer";
      }
    }
  } catch {
    // Ignore malformed URLs.
  }
  return node;
}

function localAnchor(text, relPath) {
  const node = el("a", text);
  const target = new URL(relPath, document.baseURI);
  if (target.origin === location.origin && (target.protocol === "http:" || target.protocol === "https:")) {
    node.href = target.href;
  }
  return node;
}

function button(text, fn, cls) {
  const node = el("button", text, cls);
  node.type = "button";
  node.onclick = fn;
  return node;
}

function label(axis, key) {
  return tax[axis]?.[key]?.[en ? 1 : 0] || key;
}

function vals(row, axis) {
  if (axis === "origin") return [...new Set((row.reports || row.relatedLeads || []).map(r => r.source))];
  const value = axis === "feature" ? row.feature_keys : row[axis];
  if (value == null) return [];
  return (Array.isArray(value) ? value : [value]).map(String);
}

function swatch(color) {
  const sq = el("i", "", "swatch");
  sq.style.setProperty("--color", color);
  return sq;
}

function evidenceBadge(row) {
  if (row.reports && row.resolution === "retracted")
    return el("span", t("有撤稿记录", "Retraction recorded"), "badge");
  if (row.reports && row.resolution)
    return el("span", label("resolution", row.resolution), "badge");
  if (row.reports) return el("span", label("lead_type", row.lead_type || "discussion"), "badge");
  const node = el("span", label("evidence_level", row.evidence_level), "badge");
  node.prepend(swatch(colors[row.evidence_level]));
  return node;
}

function updateParam(key, value) {
  if (value) params.set(key, value);
  else params.delete(key);
}

function sync(push = false) {
  const query = params.toString();
  history[push ? "pushState" : "replaceState"](null, "", location.pathname + (query ? "?" + query : ""));
}

function displayLang() {
  document.documentElement.lang = en ? "en" : "zh-Hans";
  document.title = "PaperTrail · " + t(...captions.title);
  document.querySelectorAll("[data-i]").forEach(node => {
    node.textContent = t(...captions[node.dataset.i]);
  });
  document.querySelectorAll("[data-doc]").forEach(node => {
    node.href = repo + node.dataset.doc;
  });
  $("lang").textContent = t("EN", "中文");
  $("participate-link").href = "participate.html?lang=" + t("zh", "en");
  for (const link of document.querySelectorAll("a[data-local]")) {
    const href = new URL(link.href);
    href.searchParams.set("lang", t("zh", "en"));
    link.href = href.href;
  }
  $("query").placeholder = innerWidth < 760
    ? t("搜索论文标题、会议或链接…", "Search title, venue, or link…")
    : t("搜索论文标题、PT 编号、会议、数据集，或粘贴公开链接…", "Search titles, PT IDs, venues, datasets, or paste a public link…");
  $("download").setAttribute("aria-label", t(...captions.download));
  $("copy-link").textContent = t("复制链接", "Copy link");
}

function scopeCounts(rows) {
  const papers = rows.filter(r => r.reports);
  return {
    all: rows.length,
    leads: papers.length,
    checks: papers.filter(priorityCheck).length,
    cases: rows.length - papers.length
  };
}

function drawChart() {
  const counts = scopeCounts(data);
  function stat(scope, unit, label) {
    const item = button("", () => change("scope", scope), "stat-btn");
    const value = el("span");
    value.append(el("strong", formatCount(counts[scope])), t(" " + unit, ""));
    item.append(value, el("span", t(...label)));
    return item;
  }
  $("stat").replaceChildren(
    stat("leads", "篇", captions.scopeLeads),
    stat("checks", "篇", captions.scopeChecks),
    stat("cases", "份", captions.scopeCases)
  );

  $("bar").replaceChildren();
  $("legend").replaceChildren();
  for (const [key, color] of Object.entries(colors)) {
    const n = data.filter(r => r.evidence_level === key).length;
    if (!n) continue;
    const name = label("evidence_level", key);
    const selected = params.get("evidence_level") === key;
    const toggle = () => change("evidence_level", selected ? "" : key);

    const barSeg = button("", toggle);
    barSeg.title = name + " · " + n;
    barSeg.setAttribute("aria-label", barSeg.title);
    barSeg.style.flex = String(n);
    barSeg.style.setProperty("--color", color);
    $("bar").append(barSeg);

    const item = button(name, toggle);
    item.append(el("b", String(n)));
    item.style.setProperty("--color", color);
    item.setAttribute("aria-pressed", String(selected));
    $("legend").append(item);
  }
}

const quickFilters = {
  finding: ["正式不端认定", "Formal misconduct finding", "#be3939"],
  withdrawn: ["已撤稿或撤回", "Retracted or withdrawn", "#d86b21"],
  responded: ["作者已回应，处理结果待确认", "Author responded, outcome pending", "#e3b524"],
  "no-decision": ["尚未查到公开处理结果", "No public decision found", "#fff"],
  resolved: ["已澄清或质疑被推翻", "Clarified or rebutted", "#308055"]
};
const isProgress = () => params.get("view") === "progress";

function progressLink() {
  const next = new URLSearchParams(params);
  next.set("scope", "cases");
  next.delete("lead_type");
  next.set("view", "progress");
  next.delete("case");
  next.delete("section");
  return "?" + next;
}

function renderProgressHeader() {
  const on = isProgress();
  $("progress-link").href = progressLink();
  $("progress-link").setAttribute("aria-current", on ? "page" : "false");
  $("progress-controls").hidden = $("coverage").hidden = !on;
  $("ledger").hidden = on;
  $("catalog-head").hidden = on;
  $("progress-head").hidden = !on;
  const title = t(...captions[on ? "progress" : "title"]);
  document.title = "PaperTrail · " + title;
  $("title").textContent = title;
  $("mission").textContent = on ? t(
    "对照原始质疑、作者回应和处理结果。可选多个状态，符合任一项的档案只计一次。未核查不代表没有处分。",
    "Compare reports, responses and decisions. Each case matching any selected status counts once. Missing records do not rule out sanctions."
  ) : t(...captions.mission);
  if (!on) return;

  const coverage = $("coverage");
  coverage.replaceChildren();
  for (const [key, group] of Object.entries(tax.cohorts)) {
    const selected = params.get("cohort") === key;
    const cases = data.filter(r => r.progress?.cohorts.includes(key));
    const ids = new Set(cases.map(r => r.progress.openreview));
    const missing = group.openreview.filter(id => !ids.has(id));
    const unknown = cases.filter(r => r.resolution === "unconfirmed").length;
    const missingNames = cases.filter(r => !r.authors).length;
    const toggle = button(t(...group.label), () => change("cohort", selected ? "" : key), "cohort-toggle");
    toggle.setAttribute("aria-pressed", String(selected));
    const note = el("div", t(
      `已建档 ${ids.size}/${group.openreview.length} · 处置未核实 ${unknown} · 署名未录 ${missingNames}`,
      `${ids.size}/${group.openreview.length} indexed · ${unknown} dispositions unverified · ${missingNames} bylines missing`
    ));
    note.append(" · ", anchor(t("原报告 ↗", "Report ↗"), group.url));
    coverage.append(toggle, note);
    if (missing.length) {
      const gaps = el("div", t("缺档", "Missing"));
      for (const id of missing) gaps.append(" ", anchor(id, group.url + "#case-" + id));
      coverage.append(gaps);
    }
  }
}

function filterProgress(rows) {
  const group = params.get("cohort");
  if (group) rows = rows.filter(r => r.progress.cohorts.includes(group));
  const selected = new Set((params.get("status") || "").split(",").filter(k => Object.hasOwn(quickFilters, k)));
  let base = rows;
  for (const key of Object.keys(axes)) {
    const val = params.get(key);
    if (val) base = base.filter(r => vals(r, key).includes(val));
  }
  const controls = $("progress-controls");
  controls.replaceChildren();
  for (const [key, [zh, english, color]] of Object.entries(quickFilters)) {
    const count = base.filter(r => r.progress.flags.includes(key)).length;
    const toggle = button(t(zh, english), () => {
      if (selected.has(key)) selected.delete(key);
      else selected.add(key);
      change("status", [...selected].join(","));
    });
    toggle.prepend(swatch(color));
    toggle.append(el("span", String(count), "tab-n"));
    toggle.setAttribute("aria-pressed", String(selected.has(key)));
    controls.append(toggle);
  }
  if (!selected.size) return rows;
  return rows.filter(r => r.progress.flags.some(key => selected.has(key)));
}

function sourceLink(row, id, text) {
  const ref = row.sources.find(s => s.id === id);
  return anchor((text || ref.label) + " ↗", ref.url);
}

function eventText(row, event) {
  if (en && !event.summary_en) {
    if (event.type === "added") return "Report added";
    if (event.type === "disposition") return label("resolution", event.resolution || row.resolution);
    if (event.type === "verification") return "Verification report";
  }
  const parts = [];
  if (event.body) parts.push(event.body);
  if (event.attribution) parts.push(event.attribution === "direct"
    ? t("作者原文", "Direct statement") : t("转述", "Third-party account"));
  parts.push(en && event.summary_en ? event.summary_en : event.summary);
  return parts.join(" · ");
}

function eventLink(row, e) {
  const line = el("span");
  line.append(sourceLink(row, e.source, eventText(row, e)));
  if (e.occurred_on) line.append(t(" · 公开于 ", " · Public on "), el("time", e.occurred_on));
  if (e.reported_on) line.append(t(" · 来源更新于 ", " · Source updated "), el("time", e.reported_on));
  if (e.version && e.version !== "paper") line.append(" · ", sourceLink(row, e.version, t("版本", "Version")));
  for (const id of e.records || []) {
    if (id !== e.source) line.append(" · ", sourceLink(row, id));
  }
  return line;
}

function disposition(row) {
  const event = row.timeline[row.progress.disposition];
  const text = label("resolution", row.resolution);
  return event ? sourceLink(row, event.source, text) : el("span", text);
}

function progressDetails(row) {
  const fields = el("dl", undefined, "dossier-meta progress-detail");
  const events = row.progress.current.map(i => row.timeline[i]);
  const unknown = t("未记录", "Not recorded");
  const authors = row.authors ? bylines.nameLinks(row.authors)
    : anchor(t("未收录署名 · 查看论文", "Not indexed · Paper"), row.paper);
  if (row.authors) authors.append(" · ", sourceLink(row, row.authors_source, t("署名出处", "Byline source")));
  fields.append(
    metaField(row.links.length ? t("首篇论文的公开署名", "Byline of the first paper")
      : t("公开署名", "Published authors"), authors),
    metaField(t("论文版本与疑点", "Paper version and concern"), anchor(t(...row.progress.issue), row.paper)),
    metaField(t("发表状态", "Publication status"), disposition(row)),
    metaField(t("录用依据", "Acceptance record"), anchor(row.venue + " " + row.year, row.acceptance.url))
  );
  for (const [type, zh, english] of [
    ["response", "作者回应", "Author response"], ["decision", "正式决定", "Formal decision"],
    ["sanction", "处分及适用范围", "Sanction and scope"], ["review", "复核结果", "Review of the concern"],
    ["check", "查询记录", "Public records checked"]
  ]) {
    const items = events.filter(e => e.type === type);
    if (!items.length && ["review", "check"].includes(type)) continue;
    const value = el("span");
    if (!items.length) value.textContent = unknown;
    for (const item of items) {
      if (item.checked_on) value.append(item.checked_on + " · ");
      value.append(eventLink(row, item), el("br"));
    }
    fields.append(metaField(t(zh, english), value));
  }
  return fields;
}

function progressRow(r) {
  const p = r.progress;
  const row = el("article", undefined, "progress-row");
  row.dataset.id = r.id;
  const paper = el("div");
  const target = new URLSearchParams(params);
  target.set("case", r.id);
  const title = localAnchor(r.title, "?" + target);
  title.className = "ptitle";
  paper.append(el("span", r.venue + " " + r.year + " · " + r.id, "rec-id"), title);
  const details = progressDetails(r);
  details.id = "detail-" + r.id;
  details.hidden = true;
  const expand = button(t("展开详情", "Show details"), () => {
    details.hidden = !details.hidden;
    expand.setAttribute("aria-expanded", String(!details.hidden));
    expand.textContent = details.hidden ? t("展开详情", "Show details") : t("收起详情", "Hide details");
  }, "text-btn");
  expand.setAttribute("aria-controls", details.id);
  expand.setAttribute("aria-expanded", "false");
  paper.append(expand);
  const issue = el("div");
  issue.append(sourceLink(r, "main", t(...p.issue)), evidenceBadge(r));

  const latest = el("div", undefined, "development");
  for (const key of p.flags) {
    const [zh, english, color] = quickFilters[key];
    const mark = el("span", t(zh, english), "progress-mark");
    mark.prepend(swatch(color));
    latest.append(mark);
  }
  const recent = p.current.map(i => r.timeline[i]).reverse();
  const event = r.timeline[p.latest];
  const summary = recent.filter(e => ["decision", "review", "reversal"].includes(e.type)
    || (e.type === "response" && (p.flags.includes("responded") || e === event))
    || (e === r.timeline[p.search] && p.flags.includes("no-decision"))
    || (e === event && e.type === "verification"));
  for (const e of summary) latest.append(eventLink(r, e));
  for (const sanction of recent.filter(e => e.type === "sanction")) {
    latest.append(sourceLink(r, sanction.source, sanction.body + t(" · 处分公告", " · Sanction notice")));
  }
  latest.append(disposition(r));

  const checked = el("div", undefined, "check-date");
  const check = r.timeline[p.last_check];
  checked.append(el("span", t("最近核查", "Last checked"), "mobile-caption"));
  if (check) {
    const date = sourceLink(r, check.source, check.checked_on);
    date.title = eventText(r, check);
    checked.append(date);
    if (check.result === "unavailable") checked.append(el("span", t("无法核实", "Unable to verify")));
  } else checked.append(t("未核查", "Not checked"));
  const sources = el("div", undefined, "progress-sources");
  target.set("section", "timeline");
  const trace = localAnchor(t("时间线", "Timeline"), "?" + target);
  for (const link of [title, trace]) {
    link.onclick = e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      updateParam("section", link === trace ? "timeline" : "");
      openCase(r);
    };
  }
  sources.append(sourceLink(r, "main", t("原始报告", "Report")), trace,
    anchor(t("补充进展", "Submit an update"), repo + "/issues/new?template=correction.yml&case=" + encodeURIComponent(r.id)));
  row.append(paper, issue, latest, checked, sources, details);
  return row;
}

function priorityCheck(row) {
  return ["reconstruction", "evaluation"].includes(row.reports?.[0]?.focus);
}

function leadScope(scope) {
  return scope === "leads" || scope === "checks";
}

function change(key, value) {
  if (key === "scope") {
    if (value === "cases") params.delete("lead_type");
    params.set("view", "search");
    for (const k of ["cohort", "status"]) params.delete(k);
  }
  if (key === "scope" && leadScope(value)) {
    for (const k of caseFilters) params.delete(k);
  }
  if (caseFilters.includes(key) && value) {
    params.delete("lead_type");
    if (leadScope(params.get("scope"))) params.delete("scope");
  }
  if (key === "lead_type" && value) {
    for (const k of caseFilters) params.delete(k);
  }
  updateParam(key, value);
  sync();
  limit = PAGE_SIZE;
  render();
}

function reset() {
  for (const key of [...Object.keys(axes), "author", "group", "q", "sort", "case", "section", "scope", "cohort", "status"]) params.delete(key);
  if (isProgress()) params.set("scope", "cases");
  else params.set("view", "search");
  sync();
  limit = PAGE_SIZE;
  render();
}

function openCase(row) {
  updateParam("case", row.id);
  sync(true);
  show(row);
}

function renderFacets(scopedRows, scope) {
  const container = $("filters");
  container.replaceChildren();
  const visibleAxes = leadScope(scope) ? commonAxes : Object.keys(axes);
  let caseDividerAdded = false;

  for (const key of visibleAxes) {
    const selected = params.get(key) || "";
    // Skip facets that only ever have <= 1 distinct value unless explicitly selected.
    if (!selected && (totalDistinct.get(key) || 0) <= 1) continue;

    // Disjunctive count: apply all other active filters except this axis.
    let base = scopedRows;
    for (const other of visibleAxes) {
      if (other === key) continue;
      const otherVal = params.get(other);
      if (otherVal) base = base.filter(r => vals(r, other).includes(otherVal));
    }

    const counts = new Map();
    for (const r of base) {
      for (const v of vals(r, key)) counts.set(v, (counts.get(v) || 0) + 1);
    }
    if (selected && !counts.has(selected)) counts.set(selected, 0);
    if (!counts.size) continue;

    if (!caseDividerAdded && caseFilters.includes(key)) {
      caseDividerAdded = true;
      container.append(el("div", t("事件档案维度", "Case file facets"), "facet-group-label"));
    }

    const entries = [...counts].sort((a, b) => {
      if (key === "year") return Number(b[0]) - Number(a[0]);
      if (key === "evidence_level") {
        return Object.keys(colors).indexOf(a[0]) - Object.keys(colors).indexOf(b[0]);
      }
      return b[1] - a[1] || label(key, a[0]).localeCompare(label(key, b[0]));
    });

    const details = el("details", undefined, "facet");
    details.open = openFacets.has(key) || Boolean(selected);
    details.ontoggle = () => {
      if (details.open) openFacets.add(key);
      else openFacets.delete(key);
    };

    const summary = el("summary", t(...axes[key]));
    if (selected) summary.append(el("span", "1", "facet-sum-meta"));
    details.append(summary);

    const list = el("div", undefined, key === "year" ? "facet-list is-grid" : "facet-list");
    const isExpanded = expandedFacets.has(key);
    const maxItems = key === "year" ? 12 : FACET_PREVIEW;
    const shown = isExpanded ? entries : entries.slice(0, maxItems);
    if (selected && !shown.some(([v]) => v === selected)) {
      const activeEntry = entries.find(([v]) => v === selected);
      if (activeEntry) shown.push(activeEntry);
    }

    for (const [val, count] of shown) {
      const isActive = selected === val;
      const text = label(key, val);
      const opt = button("", () => change(key, isActive ? "" : val),
        "facet-opt" + (isActive ? " is-active" : "") + (count === 0 ? " is-zero" : ""));
      opt.title = text;
      opt.setAttribute("aria-pressed", String(isActive));

      const lbl = el("span", undefined, "facet-label");
      if (key === "evidence_level" && colors[val]) lbl.append(swatch(colors[val]));
      lbl.append(el("span", text, "facet-text"));
      opt.append(lbl, el("span", String(count), "facet-n"));
      list.append(opt);
    }

    if (entries.length > maxItems) {
      const remain = entries.length - maxItems;
      const toggleBtn = button(
        isExpanded ? t("收起", "Show fewer") : t("展开其余 " + remain + " 项", "Show " + remain + " more"),
        () => {
          if (isExpanded) expandedFacets.delete(key);
          else expandedFacets.add(key);
          renderFacets(scopedRows, scope);
        },
        "facet-toggle"
      );
      list.append(toggleBtn);
    }

    details.append(list);
    container.append(details);
  }
}

function render() {
  if (isProgress()) params.set("scope", "cases");
  renderProgressHeader();
  const raw = params.get("q") || "";
  $("query").value = raw;
  $("clear-query").hidden = !raw;
  $("slash-hint").hidden = Boolean(raw);
  const qVal = linked.get(raw.trim()) || paperQuery(raw);
  const scope = params.get("scope") || "all";
  const casesOpt = $("sort").querySelector('option[value="cases"]');
  if (casesOpt) casesOpt.hidden = scope !== "all";
  const defaultSort = scope === "all" ? "cases" : "recent";
  const requestedSort = params.get("sort");
  $("sort").value = (!requestedSort || (requestedSort === "cases" && scope !== "all")) ? defaultSort : requestedSort;

  const query = qVal.trim();
  const csQuery = [query, ...params.getAll("author")].filter(Boolean).join(" ");
  $("archive-link").href = "archives.html" + (query ? "?q=" + encodeURIComponent(query) : "");
  $("cs-link").href = "trails.html?collection=cs" + (csQuery ? "&q=" + encodeURIComponent(csQuery) : "");
  const post = query.match(/^https?:\/\/(?:www\.)?(?:twitter\.com|x\.com)\/[^/]+\/status\/(\d+)/i);
  const terms = (post ? post[1] : query).toLocaleLowerCase().split(/\s+/).filter(Boolean);

  const queryRows = bylines.filter(data.filter(r => terms.every(q => searchable.get(r).includes(q))));

  // Scope tab counts reflect current query + common filters so users can switch tabs knowingly.
  let tabBase = queryRows;
  for (const key of commonAxes) {
    const val = params.get(key);
    if (val) tabBase = tabBase.filter(r => vals(r, key).includes(val));
  }
  const counts = scopeCounts(tabBase);
  // A lead category cannot apply to cases and is cleared when switching to them.
  if (params.has("lead_type")) {
    counts.cases = queryRows.filter(row => !row.reports && commonAxes.every(axis =>
      axis === "lead_type" || !params.has(axis) || vals(row, axis).includes(params.get(axis)))).length;
  }
  for (const [key, count] of Object.entries(counts)) {
    $("n-" + key).textContent = formatCount(count);
  }

  document.querySelectorAll("[data-scope]").forEach(b => {
    b.setAttribute("aria-pressed", String(!isProgress() && b.dataset.scope === scope));
  });

  let scopedRows = queryRows;
  if (scope === "leads") scopedRows = scopedRows.filter(r => r.reports);
  if (scope === "checks") scopedRows = scopedRows.filter(priorityCheck);
  if (scope === "cases") scopedRows = scopedRows.filter(r => !r.reports);

  if (isProgress()) scopedRows = filterProgress(scopedRows);

  const active = $("active");
  active.replaceChildren();
  let activeFilterCount = bylines.chips(active);
  if (isProgress()) {
    for (const [key, name] of [["cohort", t("SRI 主报告", "SRI main report")], ["status", t("进展状态", "Progress status")]]) {
      if (!params.has(key)) continue;
      activeFilterCount++;
      active.append(button(name + " ×", () => change(key, ""), "chip"));
    }
  }

  matches = scopedRows;
  for (const key of Object.keys(axes)) {
    const value = params.get(key);
    if (!value) continue;
    activeFilterCount++;
    matches = matches.filter(r => vals(r, key).includes(value));
    active.append(button(t(...axes[key]) + ": " + label(key, value) + " ×", () => change(key, ""), "chip"));
  }

  $("reset").disabled = activeFilterCount === 0 && !qVal && scope === "all";
  $("mobile-n").hidden = activeFilterCount === 0;
  $("mobile-n").textContent = String(activeFilterCount);

  const recent = (a, b) =>
    (Date.parse(b.updated_at) || 0) - (Date.parse(a.updated_at) || 0) ||
    Number(!!a.reports?.[0]?.overview) - Number(!!b.reports?.[0]?.overview) ||
    b.id.localeCompare(a.id);

  const sorters = {
    cases: (a, b) => Number(!!a.reports) - Number(!!b.reports) ||
      Number(priorityCheck(b)) - Number(priorityCheck(a)) || recent(a, b),
    recent,
    newest: (a, b) => (b.year || 0) - (a.year || 0) || Number(!!a.reports) - Number(!!b.reports) || recent(a, b),
    oldest: (a, b) => (a.year || 9999) - (b.year || 9999) || Number(!!a.reports) - Number(!!b.reports) || recent(a, b),
    name: (a, b) => a.title.localeCompare(b.title)
  };
  const order = sorters[$("sort").value] || sorters.cases;
  const exact = query.toLowerCase();
  const named = r => r.id.toLowerCase() === exact || r.title.toLowerCase() === exact
    || Boolean(aliases.get(r.id)?.some(name => name.toLowerCase() === exact));
  const relevance = r => named(r) ? 2 : Number(r.title.toLowerCase().includes(exact));
  matches.sort(query && !requestedSort
    ? (a, b) => relevance(b) - relevance(a) || order(a, b)
    : order);

  const matched = scopeCounts(matches);
  const total = formatCount(matched.all);
  if (scope === "checks") {
    $("count").textContent = t(
      `${total} 篇重点调查线索 · 实验数据或评测存在具体疑点，含已有复核的论文`,
      `${total} priority leads with concerns about measurements or evaluation, including papers with prior checks.`
    );
  } else if (scope === "leads") {
    $("count").textContent = t(
      `${total} 篇论文线索，其中 ${formatCount(matched.checks)} 篇重点调查线索`,
      `${total} paper leads, including ${formatCount(matched.checks)} priority leads`
    );
  } else if (scope === "cases") {
    $("count").textContent = t(
      `${total} 份事件档案`,
      `${total} ${matched.cases === 1 ? "case file" : "case files"}`
    );
  } else if (matched.cases && matched.leads) {
    $("count").textContent = t(
      `${total} 条记录（${formatCount(matched.leads)} 篇论文线索 · ${formatCount(matched.cases)} 份事件档案）`,
      `${total} records (${formatCount(matched.leads)} paper leads · ${formatCount(matched.cases)} case files)`
    );
  } else {
    $("count").textContent = t(
      `${total} 条记录`,
      `${total} ${matches.length === 1 ? "record" : "records"}`
    );
  }

  $("download").disabled = !matches.length;
  // Keep shared facets and scoped searches visible. A simple title lookup can
  // defer the statistics and filter lists until the reader opens them.
  const simple = params.get("view") === "search" && scope === "all" && !activeFilterCount;
  const compact = simple && params.get("advanced") !== "1";
  $("directory").classList.toggle("simple-search", simple);
  $("directory").classList.toggle("compact", compact);
  $("sort").closest("label").hidden = compact && matches.length < 2 && !requestedSort;
  if (simple) $("panel").classList.toggle("open", !compact);
  $("mobile").firstElementChild.textContent = !simple ? t(...captions.filters) :
    compact ? t("高级筛选", "More filters") : t("收起筛选", "Hide filters");
  $("mobile").setAttribute("aria-expanded", String($("panel").classList.contains("open")));
  if (!compact) {
    drawChart();
    renderFacets(scopedRows, scope);
  }
  renderList(queryRows.length);
}

function renderList(queryCount) {
  $("rows").replaceChildren();
  for (const r of matches.slice(0, limit)) {
    if (isProgress()) {
      $("rows").append(progressRow(r));
      continue;
    }
    const row = button("", () => openCase(r), "row");

    const colVenue = el("span", undefined, "col-venue");
    colVenue.append(el("span", [r.venue || "—", r.year || ""].filter(Boolean).join(" "), "venue-line"));
    colVenue.append(
      r.reports
        ? el("span", t(...(priorityCheck(r) ? captions.scopeChecks : captions.scopeLeads)), "rec-id is-lead")
        : el("span", r.id, "rec-id")
    );

    const colMain = el("span", undefined, "col-main");
    colMain.append(el("span", r.title, "ptitle"));
    bylines.summary(r, colMain);

    if (!r.reports && !en && r.finding) {
      colMain.append(el("span", r.finding, "psummary"));
    }

    const meta = el("span", undefined, "metadata");
    if (r.review_issues?.length) {
      meta.append(el("span", t(`${r.review_issues.length} 份社区复核 · 未经审核`, `${r.review_issues.length} community checks · unreviewed`)));
    }
    if (r.reports) {
      const report = r.reports.find(item => item.report_type === r.lead_type) || r.reports[0];
      meta.append(el("span", vals(r, "origin").join(" · ")));
      if (!en && report.topic) meta.append(el("span", report.topic));
      if (r.reports.length > 1) {
        meta.append(el("span", t(`${r.reports.length} 条公开线索`, `${r.reports.length} reports`)));
      }
      colMain.append(meta);
      if (report.report_type === "concern" && report.note && !en) {
        colMain.append(el("span", report.note, "concern-summary"));
      } else if (report.locator) {
        const loc = el("span", report.locator, "plocator");
        loc.title = report.locator;
        colMain.append(loc);
      }
    } else {
      const topic = en ? vals(r, "issues").map(v => label("issues", v)).join(", ") : r.kind;
      if (topic) meta.append(el("span", topic));
      if (r.verifications?.length) {
        meta.append(el("span", t(`${r.verifications.length} 份复核`, `${r.verifications.length} verification${r.verifications.length > 1 ? "s" : ""}`)));
      }
      if (r.relatedLeads?.length) {
        meta.append(el("span", t(`+${r.relatedLeads.length} 条关联线索`, `+${r.relatedLeads.length} linked lead${r.relatedLeads.length > 1 ? "s" : ""}`)));
      }
      colMain.append(meta);
    }

    const colStatus = el("span", undefined, "col-status");
    colStatus.append(evidenceBadge(r));
    if (!r.reports && r.resolution !== "unconfirmed") {
      colStatus.append(el("span", label("resolution", r.resolution), "badge-sub"));
    }

    row.append(colVenue, colMain, colStatus);
    $("rows").append(row);
  }

  const remaining = matches.length - limit;
  $("more").hidden = remaining <= 0;
  if (remaining > 0) {
    $("more").textContent = t(`显示更多（剩余 ${remaining} 条）`, `Show more (${remaining} remaining)`);
  }

  if (!matches.length) {
    const blank = el("div", undefined, "empty");
    blank.append(
      el("p", t("没有符合当前条件的记录。", "No records match the current filters.")),
      button(t(...captions.reset), reset, "text-btn")
    );
    const query = $("query").value.trim();
    if (query && (queryCount || params.has("author") || params.has("group"))) {
      const all = new URLSearchParams({lang: t("zh", "en"), q: query});
      blank.replaceChildren(el("p", t("当前范围内没有匹配记录。", "No matches in this selection.")),
        localAnchor(t("去掉筛选，在全部记录中查找 →", "Search all records without filters →"), "?" + all));
    } else if (query && $("report")) {
      const isURL = /^https:\/\/[^\s]+$/.test(query);
      blank.replaceChildren(
        el("p", t("站内没有匹配记录。还可以查外部调查资料，或提供公开质疑的原帖。",
          "No catalog matches. Search the source archives or share a public concern.")),
        localAnchor(t("用相同关键词查外部资料库 →", "Search the archives for this query →"), $("archive-link").href)
      );
      const label = isURL ? t("预览并提交这个链接", "Preview this link as a lead") : t("提供原帖", "Share a link");
      blank.append(button(label, () => {
        if (isURL) $("report-url").value = query;
        $("submit-lead").click();
      }, "text-btn"));
    }
    $("rows").append(blank);
  }
}

function showPaperInfo(info) {
  const ledger = el("dl", undefined, "dossier-meta paper-info");
  const scholar = el("span", info.scholar || t("本批未查主页可见性。", "Profile visibility not checked."));
  scholar.append(" ", anchor(t("按题名检索 ↗", "Search by title ↗"), info.scholar_url));
  if (info.publication) {
    const term = [t("会议或出版方", "Conference or publisher"), info.as_of].filter(Boolean).join(" · ");
    ledger.append(metaField(term, info.publication));
  }
  if (info.preprint) ledger.append(metaField(t("预印本", "Preprint"), info.preprint));
  ledger.append(metaField("Google Scholar", scholar));
  return ledger;
}

function showReports(body, reports) {
  for (const report of reports) {
    const section = el("section", undefined, "lead-report");
    const heading = label("lead_type", report.report_type || "discussion");
    section.append(el("h3", [heading, report.topic].filter(Boolean).join(" · ")));
    const links = el("div", undefined, "doc-links");
    links.append(anchor(report.source + " ↗", report.url));
    for (const ref of report.links || []) links.append(anchor(ref.label + " ↗", ref.url));
    if (report.overview) links.append(anchor(t("来源说明 ↗", "Methodology ↗"), report.overview));
    if (report.credit) section.append(el("p", t("线索贡献 · ", "Contributed by · ") + report.credit, "locator"));
    if (report.locator) section.append(el("p", report.locator, "locator"));
    if (report.note) section.append(el("p", report.note));
    section.append(links);
    if (report.paper_info) section.append(showPaperInfo(report.paper_info));
    body.append(section);
  }
}

function metaField(term, valueNode) {
  const box = el("div");
  box.append(el("dt", term));
  const dd = el("dd");
  if (typeof valueNode === "string") dd.textContent = valueNode;
  else dd.append(valueNode);
  box.append(dd);
  return box;
}

function show(row) {
  const d = $("details");
  const body = $("body");
  $("number").textContent = [row.id, [row.venue, row.year].filter(Boolean).join(" ")].filter(Boolean).join("  ·  ");
  $("copy-link").textContent = t("复制链接", "Copy link");
  body.replaceChildren();

  const heading = el("h2", row.title);
  heading.id = "paper";
  heading.tabIndex = -1;

  const primary = el("div", undefined, "doc-links");
  const resources = el("details", undefined, "paper-tools");
  resources.append(el("summary", t("论文链接、复核工具与下载", "Paper links, review tools and downloads")), primary);
  const id = linked.get(params.get("case")) === row.id ? params.get("case") : row.id;
  const participate = "participate.html?id=" + encodeURIComponent(id) + (en ? "&lang=en" : "");
  const respond = el("div", undefined, "doc-links respond");
  respond.append(
    localAnchor(t("补充证据", "Add evidence"), participate + "&action=report"),
    localAnchor(t("作者回应", "Author response"), participate + "&action=response"),
    anchor(t("纠错 ↗", "Correct ↗"), repo + "/issues/new?template=correction.yml&case=" + encodeURIComponent(id))
  );
  primary.append(
    localAnchor(t(...captions.trails), "trails.html?start=" + encodeURIComponent(row.id)),
    localAnchor(t("参与讨论", "Discuss"), participate)
  );
  if (row.archive_count) {
    const query = new URLSearchParams({trail: row.id});
    if (row.archive_source) query.set("source", row.archive_source);
    primary.append(localAnchor(t("外部资料", "Archived records") + " · " + row.archive_count, "archives.html?" + query));
  }
  for (const forum of row.sri || []) {
    const suffix = row.sri.length > 1 ? " · " + forum : "";
    primary.append(localAnchor(t("ETH 报告存档", "SRI archive") + suffix, "eth-sri.html#" + forum));
  }
  if (row.review_issues?.length) {
    primary.prepend(localAnchor(t("接着查已有复核", "Continue a review"), participate + "#previous"));
    for (const review of row.review_issues.filter(item => item.bundle)) {
      const path = "checks/" + (review.paperId || row.id) + "/" + String(review.number).padStart(4, "0");
      primary.append(anchor(t("复算过程", "Review files") + " #" + review.number + " ↗", repo + "/tree/main/" + path),
        localAnchor(t("下载复算包", "Download ZIP") + " #" + review.number, path + ".zip"));
    }
  }
  if (row.doi) {
    primary.append(anchor("DOI ↗", "https://doi.org/" + row.doi));
    if (row.doi_unconfirmed)
      primary.append(el("span", t("Crossref 未返回，待核对", "Not returned by Crossref"), "muted"));
    if (row.doi_source !== row.paper)
      primary.append(anchor(t("书目依据 ↗", "Metadata ↗"), row.doi_source));
  } else {
    primary.append(el("span", t("出版 DOI 待补", "Proceedings DOI pending"), "muted"));
  }
  if (row.forum) primary.append(anchor("OpenReview ↗", "https://openreview.net/forum?id=" + row.forum));
  if (row.arxiv) primary.append(anchor("arXiv ↗", "https://arxiv.org/abs/" + row.arxiv));
  if (row.proceedings) primary.append(anchor(t("会议官网 ↗", "Proceedings ↗"), row.proceedings));
  for (const notice of row.notices || [])
    primary.append(anchor(t("监控提示 · ", "Watch alert · ") + notice.source + " · " + notice.label + " ↗", notice.url));
  if (row.reports) {
    if (![row.proceedings, "https://openreview.net/forum?id=" + row.forum, "https://arxiv.org/abs/" + row.arxiv,
          "https://doi.org/" + row.doi].includes(row.paper))
      primary.append(anchor(t("论文与会议记录 ↗", "Paper record ↗"), row.paper));
    body.append(heading, respond);

    const ledger = el("dl", undefined, "dossier-meta");
    ledger.append(
      metaField(t("状态", "Status"), evidenceBadge(row)),
      metaField(t("会议与年份", "Conference"), [row.venue || "—", row.year || ""].filter(Boolean).join(" "))
    );
    body.append(el("p", row.resolution ? t(
      "下方列出会议版处理依据。出版状态本身不能证明具体质疑成立或作者存在不端。",
      "The sources below document a change to the conference publication. It does not by itself establish any allegation or misconduct."
    ) : row.review_issues?.length ? t(
      "已有社区复核报告，尚未经人工审核。请结合原始材料、复算过程及最新回应判断本次检查的适用范围。",
      "Community checks are unreviewed. Consult the primary sources, methods and latest replies to assess their scope."
    ) : t(
      "请对照原始出处和后续回应。收录不代表认定论文有误或作者不端。",
      "Read the sources alongside any replies. Inclusion does not establish error or misconduct."
    ), "lead-notice"));

    showReports(body, [...row.reports].sort((a, b) =>
      Number(b.report_type === row.lead_type) - Number(a.report_type === row.lead_type)));

    body.append(resources, ledger);
    bylines.details(row, body);

    const next = el("div", undefined, "dossier-actions");
    next.append(
      anchor(t("补充公开来源 ↗", "Add a source ↗"), repo + "/issues/new?template=report.yml&note=" + encodeURIComponent(row.title))
    );
    body.append(next);
    if (!d.open) d.showModal();
    d.scrollTop = 0;
    heading.focus({ preventScroll: true });
    return;
  }

  primary.append(
    anchor(t("论文原文 ↗", "Paper ↗"), row.paper),
    anchor(t("录用依据 ↗", "Acceptance ↗"), row.acceptance.url),
    anchor(t("GitHub 档案 ↗", "GitHub record ↗"), repo + "/tree/main/" + row.path),
    localAnchor(t("独立档案页", "Standalone page"), row.path + "/")
  );
  const issue = row.id.match(/-I([1-9][0-9]*)$/);
  if (issue) primary.append(anchor(t("线索", "Issue") + " #" + issue[1] + " ↗", repo + "/issues/" + issue[1]));
  for (const l of row.links) primary.append(anchor(t("关联论文", "Related") + " · " + l.title + " ↗", l.url));
  body.append(heading, respond);

  const ledger = el("dl", undefined, "dossier-meta");
  ledger.append(
    metaField(t("证据状态", "Evidence"), evidenceBadge(row)),
    metaField(t("处理结果", "Outcome"), disposition(row)),
    metaField(t("影响范围", "Impact"), label("impact", row.impact)),
    metaField(t("最近更新", "Updated"), (row.updated_at || "").slice(0, 10))
  );
  if (isProgress()) body.append(progressDetails(row));

  if (en) {
    body.append(el("p", "The original case notes below are written in Chinese. Follow the public sources for underlying evidence.", "hint"));
  }

  body.append(
    el("h3", t("发现了什么", "What was reported") + (row.kind ? " · " + row.kind : "")),
    el("p", row.finding),
    el("h3", t("范围与回应", "Scope and responses")),
    el("p", row.limit),
    resources, ledger
  );
  bylines.details(row, body);
  body.append(el("h3", t("公开证据", "Public evidence")));

  const refs = el("ul");
  const derived = new Set(row.verifications.map(v => v.source));
  for (const s of row.sources) {
    if (derived.has(s.id)) continue;
    const li = el("li");
    li.append(anchor(s.label + " ↗", s.url));
    refs.append(li);
  }
  for (const v of row.verifications) {
    const li = el("li");
    li.append(anchor(t("复核报告", "Verification") + " · " + v.title + " ↗", repo + "/blob/main/" + row.path + "/" + v.report));
    if (v.credit) li.append(" · ", v.credit);
    if (v.recorded_at) li.append(" · ", anchor("#" + Number(v.id) + " ↗", repo + "/issues/" + Number(v.id)));
    refs.append(li);
  }
  body.append(refs, el("h3", t("数据库记录时间线", "Database timeline")));

  const trace = el("ol", undefined, "trace");
  const current = new Set(row.progress.current);
  for (const [i, e] of [...row.timeline.entries()].reverse()) {
    const line = el("li");
    const stamp = t("入库 ", "Recorded ") + e.recorded_at.slice(0, 10)
      + (e.checked_on ? t(" · 核查 ", " · Checked ") + e.checked_on : "");
    line.append(el("time", stamp));
    if (!current.has(i)) line.append(t("已被取代 · ", "Superseded · "));
    line.append(eventLink(row, e));
    trace.append(line);
  }
  body.append(trace);

  if (row.relatedLeads) {
    body.append(el("h3", t("其他公开线索", "Additional public leads")));
    showReports(body, row.relatedLeads);
  }

  body.append(el("h3", t("按同特征检索", "Filter by shared attributes")));
  const related = el("div", undefined, "tag-row");
  for (const k of ["feature", "methods", "issues", "directions"]) {
    for (const v of vals(row, k)) {
      const n = data.filter(r => vals(r, k).includes(v)).length;
      related.append(button(label(k, v) + " · " + n, () => {
        d.close();
        params = new URLSearchParams({ lang: en ? "en" : "zh", [k]: v });
        sync(true);
        limit = PAGE_SIZE;
        render();
        $("search").scrollIntoView({ behavior: "smooth", block: "nearest" });
      }, "chip"));
    }
  }
  body.append(related, el("p", t(...captions.hint), "hint"));

  const contribute = el("div", undefined, "dossier-actions");
  const form = name => repo + "/issues/new?template=" + name + ".yml&case=" + encodeURIComponent(row.id);
  contribute.append(
    anchor(t("提交独立复核 ↗", "Submit verification ↗"), form("verification")),
    anchor(t(...captions.guide) + " ↗", repo + "/blob/main/CONTRIBUTING.md")
  );
  body.append(contribute);

  if (!d.open) d.showModal();
  d.scrollTop = 0;
  heading.focus({ preventScroll: true });
  if (params.get("section") === "timeline") {
    trace.previousElementSibling.scrollIntoView({block: "center"});
  }
}

function fromURL() {
  params = new URLSearchParams(location.search);
  if (params.has("lang")) en = params.get("lang") === "en";
  displayLang();
  render();
  const key = params.get("case");
  const row = key && data.find(r => r.id === (linked.get(key) || key) || r.legacy_id === key);
  if (row) {
    show(row);
  } else {
    if ($("details").open) $("details").close();
    if (key) $("active").append(button(t("未找到编号 · 清除", "Unknown record · clear"), () => change("case", ""), "chip"));
  }
}

async function start() {
  displayLang();
  const view = $("front") && frontView(params, Object.keys(axes));
  setupFront(view);
  if (view) return;
  const [cases, taxonomy, papers] = await Promise.all(["cases", "taxonomy", "leads"].map(async name => {
    const res = await fetch(new URL("data/" + name + ".json", document.baseURI));
    if (!res.ok) throw new Error(String(res.status));
    return res.json();
  }));
  tax = taxonomy;
  data = [...cases];
  for (const row of cases) bylines.add(row, row);
  const byId = new Map(cases.map(r => [r.id, r]));
  for (const p of papers) {
    const row = byId.get(p.case_id);
    bylines.add(row || p, p);
    if (row) {
      linked.set(p.id, row.id);
      (row.relatedLeads ??= []).push(...p.reports);
      if (p.review_issues) (row.review_issues ??= []).push(...p.review_issues.map(r => ({...r, paperId:p.id})));
    } else {
      data.push(p);
    }
  }

  for (const key of Object.keys(axes)) {
    const distinct = new Set();
    for (const r of data) for (const v of vals(r, key)) distinct.add(v);
    totalDistinct.set(key, distinct.size);
  }

  document.querySelectorAll("[data-scope]").forEach(b => {
    b.onclick = () => change("scope", b.dataset.scope === "all" ? "" : b.dataset.scope);
  });

  bylines.init();
  for (const card of document.querySelectorAll("#selections [data-paper], #checks [data-paper]")) {
    const id = linked.get(card.dataset.paper) || card.dataset.paper;
    if (!aliases.has(id)) aliases.set(id, []);
    aliases.get(id).push(card.querySelector(".byline strong").textContent);
  }
  for (const [lead, id] of linked) {
    if (!aliases.has(id)) aliases.set(id, []);
    aliases.get(id).push(lead);
  }
  searchable = new Map(data.map(r => {
    const extra = bylines.searchText(r);
    const terms = Object.keys(axes).flatMap(k => vals(r, k).flatMap(v => tax[k]?.[v] || []));
    if (r.venue === "NeurIPS") terms.push("NIPS");
    if (aliases.has(r.id)) terms.push(...aliases.get(r.id));
    if (r.forum) terms.push("https://openreview.net/forum?id=" + r.forum);
    if (r.arxiv) terms.push("https://arxiv.org/abs/" + r.arxiv);
    if (r.doi) terms.push("https://doi.org/" + r.doi);
    return [r, recordText([r, terms, extra])];
  }));

  $("query").oninput = e => change("q", e.target.value);
  $("clear-query").onclick = () => {
    change("q", "");
    $("query").focus();
  };
  $("sort").onchange = e => {
    const scope = params.get("scope") || "all";
    const def = scope === "all" ? "cases" : "recent";
    change("sort", e.target.value === def ? "" : e.target.value);
  };
  $("search").onsubmit = e => e.preventDefault();
  $("reset").onclick = reset;
  $("more").onclick = () => {
    limit += PAGE_SIZE;
    renderList();
  };
  $("mobile").onclick = () => {
    if ($("directory").classList.contains("simple-search")) {
      updateParam("advanced", $("directory").classList.contains("compact") ? "1" : "");
      sync();
      render();
      return;
    }
    const open = $("panel").classList.toggle("open");
    $("mobile").setAttribute("aria-expanded", String(open));
  };
  $("lang").onclick = () => {
    updateParam("lang", en ? "zh" : "en");
    sync();
    fromURL();
  };
  $("close").onclick = () => $("details").close();
  $("copy-link").onclick = () => {
    navigator.clipboard?.writeText(location.href).then(() => {
      $("copy-link").textContent = t("已复制", "Copied");
      clearTimeout(copyTimer);
      copyTimer = setTimeout(() => {
        $("copy-link").textContent = t("复制链接", "Copy link");
      }, 1600);
    }).catch(() => {});
  };
  $("details").onclose = () => {
    if (!$("details").open && params.has("case")) {
      params.delete("case");
      params.delete("section");
      if (params.has("view") && window.frontView?.(params, Object.keys(axes))) {
        returnToSection(params);
        return;
      }
      sync();
    }
  };
  $("details").onclick = e => {
    const box = $("details").getBoundingClientRect();
    if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) {
      $("details").close();
    }
  };
  $("download").onclick = () => {
    const a = el("a");
    const href = URL.createObjectURL(new Blob([JSON.stringify(matches, null, 2)], { type: "application/json" }));
    a.href = href;
    a.download = "papertrail-" + matches.length + ".json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(href), 1000);
  };
  document.addEventListener("keydown", e => {
    if (e.key === "/" && !$("details").open && !$("report")?.open && !e.metaKey && !e.ctrlKey && !["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) {
      e.preventDefault();
      $("query").focus();
    }
  });
  window.addEventListener("popstate", fromURL);
  fromURL();
}

start().catch(error => {
  console.error(error);
  $("rows").replaceChildren(anchor(t("数据暂不可用，前往 GitHub 目录 ↗", "Data unavailable. Open the GitHub records ↗"), repo + "/tree/main/cases"));
});

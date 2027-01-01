"use strict";
const $ = (id) => document.getElementById(id),
  all = JSON.parse($("records").textContent),
  map = new Map(all.map((r) => [r.id, r]));
// Preserve links to leads that have since been folded into a case.
for (const row of all) for (const alias of row.aliases || []) map.set(alias, row);
// Snapshot before user input or dynamic controls, for fully self-contained downloads.
const pristine = document.documentElement.cloneNode(true);
const path = JSON.parse($("saved").textContent),
  historyStack = [];
const scope = (r) => (r.cs ? "cs" : r.pg ? "report" : "catalog");
const csRows = all.filter((r) => r.cs);
const journalLinks = new Map(csRows.filter((r) => r.main).map((r) => [r.main, r.ref]));
const csFilters = ["csSource", "csField", "csKind", "csVenue"];
const reportRows = all.filter((r) => r.pg);
const categories = {
  all: "全部",
  in: "主目录",
  journal: "期刊",
  withdraw: "撤回投稿",
  reject: "拒稿",
  preprint: "预印本",
};
const labels = {
  in: "主目录已收",
  journal: "期刊",
  withdraw: "撤回投稿",
  reject: "拒稿",
  preprint: "按预印本列出",
  conference: "会议记录",
};
const sources = {
  "metascienceobservatory.org": "Metascience Observatory",
  "blacklight.science": "Blacklight",
  "audit.science": "Audit Science",
  "anomalies.io": "Anomalies",
  "pubpeer.com": "PubPeer",
  "www.sri.inf.ethz.ch": "ETH SRI",
  "fakereview.net": "FakeReview",
  "scienceaudit.ai": "Science Audit",
  "github.com": "复现仓库",
  "doi.org": "相关 DOI",
};
const sourceName = (u) => sources[new URL(u).hostname] || new URL(u).hostname;
const journalName = (r) => r.v.split(" · ")[0];
$("catalog").append(" · " + (all.length - reportRows.length - csRows.length).toLocaleString("en-US"));
$("cs").append(" · " + csRows.length);
$("archive").append(" · " + reportRows.length);
$("excluded").textContent = "未纳入的 " + reportRows.filter((r) => !r.main).length + " 篇";
const clean = (s) => s.normalize("NFKC").toLowerCase().trim().replace(/\s+/g, " ");
const entry = (id) => map.get(id);
const text = (tag, s, cls = "") => {
  const n = document.createElement(tag);
  n.className = cls;
  n.textContent = s;
  return n;
};
const btn = (s, fn, cls = "flat") => {
  const b = text("button", s, cls);
  b.onclick = fn;
  return b;
};
function link(s, url) {
  const a = text("a", s + " ↗");
  if (/^https?:\/\//i.test(url)) a.href = url;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  return a;
}
const serial = (n) => String(n).padStart(2, "0");
let focus,
  mode = "catalog",
  category = "all",
  related = false,
  max = 12;
const params = new URLSearchParams(location.search);
const journals = reportRows.filter((r) => r.cat === "journal");
function options(field, items) {
  const values = new Map();
  for (const v of items) values.set(v, (values.get(v) || 0) + 1);
  for (const [name, count] of [...values].sort(([a], [b]) => a.localeCompare(b, "en"))) {
    $(field).append(new Option(name + " · " + count, name));
  }
}
function matchesSource(r, value) {
  if (!value) return true;
  if (value === "both") return r.src.length === 2;
  const host = value === "observatory" ? "metascienceobservatory.org" : "blacklight.science";
  return r.src.some((u) => new URL(u).hostname === host);
}
for (const option of $("csSource").options)
  option.textContent += " · " + csRows.filter((r) => matchesSource(r, option.value)).length;
options("csField", csRows.map((r) => r.topics[0]));
options("csKind", csRows.map((r) => r.kind));
options("csVenue", csRows.map(journalName));
options("journal", journals.map(journalName));
options(
  "source",
  journals.flatMap((r) => [...new Set(r.src.map(sourceName))]),
);

for (let n = 1; n <= 15; n++) $("group").append(new Option("合作图 " + serial(n), n));
for (const [k, v] of Object.entries(categories)) {
  const n = reportRows.filter((r) => k === "all" || r.cat === k).length;
  const b = btn(
    v + " " + n,
    () => {
      category = k;
      resetSearch();
      render();
    },
    "",
  );
  b.dataset.cat = k;
  $("cats").append(b);
}
const freq = new Map();
for (const r of all) {
  for (const u of r.src) freq.set(u, (freq.get(u) || 0) + 1);
  r.names = r.a.map(clean);
  r.search = clean(
    [r.id, r.t, r.v, ...r.a, ...r.repo, ...r.topics, ...r.src, r.p, r.loc, r.pg,
      r.kind, r.note, r.doi, r.forum, r.arxiv, r.proceedings, ...(r.status || []), ...(r.cs ? r.src.map(sourceName) : [])].join(" "),
  );
}
function overlap(a, b) {
  if (!a || !b || a === b) return [];
  const reasons = [];
  if ((a.main || a.id) === (b.main || b.id)) return ["同一目录记录的两种视图，不能重复计数"];
  const shared = a.a.filter((name, i) =>
    a.pg && b.pg ? b.ident.includes(a.ident[i]) : b.names.includes(a.names[i]),
  );
  if (shared.length)
    reasons.push(
      (a.pg && b.pg ? "报告共同署名" : "相同署名文字") + " · " + [...new Set(shared)].join("、"),
    );
  // Two Blacklight records lead to the full list instead of a paper-specific page.
  const url = a.src.find(
    (x) => x !== "https://blacklight.science/posts/papers-report-rng-data/" &&
      b.src.includes(x) && freq.get(x) <= 10,
  );
  if (url) reasons.push("引用同一出处 · " + url);
  return reasons;
}
function ref(row) {
  const box = text("div", "", "links");
  if (row.cs) {
    box.append(link("论文 DOI", row.p));
    for (const u of [...row.src, ...row.repo]) box.append(link(sourceName(u), u));
    for (const n of row.notices || []) box.append(link(n.label + "出处", n.url));
    if (row.main) {
      const report = entry(row.main);
      box.append(link("报告第 " + report.pg + " 页", report.ref));
    }
    box.append(link("条目", row.ref));
    return box;
  }
  box.append(
    link(row.pg ? "报告第 " + row.pg + " 页" : "站内详情", row.ref),
    link(row.pg ? "报告所链原文" : "论文", row.p),
  );
  if (row.doi && !row.p.startsWith("https://doi.org/")) box.append(link("出版 DOI", "https://doi.org/" + row.doi));
  if (row.forum && !row.p.startsWith("https://openreview.net/"))
    box.append(link("OpenReview", "https://openreview.net/forum?id=" + row.forum));
  if (row.arxiv && !row.p.startsWith("https://arxiv.org/"))
    box.append(link("arXiv", "https://arxiv.org/abs/" + row.arxiv));
  if (row.proceedings && row.proceedings !== row.p) box.append(link("会议官网", row.proceedings));
  if (journalLinks.has(row.id)) box.append(link("期刊条目", journalLinks.get(row.id)));
  if (row.main) box.append(link("主目录", entry(row.main).ref));
  if (row.group)
    box.append(
      link(
        "合作图 " + serial(row.group),
        row.ref.split("#")[0] + "#page=" + (row.group <= 13 ? row.group + 32 : row.group + 31),
      ),
    );
  if (row.pg) {
    for (const url of row.src) box.append(link(sourceName(url), url));
  } else
    for (const [i, url] of row.src.slice(0, 3).entries())
      box.append(link("来源" + (row.src.length > 1 ? " " + (i + 1) : ""), url));
  return box;
}
function surveyLines(r) {
  return [
    [...r.topics, r.loc].filter(Boolean).join(" · "),
    r.status.join(" · "),
    r.note,
  ].filter(Boolean);
}
function appendSurvey(box, r) {
  for (const line of surveyLines(r)) box.append(text("div", line, line === r.note ? "hint note" : "hint"));
}
function meta(r) {
  if (r.cs) return r.kind + " · " + r.v + " · 待核";
  return (r.pg ? "P." + r.pg + " · " + labels[r.cat] + " · " : r.id + " · ") + r.v;
}
function resetSearch() {
  max = 12;
  for (const field of ["q", "group", "journal", "source", ...csFilters]) $(field).value = "";
  related = false;
}
function setMode(next, k = "all") {
  mode = next;
  category = k;
  resetSearch();
  render();
}
function query(q) {
  resetSearch();
  category = "all";
  $("q").value = q;
  render();
  $("find").scrollIntoView();
}
function jump(id) {
  focus = id;
  mode = scope(entry(id));
  category = "all";
  resetSearch();
  related = true;
  render();
  $("find").scrollIntoView();
}
function commit(fn) {
  historyStack.push({ path: structuredClone(path), focus });
  if (historyStack.length > 30) historyStack.shift();
  fn();
  $("copytext").hidden = true;
  $("status").textContent = "改动留在当前页面。保存网页时将包含笔记和所选条目，可发给他人续编。";
}
function add(r) {
  if (r && !path.some((a) => a.id === r.id)) {
    commit(() => path.push({ id: r.id, note: "", from: focus }));
    jump(r.id);
  }
}
function results() {
  const q = clean($("q").value).split(" ").filter(Boolean),
    g = Number($("group").value),
    src = entry(focus);
  const taken = new Set(path.map((a) => a.id)),
    seen = new Set(path.map((a) => entry(a.id).main || a.id)),
    hits = [];
  for (const r of all) {
    if (scope(r) !== mode) continue;
    if (r.cs) {
      if (!matchesSource(r, $("csSource").value)) continue;
      if ($("csField").value && r.topics[0] !== $("csField").value) continue;
      if ($("csKind").value && r.kind !== $("csKind").value) continue;
      if ($("csVenue").value && journalName(r) !== $("csVenue").value) continue;
    }
    if (
      r.pg &&
      ((g && r.group !== g) ||
        (category === "out" ? r.cat === "in" : category !== "all" && category !== r.cat))
    )
      continue;
    if (r.pg && category === "journal") {
      if ($("journal").value && journalName(r) !== $("journal").value) continue;
      if ($("source").value && !r.src.some((u) => sourceName(u) === $("source").value)) continue;
    }
    if (!q.every((t) => r.search.includes(t))) continue;
    const why = overlap(src, r);
    if (related && (!why.length || seen.has(r.main || r.id))) continue;
    hits.push({ r, why });
  }
  if (related)
    hits.sort(
      (a, b) =>
        b.why.length - a.why.length ||
        b.why.join().split("、").length - a.why.join().split("、").length,
    );
  $("next").hidden = !src;
  if (src) $("next").textContent = (related ? "从这篇继续查" : "与这篇对照") + " · " + src.t;
  $("limit").hidden = !src;
  $("limit").textContent = related ? "改为手动查找" : "只看关联候选";
  $("num").textContent =
    (category === "out" ? "未纳入主目录 · " : "") +
    hits.length +
    " 条" +
    (related ? "候选" : "记录");
  const out = $("results");
  out.replaceChildren();
  if (!hits.length)
    out.append(
      text(
        "p",
        related
          ? "当前没有更多匹配。可以切换到手动查找，加入其他对照。"
          : "没有匹配记录。试试缩短关键词或重置筛选。",
      ),
    );
  for (const { r, why } of hits.slice(0, max)) {
    const card = text("article", ""),
      body = text("div", "");
    body.append(text("div", meta(r), "meta"), text("h3", r.t));
    if (!taken.has(r.id) && seen.has(r.main || r.id))
      body.append(text("div", "已选过这篇的另一版本，加入仅作版本对照", "meta note"));
    if (r.cs) appendSurvey(body, r);
    else if (r.pg)
      body.append(text("div", "报告分类（待核） · " + r.topics.join(" / ") + "　" + r.loc, "hint"));
    else if (r.topics.length) body.append(text("div", r.topics.slice(0, 2).join(" · "), "hint"));
    if (why.length) body.append(text("div", why.join(" / "), "reason"));
    if (r.a.length) {
      const field = text("details", "");
      field.append(
        text(
          "summary",
          r.pg
            ? "报告署名索引 · " + r.a.length + " 人（非署名顺序）"
            : "查看署名 · " + r.a.length + " 人",
        ),
      );
      r.a.forEach((n) => field.append(btn(n, () => query(n))));
      body.append(field);
    } else body.append(text("div", "暂无署名，仍可手动对照", "meta note"));
    body.append(ref(r));
    const b = btn(taken.has(r.id) ? "已选" : "＋ 加入", () => add(r), "add");
    b.disabled = taken.has(r.id);
    card.append(body, b);
    out.append(card);
  }
  $("more").hidden = hits.length <= max;
}
function matchText(item) {
  const i = path.findIndex((other) => other.id === item.from);
  if (i < 0) return "";
  return (
    "与第 " +
    (i + 1) +
    " 条对照 · " +
    (overlap(entry(item.from), entry(item.id)).join(" / ") || "手动选取，请在笔记中说明依据")
  );
}
function board() {
  const panel = $("path");
  panel.replaceChildren();
  $("size").textContent = path.length + " 条";
  $("empty").hidden = !!path.length;
  $("share").disabled =
    $("print").disabled =
    $("copy").disabled =
    $("save").disabled =
    $("clear").disabled =
      !path.length;
  $("undo").disabled = !historyStack.length;
  for (const [i, item] of path.entries()) {
    const r = entry(item.id),
      box = text("div", "", "node" + (r.id === focus ? " start" : ""));
    box.append(text("span", i + 1, "num"), text("div", meta(r), "meta"), text("h3", r.t));
    if (r.cs) appendSurvey(box, r);
    if (r.pg) box.append(text("div", "原文位置 · " + r.loc, "hint"));
    if (item.from) box.append(text("div", matchText(item), "reason"));
    if (path.slice(0, i).some((other) => (entry(other.id).main || other.id) === (r.main || r.id)))
      box.append(text("div", "与已选论文对应，请勿重复计数", "meta note"));
    const links = ref(r);
    links.append(
      btn("从这里继续", () => jump(r.id)),
      btn("移除", () => {
        commit(() => {
          path.splice(i, 1);
          for (const it of path) if (it.from === item.id) delete it.from;
        });
        if (item.id === focus) {
          focus = path.at(-1)?.id;
          related = false;
        }
        render();
      }),
    );
    box.append(links);
    const notes = document.createElement("textarea");
    notes.placeholder = "记下待核的问题、出处或反证…";
    notes.rows = 2;
    notes.value = item.note;
    notes.setAttribute("aria-label", "第 " + (i + 1) + " 条笔记");
    const printed = text("p", item.note, "print-note");
    notes.oninput = () => {
      item.note = notes.value;
      printed.textContent = item.note;
      $("copytext").hidden = true;
      $("status").textContent = "笔记已改动，关闭前请重新保存。";
    };
    box.append(notes, printed);
    panel.append(box);
  }
}
function render() {
  for (const [id, active] of [
    ["catalog", mode === "catalog"],
    ["archive", mode === "report"],
    ["cs", mode === "cs"],
    ["excluded", category === "out"],
  ]) {
    $(id).classList.toggle("on", active && id !== "excluded");
    $(id).setAttribute("aria-pressed", String(active));
  }
  for (const b of $("cats").children) {
    b.classList.toggle("on", category === b.dataset.cat);
    b.setAttribute("aria-pressed", String(category === b.dataset.cat));
  }
  $("surveys").hidden = mode !== "cs";
  $("original").hidden = $("examples").hidden = $("excluded").hidden = mode === "cs";
  $("report").hidden = $("group").hidden = mode !== "report";
  $("journals").hidden = mode !== "report" || category !== "journal";
  $("q").placeholder = {
    catalog: "搜论文、署名、仓库或编号",
    report: "搜题名、署名、期刊或页码",
    cs: "搜题名、署名、DOI、期刊或回应",
  }[mode];
  results();
  board();
  mobile();
}
function mobile() {
  const open = $("pad").getBoundingClientRect().top < innerHeight * 0.8;
  $("mobile").textContent = open ? "回到检索 ↑" : "我的线索 · " + path.length + " ↓";
  $("mobile").onclick = () => $(open ? "find" : "pad").scrollIntoView();
}
addEventListener("scroll", mobile, { passive: true });
$("catalog").onclick = () => setMode("catalog");
$("archive").onclick = () => setMode("report");
$("excluded").onclick = () => setMode("report", "out");
$("cs").onclick = $("expandCS").onclick = () => setMode("cs");
for (const id of ["journal", "source", "group", ...csFilters]) {
  $(id).onchange = () => {
    max = 12;
    results();
  };
}
$("q").oninput = () => {
  max = 12;
  related = false;
  results();
};
$("reset").onclick = () => setMode(mode);
$("more").onclick = () => {
  max += 15;
  results();
};
$("limit").onclick = () => {
  related = !related;
  max = 12;
  results();
};
$("ex1").onclick = () => {
  const id = entry("R125").main || "R125";
  path.some((a) => a.id === id) ? jump(id) : add(entry(id));
};
$("ex2").onclick = () => setMode("report", "journal");
$("ex3").onclick = () => {
  const id = "PT-2026-0031";
  path.some((a) => a.id === id) ? jump(id) : add(entry(id));
};
$("clear").onclick = () => {
  commit(() => path.splice(0));
  focus = undefined;
  setMode(mode);
};
$("undo").onclick = () => {
  const old = historyStack.pop();
  path.splice(0, path.length, ...old.path);
  focus = old.focus;
  $("copytext").hidden = true;
  setMode(focus ? scope(entry(focus)) : mode);
};
$("copy").onclick = async () => {
  const lines = [
    "PaperTrail · 访客对照笔记（待核）",
    "署名可能同名，收录和关联均不代表对个人责任的认定。",
  ];
  path.forEach((item, i) => {
    const r = entry(item.id);
    lines.push("", i + 1 + ". " + r.t, meta(r), r.ref, r.p, ...r.src);
    if (r.cs) lines.push(...surveyLines(r), ...r.repo);
    if (r.pg) lines.push("原文位置 · " + r.loc);
    if (item.from) lines.push(matchText(item));
    if (item.note) lines.push("笔记 · " + item.note);
  });
  copyToClipboard(lines.join("\n"), "已复制所选条目、关联依据、原始出处和笔记。");
};
async function copyToClipboard(data, success) {
  $("copytext").hidden = true;
  try {
    await navigator.clipboard.writeText(data);
    $("status").textContent = success;
  } catch {
    $("copytext").hidden = false;
    $("copytext").value = data;
    $("copytext").select();
    $("status").textContent = "浏览器未允许自动复制，请复制下方选中的文本。";
  }
}
// A fragment carries only catalog keys, note text and parent keys. Never render it as markup.
const shareBase = "https://alfredszhao-art.github.io/cs-paper-trail/trails.html";
const maxLength = 16000;
$("share").onclick = () => {
  const payload = path.map((item) => [item.id, item.note, item.from || null]);
  const link = shareBase + "#trail=" + encodeURIComponent(JSON.stringify(payload));
  if (link.length > maxLength) {
    $("status").textContent = "笔记较长，请保存离线网页分享，避免链接被截断。";
    return;
  }
  copyToClipboard(link, "已复制包含笔记的链接。对方可以续编副本。");
};
$("print").onclick = () => window.print();
function restore() {
  if (location.hash.startsWith("#trail=")) {
    try {
      if (location.hash.length > maxLength) throw new Error();
      const items = JSON.parse(decodeURIComponent(location.hash.slice(7)));
      if (!Array.isArray(items) || !items.length) throw new Error();
      const used = new Set();
      const draft = items.map((parts) => {
        if (!Array.isArray(parts) || parts.length !== 3) throw new Error();
        const [key, note, parent] = parts;
        const id = entry(key)?.id, from = parent === null ? null : entry(parent)?.id;
        if (
          !map.has(id) ||
          used.has(id) ||
          typeof note !== "string" ||
          (from !== null && !used.has(from))
        )
          throw new Error();
        used.add(id);
        return { id, note, from };
      });
      path.splice(0, path.length, ...draft);
    } catch {
      $("shared").textContent =
        "无法读取这份线索。链接可能被截断，或其中的记录已变更。请向分享者索取离线网页。";
      $("shared").hidden = false;
      $("find").prepend($("shared"));
    }
  } else if (params.has("start")) {
    const id = entry(params.get("start"))?.id;
    if (entry(id)) path.push({ id, note: "" });
    else $("status").textContent = "未找到这条记录，请用题名重新查找。";
  }
  focus = path.at(-1)?.id;
  if (focus) {
    mode = scope(entry(focus));
    related = true;
    if (location.hash || (location.protocol === "file:" && !params.has("start"))) {
      $("shared").hidden = false;
      if (matchMedia("(max-width:800px)").matches)
        requestAnimationFrame(() => $("pad").scrollIntoView());
    }
  } else if (params.get("collection") === "cs") {
    mode = "cs";
    for (const id of csFilters) {
      const key = id.slice(2).toLowerCase();
      if (params.has(key)) $(id).value = params.get(key);
    }
  } else if (params.has("report")) {
    mode = "report";
    const kind = params.get("report");
    if (kind === "out" || Object.hasOwn(categories, kind)) category = kind;
    if (category === "journal") {
      for (const field of ["journal", "source"])
        if (params.has(field)) $(field).value = params.get(field);
    }
    if (params.has("group")) $("group").value = String(Number(params.get("group")));
  }
  if (!focus && params.has("q")) {
    $("q").value = params.get("q");
    related = false;
  }
}
$("save").onclick = () => {
  pristine.querySelector("#saved").textContent = JSON.stringify(path).replaceAll("<", "\\u003c");
  const url = URL.createObjectURL(
    new Blob(["<!doctype html>\n", pristine.outerHTML], { type: "text/html;charset=utf-8" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "PaperTrail-线索-" + path.length + ".html";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
  $("status").textContent = "已生成包含目录快照和笔记的网页。重新打开下载文件即可续编。";
};
restore();
render();
// Pasting a share link into the same tab can change only the fragment.
window.addEventListener("hashchange", () => {
  if (location.hash.startsWith("#trail=")) {
    commit(() => {
      resetSearch();
      restore();
    });
    render();
  }
});

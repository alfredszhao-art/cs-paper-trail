"use strict";
const $ = id => document.getElementById(id);
const papers = JSON.parse($("records").textContent);
const groups = [...new Set(papers.map(r => r.group).filter(Boolean))].sort();
const selected = new Set();
const norm = name => name.normalize("NFKC").trim().replace(/\s+/g, " ").toLowerCase();
const byline = row => ($("version").checked && row.alternate) || row;
const includes = (list, name) => list.some(a => norm(a) === norm(name));
let group;

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function link(url, label) {
  const node = el("a", label);
  node.href = url;
  node.target = "_blank";
  node.rel = "noopener";
  return node;
}

function nameButton(name, chip = false) {
  const btn = el("button", name + (chip ? " ×" : ""), chip ? "chip" : "");
  const key = norm(name);
  btn.dataset.name = key;
  if (!chip) btn.setAttribute("aria-pressed", String(selected.has(key)));
  btn.onclick = () => {
    if (selected.has(key)) selected.delete(key);
    else selected.add(key);
    render();
    const next = [...$("grid").querySelectorAll("button"), ...$("result").querySelectorAll("button")]
      .find(b => b.dataset.name === key);
    (next || $("q")).focus({preventScroll: true});
  };
  return btn;
}

function mark(row, name) {
  const present = includes(byline(row).authors, name);
  const changed = row.alternate && includes(row.alternate.authors, name) !== includes(row.authors, name);
  const cell = el("td");
  if (present || changed) {
    const btn = el("button", "", present ? "on" : "");
    btn.title = row.title;
    btn.setAttribute("aria-label", name + " · 第 " + row.page + " 页 · " + (present ? "有署名" : "所选版本无署名"));
    btn.append(el("span", "", changed ? "dot different" : "dot"));
    btn.onclick = () => {
      const id = "p" + row.page;
      if (!$(id)) clearFilters();
      history.replaceState(null, "", "#" + id);
      $(id).focus({preventScroll: true});
      $(id).scrollIntoView({block: "start"});
    };
    cell.append(btn);
  } else {
    cell.append(el("span", "", "dim"));
  }
  return cell;
}

function matrix(rows) {
  $("source").href = rows[0].figure;
  $("source").textContent = "原图 " + group + " ↗";
  const variant = rows.find(r => r.alternate);
  $("variant").hidden = !variant;
  if (variant) {
    $("preprint").href = variant.alternate.source;
    $("program").href = variant.source;
  }
  const header = el("tr");
  header.append(el("th", "报告页码"));
  for (const row of rows) {
    const th = el("th", row.page);
    th.title = row.title;
    header.append(th);
  }
  $("cols").replaceChildren(header);
  $("grid").replaceChildren();
  const names = new Map();
  for (const r of rows) {
    for (const a of byline(r).authors) names.set(norm(a), a);
  }
  for (const name of [...names.values()].sort((a, b) => a.localeCompare(b, "en"))) {
    if (rows.filter(r => includes(byline(r).authors, name)).length < 2) continue;
    const tr = el("tr", "", selected.has(norm(name)) ? "picked" : "");
    const th = el("th");
    th.scope = "row";
    th.append(nameButton(name));
    tr.append(th, ...rows.map(r => mark(r, name)));
    $("grid").append(tr);
  }
}

function card(r) {
  const article = el("article");
  article.id = "p" + r.page;
  article.tabIndex = -1;
  const meta = el("div", "", "line meta");
  const label = el("span");
  label.append(el("b", "P. " + r.page), "　" + r.venue);
  const tag = {新增: "新增 · 质疑待核实", 补充: "已有质疑 · 补充来源", 档案: r.id}[r.kind];
  meta.append(label, link("./?lang=zh&case=" + encodeURIComponent(r.id), tag + " ↗"));
  const title = el("h3");
  title.append(link(r.paper, r.title));
  const note = el("p");
  note.append(el("b", r.topic), "　", r.note);
  const refs = el("div", "", "refs");
  refs.append(link(r.url, "报告第 " + r.page + " 页 ↗"), link(r.paper, "论文记录 ↗"));
  refs.append(link("trails.html?start=R" + r.page, "从这篇串联 ↗"));
  const {authors, source} = byline(r);
  if (authors.length && source !== r.paper) refs.append(link(source, "署名出处 ↗"));
  refs.append(link("participate.html?id=" + encodeURIComponent(r.id), "讨论与回应 ↗"));
  const more = el("details");
  const names = el("div", "", "by");
  names.append(...authors.map(a => nameButton(a)));
  const extra = el("div", "", "refs");
  for (const l of r.links) extra.append(link(l.url, l.label));
  const summary = authors.length ? authors.length + " 个署名及相关材料" : "相关材料（暂缺署名表）";
  more.append(el("summary", summary), names, el("p", r.locator, "note"), extra);
  article.append(meta, title, note, refs, more);
  return article;
}

function results() {
  const words = norm($("q").value).split(" ");
  const kind = $("state").value;
  const rows = papers.filter(r => {
    if (group && group !== r.group || kind && kind !== r.kind) return false;
    const {authors} = byline(r);
    if (![...selected].every(a => includes(authors, a))) return false;
    const text = norm([r.title, r.page, r.venue, r.topic, r.locator, r.id, ...authors].join(" "));
    return words.every(word => text.includes(word));
  });
  $("result").replaceChildren(el("strong", rows.length + " 篇"));
  for (const key of selected) {
    const name = papers.flatMap(r => byline(r).authors).find(a => norm(a) === key);
    $("result").append(nameButton(name || key, true));
  }
  $("cards").replaceChildren(...rows.map(card));
  if (!rows.length) $("cards").append(el("p", "没有符合条件的论文。可取消选中的署名或清除筛选。"));
}

function render() {
  for (const b of $("tabs").children) b.setAttribute("aria-pressed", String(b.dataset.g === group));
  $("matrix").hidden = !group;
  $("layout").classList.toggle("all", !group);
  if (group) matrix(papers.filter(r => r.group === group));
  results();
}

function clearFilters() {
  $("q").value = "";
  $("state").value = "";
  selected.clear();
  render();
}

function readGroup() {
  const params = new URLSearchParams(location.search);
  const value = params.get("group");
  group = value === "all" ? "" : groups.includes(value) ? value : groups.includes("06") ? "06" : groups[0] || "";
  $("version").checked = group === "06" && params.get("version") === "v1";
  clearFilters();
  if (location.hash) $(location.hash.slice(1))?.scrollIntoView();
}

for (const id of [...groups, ""]) {
  const tab = el("button", id ? "合作图 " + id : "全部 " + papers.length + " 篇");
  tab.dataset.g = id;
  tab.onclick = () => {
    history.pushState(null, "", "?group=" + (id || "all"));
    readGroup();
  };
  $("tabs").append(tab);
}
$("version").onchange = () => {
  history.replaceState(null, "", "?group=" + group + ($("version").checked ? "&version=v1" : ""));
  render();
};
$("clear").onclick = clearFilters;
$("q").oninput = results;
$("state").onchange = results;
const count = kind => papers.filter(p => p.kind === kind).length;
$("coverage").textContent = "本页收录其中 " + papers.length + " 篇有录用记录的会议论文。新增 " +
  count("新增") + " 篇，为 " + count("补充") + " 篇被质疑的论文和 " + count("档案") + " 份档案补充出处。";
window.addEventListener("popstate", readGroup);
readGroup();

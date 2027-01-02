"use strict";

function normal(value) {
  return String(value || "").normalize("NFKC").toLowerCase();
}

function filterRecords(records, params, sources) {
  const text = normal(params.get("q")).trim();
  const item = text.match(/(?:^|\s)题号\s*(\S+)/);
  const query = text.replace(/(?:^|\s)题号\s*\S+/, " ").split(/\s+/).filter(Boolean);
  const id = params.get("id");
  const trail = params.get("trail");
  const state = params.get("state");
  const source = params.get("source");
  return records.filter(row => {
    if ((source && source !== row.collection) || (id && id !== row.id) ||
        (trail && trail !== row.trail) || (state && state !== row.state)) return false;
    if (item && !normal(row.title).endsWith("题号 " + item[1])) return false;
    if (!query.length) return true;
    const collection = sources.get(row.collection);
    const value = normal([row.id, row.title, row.state, row.detail, row.place, row.locator, row.source, row.paper,
      row.trail, collection.name, collection.credit, ...(row.links || []).flat()].join(" "));
    return query.every(term => value.includes(term));
  });
}

function exportRows(rows, sources) {
  const escape = cell => {
    const value = String(cell ?? "");
    return '"' + (/^\s*[=+@-]/.test(value) ? "'" : "") + value.replaceAll('"', '""') + '"';
  };
  const lines = [["来源", "署名", "编号", "题名或对象", "范围", "状态或分类", "摘要", "定位", "原始出处",
    "论文或对象", "相关链接", "公开备份", "站内记录"]];
  for (const row of rows) {
    const source = sources.get(row.collection);
    lines.push([source.name, source.credit, row.id, row.title, row.place, row.state, row.detail, row.locator,
      row.source, row.paper, (row.links || []).map(pair => pair.join(" ")).join(" | "), source.backup, row.trail]);
  }
  return "\uFEFF" + lines.map(line => line.map(escape).join(",")).join("\r\n") + "\r\n";
}

async function runArchive() {
  const get = id => document.getElementById(id);
  const params = new URL(location.href).searchParams;
  const source = params.get("source") || "";
  const sourcePath = key => "?source=" + encodeURIComponent(key);
  const link = (label, href) => {
    const a = document.createElement("a");
    a.textContent = label;
    a.href = href;
    if (href.startsWith("https://")) {
      a.target = "_blank";
      a.rel = "noopener noreferrer";
    }
    return a;
  };
  function tag(name, content, cls) {
    const elem = document.createElement(name);
    if (content) elem.textContent = content;
    if (cls) elem.className = cls;
    return elem;
  }
  async function request(path) {
    const response = await fetch("data/" + path + ".json");
    if (!response.ok) throw Error("HTTP " + response.status);
    return response.json();
  }
  const search = get("q");
  const select = get("source");
  search.value = params.get("q") || "";
  select.addEventListener("change", () => get("filters").requestSubmit());
  const browsing = source || search.value.trim() || params.has("trail") || params.has("id") || params.has("state");
  if (browsing) {
    get("library").hidden = true;
    get("view").hidden = false;
    get("count").textContent = source ? "正在读取所选资料…" : "正在读取全部索引，首次载入可能稍慢…";
    get("rows").setAttribute("aria-busy", "true");
  }
  const catalog = await request("archives/index");
  const sources = new Map(catalog.collections.map(d => [d.id, d]));
  for (const group of new Set(catalog.collections.map(d => d.group))) {
    const box = tag("optgroup");
    box.label = group;
    for (const entry of catalog.collections.filter(e => e.group === group)) box.append(new Option(entry.name, entry.id));
    select.append(box);
  }
  if (!browsing) return;
  if (source && !sources.has(source)) throw Error("unknown collection");
  select.value = source;
  const summary = get("summary");
  if (source) {
    const entry = sources.get(source);
    document.title = entry.name + " · PaperTrail 资料库";
    summary.append(tag("h2", entry.name), tag("p", entry.scope), tag("p", entry.credit, "locator"));
    const links = tag("div", "", "actions");
    links.append(link("来源 ↗", entry.source));
    if (entry.backup) links.append(link("GitHub 备份 ↗", entry.backup));
    if (entry.download) links.append(link(entry.downloadLabel || "原始数据 ↗", entry.download));
    if (entry.license) links.append(link("许可 ↗", entry.license));
    links.append(link("该组 JSON ↓", "data/archives/" + entry.id + ".json"));
    links.lastElementChild.setAttribute("download", "");
    summary.append(links);
    get("clear").href = sourcePath(source);
  }
  const trail = params.get("trail");
  if (trail) summary.append(link("返回主站记录 " + trail, "./?lang=zh&case=" + encodeURIComponent(trail)));
  const batch = source ? await request("archives/" + source) : (await request("archives")).records;
  const status = get("state");
  const states = new Map();
  for (const r of batch) states.set(r.state, (states.get(r.state) || 0) + 1);
  if (source && states.size > 1) {
    get("status-filter").hidden = false;
    for (const [key, n] of states) status.append(new Option(key + " (" + n + ")", key));
    if (states.has(params.get("state"))) status.value = params.get("state");
    status.addEventListener("change", () => {
      params.delete("id");
      if (status.value) params.set("state", status.value);
      else params.delete("state");
      history.replaceState(null, "", "?" + params);
      filter();
    });
  }
  function card(row) {
    const item = tag("article");
    const meta = tag("div", "", "meta");
    const header = tag("h3", "");
    const href = sourcePath(row.collection) + "&id=" + encodeURIComponent(row.id);
    const group = sources.get(row.collection);
    meta.append(tag("b", row.state), tag("span", row.place));
    if (!source) meta.append(link(group.name, sourcePath(row.collection)));
    header.append(link(row.title, href));
    item.append(meta, header, tag("p", row.detail), tag("p", row.locator, "locator"));
    const links = tag("div", "", "actions");
    links.append(link("原始出处 ↗", row.source));
    if (row.paper && row.paper !== row.source) links.append(link(row.collection === "almanac" ? "评测页 ↗" : "论文 ↗", row.paper));
    for (const [label, url] of row.links || []) links.append(link(label + " ↗", url));
    if (["mo", "blacklight", "connection"].includes(row.collection) && row.paper?.startsWith("https://doi.org/")) {
      links.append(link("查期刊索引", "trails.html?collection=cs&q=" + encodeURIComponent(row.paper.slice(16))));
    }
    if (row.trail) links.append(link("主站记录", "./?lang=zh&case=" + encodeURIComponent(row.trail)));
    links.append(link("固定链接", href));
    item.append(links);
    return item;
  }
  let cursor, result, objectURL;
  function more() {
    const chunk = result.slice(cursor, cursor + 30);
    get("rows").append(...chunk.map(card));
    cursor += chunk.length;
    get("more").hidden = cursor === result.length;
  }
  function filter() {
    result = filterRecords(batch, params, sources);
    cursor = 0;
    get("rows").replaceChildren();
    get("rows").setAttribute("aria-busy", "false");
    get("count").textContent = result.length
      ? result.length.toLocaleString("zh-CN") + " 条结果"
      : "没有匹配结果。可以缩短关键词或清除筛选。";
    get("export").hidden = result.length === 0;
    more();
  }
  get("more").addEventListener("click", more);
  get("export").addEventListener("click", event => {
    if (objectURL) URL.revokeObjectURL(objectURL);
    objectURL = URL.createObjectURL(new Blob([exportRows(result, sources)], {type: "text/csv;charset=utf-8"}));
    event.currentTarget.href = objectURL;
    event.currentTarget.download = "papertrail-" + (source || "archive") + "-" + catalog.date + ".csv";
  });
  filter();
}

if (typeof module !== "undefined" && module.exports) module.exports = {filterRecords, exportRows};
if (typeof document !== "undefined") runArchive().catch(() => {
  document.getElementById("count").textContent = "";
  document.getElementById("rows").setAttribute("aria-busy", "false");
  const error = document.getElementById("error");
  error.hidden = false;
  error.textContent = "资料未能载入，请返回全部来源重试，或直接下载 CSV 和 JSON。";
});

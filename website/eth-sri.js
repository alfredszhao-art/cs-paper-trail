"use strict";
const byId = id => document.getElementById(id);
const form = byId("filters");
const fields = ["q", "kind", "topic", "year", "status"];
const records = [...byId("records").children].map(node => ({
  node,
  text: node.textContent.toLowerCase(),
  topics: node.dataset.topic.split("|"),
  note: !!node.querySelector(".note"),
  states: [...node.querySelectorAll("section")].map(s => s.dataset.status)
}));
function update(writeURL) {
  const [q, kind, topic, year, status] = fields.map(key => byId(key).value.trim());
  const words = q.toLowerCase().split(/\s+/);
  let count = 0, groups = 0;
  for (const r of records) {
    const show = (!kind || (kind === "note" ? r.note : r.node.dataset.kind === kind))
      && (!topic || r.topics.includes(topic)) && (!year || r.node.dataset.year === year)
      && (!status || r.states.includes(status)) && words.every(word => r.text.includes(word));
    r.node.hidden = !show;
    if (show) { count += r.states.length; groups++; }
  }
  byId("total").textContent = count ? `显示 ${groups} 组，含 ${count} 篇投稿` : "没有匹配项，可清除筛选后重试。";
  if (writeURL && location.protocol !== "file:") {
    const url = new URL(location.href);
    url.hash = "";
    for (const k of fields) {
      if (byId(k).value) url.searchParams.set(k, byId(k).value);
      else url.searchParams.delete(k);
    }
    history.replaceState(null, "", url);
  }
}
const query = new URLSearchParams(location.search);
for (const key of fields) byId(key).value = query.get(key) || "";
form.hidden = false;
form.addEventListener("input", () => update(true));
form.addEventListener("submit", e => e.preventDefault());
form.addEventListener("reset", () => queueMicrotask(() => update(true)));
update(false);
const target = byId(location.hash.slice(1));
if (target?.closest("article")) {
  if (target.closest("article").hidden) {
    for (const k of fields) byId(k).value = "";
    update(false);
  }
  target.scrollIntoView();
}

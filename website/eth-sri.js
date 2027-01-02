"use strict";

function countMatches(papers, shared, words, status) {
  return papers.filter(paper => (!status || paper.status === status)
    && words.every(word => shared.includes(word) || paper.text.includes(word))).length;
}

function runArchive() {
  const byId = id => document.getElementById(id);
  const form = byId("filters");
  const fields = ["q", "kind", "topic", "year", "status"];
  const records = [...byId("records").children].map(node => ({
    node,
    topics: node.dataset.topic.split("|"),
    note: !!node.querySelector(".note"),
    shared: [...node.children].filter(child => child.tagName !== "SECTION")
      .map(child => child.textContent).join(" ").toLowerCase(),
    papers: [...node.querySelectorAll("section")].map(section => ({
      status: section.dataset.status, text: section.textContent.toLowerCase()
    }))
  }));

  function update(writeURL) {
    const [q, kind, topic, year, status] = fields.map(key => byId(key).value.trim());
    const words = q.toLowerCase().split(/\s+/);
    let count = 0, groups = 0, others = 0;
    for (const r of records) {
      const eligible = (!kind || (kind === "note" ? r.note : r.node.dataset.kind === kind))
        && (!topic || r.topics.includes(topic)) && (!year || r.node.dataset.year === year);
      const matches = eligible ? countMatches(r.papers, r.shared, words, status) : 0;
      r.node.hidden = !matches;
      if (!matches) continue;
      groups++;
      count += matches;
      others += r.papers.length - matches;
    }
    const total = byId("total");
    if (!count) total.textContent = "没有匹配项，可清除筛选后重试。";
    else if (others) total.textContent = `${groups} 组，${count} 篇匹配，另有 ${others} 篇同组投稿`;
    else total.textContent = `显示 ${groups} 组，含 ${count} 篇投稿`;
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
  form.addEventListener("reset", () => setTimeout(() => update(true), 0));
  update(false);
  const target = byId(location.hash.slice(1));
  if (target?.closest("article")) {
    if (target.closest("article").hidden) {
      for (const k of fields) byId(k).value = "";
      update(false);
    }
    target.scrollIntoView();
  }
}

if (typeof module !== "undefined" && module.exports) module.exports = {countMatches};
if (typeof document !== "undefined") runArchive();

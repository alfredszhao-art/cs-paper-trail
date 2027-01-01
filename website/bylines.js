"use strict";

// Index each byline separately. An event can refer to several distinct papers.
const bylines = (() => {
  const records = new Map();
  const groups = new Map();
  const names = new Map();
  const key = name => name.normalize("NFKC").trim().replace(/\s+/g, " ").toLowerCase();
  const order = new Intl.Collator("en", {sensitivity: "base"});
  let sortedNames, sortedGroups;

  function add(row, paper) {
    const info = paper.reports?.find(r => r.paper_info?.authors)?.paper_info;
    const authors = paper.authors || info?.authors || paper.byline?.authors || [];
    const labs = paper.groups || [];
    if (!authors.length && !labs.length) return;
    const source = paper.sources?.find(s => s.id === paper.authors_source)?.url
      || paper.byline?.source || paper.paper;
    const list = records.get(row) || [];
    const ids = authors.map(key);
    for (let i = 0; i < ids.length; i++) if (!names.has(ids[i])) names.set(ids[i], authors[i]);
    for (const group of labs) groups.set(group.id, group);
    list.push({paper, authors, ids, labs, source, info});
    records.set(row, list);
  }

  function current() {
    const authors = [...new Set(params.getAll("author").map(key).filter(Boolean))];
    const lab = params.get("group");
    return {authors, lab, active: Boolean(authors.length || lab),
      includes: record => authors.every(id => record.ids.includes(id)) &&
        (!lab || record.labs.some(g => g.id === lab))};
  }

  function searchText(row) {
    return (records.get(row) || []).flatMap(r => [
      ...r.authors, ...r.labs.flatMap(g => [g.id, g.name, ...g.aliases])
    ]);
  }

  function update(kind, value) {
    const selected = params.getAll(kind);
    params.delete(kind);
    if (kind === "author") {
      for (const prev of selected) if (key(prev) !== key(value)) params.append(kind, prev);
      if (!selected.some(s => key(s) === key(value))) params.append(kind, value);
    } else if (value && selected[0] !== value) params.set(kind, value);
    limit = PAGE_SIZE;
    sync(true);
    render();
  }

  function options(kind, typed) {
    const q = key(typed);
    if (kind === "group") {
      return sortedGroups.filter(g => [g.id, g.name, ...g.aliases].some(s => key(s).includes(q)))
        .map(g => ({label: g.name, value: g.id}));
    }
    const filter = current();
    if (!filter.active && !q) return [];
    // After a selection, suggest only bylines that can be combined with it.
    const possible = new Set();
    if (filter.active) {
      for (const entries of records.values()) for (const r of entries) {
        if (filter.includes(r)) for (const id of r.ids) possible.add(id);
      }
    }
    const result = sortedNames.filter(id => (!filter.active || possible.has(id)) &&
      !filter.authors.includes(id) && id.includes(q));
    // Keep exact names ahead of substring matches, never rank by report count.
    if (result.includes(q)) result.unshift(...result.splice(result.indexOf(q), 1));
    return result.slice(0, 30).map(id => ({value: names.get(id), label: names.get(id)}));
  }

  function picker(kind) {
    const input = $("by-" + kind);
    const list = $(input.getAttribute("aria-controls"));
    let items = [], index = -1;
    function close() {
      index = -1;
      list.hidden = true;
      input.setAttribute("aria-expanded", "false");
      input.removeAttribute("aria-activedescendant");
    }
    function choose(i) {
      const item = items[i];
      if (!item) return;
      input.value = "";
      close();
      update(kind, item.value);
      input.blur();
    }
    function move(i) {
      if (!items.length) return;
      if (index >= 0) list.children[index].setAttribute("aria-selected", "false");
      index = (i + items.length) % items.length;
      const target = list.children[index];
      input.setAttribute("aria-activedescendant", target.id);
      target.setAttribute("aria-selected", "true");
      target.scrollIntoView({block: "nearest"});
    }
    function suggest() {
      close();
      items = options(kind, input.value);
      list.replaceChildren();
      if (!items.length && !input.value.trim()) return;
      if (!items.length) {
        list.append(el("li", t("没有匹配项，可试其他拼写或移除筛选", "No match. Try another spelling or remove a filter."), "by-empty"));
      }
      items.forEach((item, i) => {
        const li = el("li", item.label);
        li.id = list.id + "-" + i;
        li.setAttribute("role", "option");
        li.setAttribute("aria-selected", "false");
        li.onmousedown = e => e.preventDefault();
        li.onclick = () => choose(i);
        list.append(li);
      });
      list.hidden = false;
      input.setAttribute("aria-expanded", "true");
    }
    input.onfocus = input.oninput = suggest;
    input.onclick = () => { if (list.hidden) suggest(); };
    input.onblur = () => { close(); input.value = ""; };
    input.onkeydown = e => {
      if (e.isComposing) return;
      if (e.key === "Escape") { close(); input.value = ""; return; }
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (list.hidden) suggest();
        move(e.key === "ArrowDown" ? index + 1 : index < 0 ? items.length - 1 : index - 1);
      } else if (e.key === "Enter" && !list.hidden) {
        e.preventDefault();
        if (index >= 0) choose(index);
        else if (items.length === 1 || (items.length && key(items[0].label) === key(input.value))) choose(0);
        else move(0);
      }
    };
  }

  function init() {
    sortedNames = [...names.keys()].sort(order.compare);
    sortedGroups = [...groups.values()].sort((a, b) => order.compare(a.name, b.name));
    picker("author");
    picker("group");
    $("byline-controls").hidden = false;
  }

  function filter(rows) {
    const state = current();
    $("by-author").placeholder = state.authors.length ? t("添加合著者", "Add co-author") : t("输入完整或部分姓名", "Type a name");
    $("by-group").placeholder = t("名称或简称", "Name or alias");
    const note = $("byline-note");
    note.hidden = !state.active;
    if (!state.active) return rows;
    const group = groups.get(state.lab);
    note.replaceChildren();
    if (state.authors.length) note.append(t("按署名匹配，同名可能对应不同人。", "Names may refer to different people. "));
    if (state.lab) {
      if (group) note.append(anchor(group.name + " ↗", group.home), " ");
      note.append(t("只列公开论文目录或项目页的关联，不代表每位作者都属于该组。", "Listed publications and project pages do not establish individual membership. "));
    }
    note.append(t("收录不代表不端认定。", "Inclusion is not a finding of misconduct."));
    return rows.filter(row => records.get(row)?.some(state.includes));
  }

  function chips(container) {
    const state = current();
    for (const id of state.authors) {
      const name = names.get(id) || id;
      container.append(button(t("作者 ", "Author ") + name + " ×", () => update("author", name), "chip"));
    }
    if (state.lab) container.append(button(t("课题组 ", "Group ") + (groups.get(state.lab)?.name || state.lab) +
      " ×", () => update("group", ""), "chip"));
    return state.authors.length + Number(Boolean(state.lab));
  }

  // Links in the dossier intentionally start a new, shareable search.
  function searchLink(kind, value, label) {
    const url = new URLSearchParams({lang: en ? "en" : "zh", [kind]: value});
    const link = localAnchor(label, "?" + url);
    link.title = kind === "author" ? t("查找同名署名", "Search this byline") : t("查找关联论文", "Search related papers");
    link.onclick = e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      $("details").close();
      params = url;
      limit = PAGE_SIZE;
      sync(true);
      render();
      $("search").scrollIntoView({block: "nearest"});
    };
    return link;
  }

  function nameLinks(authors, profiles) {
    const out = el("span", undefined, "by-names");
    authors.forEach((name, i) => {
      if (i) out.append(", ");
      out.append(searchLink("author", name, name));
      const id = profiles?.[name];
      if (id) {
        const profile = anchor(" ↗", "https://scholar.google.com/citations?user=" + encodeURIComponent(id));
        profile.title = name + " · Google Scholar";
        profile.setAttribute("aria-label", profile.title);
        out.append(profile);
      }
    });
    return out;
  }

  function details(row, body) {
    const shown = new Set();
    const entries = records.get(row) || [];
    for (const r of entries) {
      const ledger = el("dl", undefined, "dossier-meta by-detail");
      const signature = JSON.stringify(r.ids);
      const inProgress = isProgress() && r.paper === row && row.authors;
      if (r.authors.length && !inProgress && (!shown.has(signature) || r.info?.profiles)) {
        const authors = nameLinks(r.authors, r.info?.profiles);
        authors.append(" · ", anchor(t("署名出处 ↗", "Byline source ↗"), r.source));
        const first = r.paper === row && row.links?.length;
        ledger.append(metaField(first ? t("首篇论文署名", "First paper’s authors") : t("论文署名", "Authors"), authors));
      }
      shown.add(signature);
      for (const g of r.labs) {
        const entry = el("span");
        const source = g.basis === "project" ? t("项目页", "Project") : t("论文目录", "Publications");
        entry.append(searchLink("group", g.id, g.name), " · ", anchor(source + " ↗", g.source));
        ledger.append(metaField(t("课题组关联", "Research group"), entry));
      }
      if (ledger.childNodes.length) {
        if (r.paper !== row && key(r.paper.title) !== key(row.title)) body.append(el("h3", r.paper.title));
        body.append(ledger);
        if (r.labs.length) body.append(el("p", t("团队关联仅指公开目录或项目页，不推断个人归属或责任。",
          "Project and publication links do not establish individual membership or responsibility."), "hint"));
      }
    }
  }

  function summary(row, parent) {
    const state = current();
    if (!state.active) return;
    const r = records.get(row)?.find(state.includes);
    if (!r) return;
    const lab = r.labs.find(g => g.id === state.lab);
    const pieces = [];
    if (lab) pieces.push(lab.name + " · " + (lab.basis === "project" ? t("项目页", "Project") : t("论文目录", "Publications")));
    const selected = r.authors.filter((_, i) => state.authors.includes(r.ids[i]));
    const others = r.authors.filter((_, i) => !state.authors.includes(r.ids[i]));
    if (selected.length) pieces.push(selected.join(", "));
    if (others.length) pieces.push((selected.length ? t("合著署名 ", "Also credited ") : t("署名 ", "Byline ")) +
      others.slice(0, 3).join(", ") + (others.length > 3 ? " …" : ""));
    parent.append(el("span", pieces.join(" · "), "by-summary"));
  }

  return {add, init, filter, chips, searchText, details, nameLinks, summary};
})();

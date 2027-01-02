"use strict";

// A clean landing page must not swallow old links with a query, facet or case ID.
function frontView(params, facets) {
  const catalog = ["case", "scope", "q", "author", "group", "cohort", "status", "sort", ...facets];
  if (catalog.some(k => params.has(k))) return null;
  // Previously, sharing an expanded selection or topic did not require a view parameter.
  const concerns = params.has("topic") || params.get("more") === "1";
  const updates = params.has("show") || params.has("order");
  const view = params.get("view") || (concerns ? "questions" : updates ? "updates" : "home");
  return ["home", "updates", "checks", "questions"].includes(view) ? view : null;
}

// The catalog stores paper identifiers. Drop version and page suffixes only for
// recognized paper links. Other URLs can identify distinct reports or replies.
function paperQuery(raw) {
  const input = raw.trim();
  const id = input.match(/^(?:arxiv:\s*|https?:\/\/(?:www\.|export\.)?arxiv\.org\/(?:abs|pdf|html)\/)(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?\/?(?:[?#].*)?$/i);
  if (id) return id[1];
  if (!/^https?:\/\//i.test(input)) return input.replace(/[‐‑‒–−]/g, "-");
  try {
    const u = new URL(input);
    const forum = u.searchParams.get("id");
    if (u.hostname === "openreview.net" && /^\/(forum|pdf)\/?$/.test(u.pathname)
        && /^[a-z0-9_-]{6,}$/i.test(forum || "")) return forum;
    if (["dx.doi.org", "doi.org"].includes(u.hostname) && /^\/10\.\d+\//.test(u.pathname))
      return decodeURIComponent(u.pathname.slice(1));
  } catch { /* Incomplete or malformed URL. Keep searching the literal text. */ }
  return input;
}

// Include nested reports, aliases and numeric identifiers, never the JSON field names.
function recordText(record) {
  const values = [];
  function collect(value) {
    if (typeof value === "string" || typeof value === "number") values.push(value);
    else if (value && typeof value === "object") Object.values(value).forEach(collect);
  }
  collect(record);
  return values.join(" ").replace(/[‐‑‒–−]/g, "-").toLocaleLowerCase();
}

function setupFront(view) {
  const home = view === "home";
  $("home-tools").hidden = $("brand-scope").hidden = !home;
  if ($("front")) $("front").hidden = !view;
  $("catalog-nav").hidden = $("directory").hidden = Boolean(view);
  document.body.classList.toggle("is-front", Boolean(view));
  setupReport();
  if (!view) return;
  $("home").hidden = !home;
  const intro = $("front").querySelector(".intro");
  intro.hidden = $("front").querySelector(":scope > .sections").hidden = home;
  if (en) {
    for (const node of $("front").querySelectorAll("[data-en]")) node.textContent = node.dataset.en;
    $("lookup-input").placeholder = "Paper title, DOI or link";
    $("lookup-input").setAttribute("aria-label", $("lookup-input").placeholder);
    $("lookup").elements.lang.value = "en";
  }
  for (const tab of $("front").querySelectorAll("[data-tab]")) {
    const active = tab.dataset.tab === view;
    $(tab.dataset.tab).hidden = !active;
    if (active) {
      tab.setAttribute("aria-current", "page");
      document.title = "PaperTrail · " + (view === "updates" ? $("front").querySelector("h1") : tab).textContent;
    }
  }
  $("lang").onclick = () => {
    const target = new URL(location.href);
    target.searchParams.set("lang", en ? "zh" : "en");
    location.assign(target);
  };
  if (home) {
    document.title = "PaperTrail · " + $("brand-scope").textContent;
    const links = [...$("home").querySelectorAll("[data-feed]")];
    function selectFeed(feed) {
      for (const link of links) {
        const active = link.dataset.feed === feed;
        $("feed-" + link.dataset.feed).hidden = !active;
        if (active) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
    }
    for (const link of links) link.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const feed = link.dataset.feed;
      updateParam("feed", feed === "latest" ? "" : feed);
      sync();
      selectFeed(feed);
    };
    selectFeed(links.find(link => link.dataset.feed === params.get("feed"))?.dataset.feed || "latest");
    intro.classList.add("quick-search");
    $("find-paper").setAttribute("aria-controls", "lookup");
    $("find-paper").setAttribute("aria-expanded", "false");
    $("find-paper").onclick = event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      intro.hidden = !intro.hidden;
      $("find-paper").setAttribute("aria-expanded", String(!intro.hidden));
      if (!intro.hidden) $("lookup-input").focus();
    };
  }
  document.addEventListener("keydown", event => {
    if (home && event.key === "Escape" && !intro.hidden && !$("report").open) {
      $("find-paper").click();
      $("find-paper").focus();
    }
    if (event.key !== "/" || event.metaKey || event.ctrlKey || $("report").open ||
        ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)) return;
    event.preventDefault();
    if (home && intro.hidden) $("find-paper").click();
    else $("lookup-input").focus();
  });

  if (view === "updates") setupOutcomes();
  if (view === "checks" && ["#flame", "#shine"].includes(location.hash)) {
    $(location.hash.slice(1)).scrollIntoView();
  }
  if (view === "questions") {
    const browse = params.has("topic");
    $(browse ? "browse-link" : "featured-link").setAttribute("aria-current", "page");
    $("selections").hidden = browse;
    $("concern-list").hidden = $("advanced-concerns").hidden = !browse;
    if (browse) {
      setupConcerns().catch(() => {
        $("concern-count").textContent = t("列表暂时无法加载，请使用下方的高级检索。",
          "Unable to load the list. Try advanced search below.");
      });
      return;
    }
    const cards = [...$("selections").children];
    const more = $("read-more");
    let limit = params.get("more") === "1" ? cards.length : 3;
    function reveal() {
      cards.forEach((card, i) => { card.hidden = i >= limit; });
      more.hidden = cards.length <= limit;
      for (const link of $("selections").querySelectorAll(".references a[data-local]")) {
        const url = new URL(link.href);
        if (limit > 3) url.searchParams.set("more", "1");
        link.href = url.href;
      }
    }
    more.onclick = () => {
      const first = cards[limit];
      limit = cards.length;
      updateParam("more", "1");
      sync();
      reveal();
      first.querySelector("a").focus({preventScroll: true});
    };
    reveal();
  }
}

function concernPage(items, topic, conf, reply, page) {
  const matches = items.filter(paper => (!conf || paper.venue === conf) &&
    paper.reports.some(r => (topic === "all" || r.group === topic) && (!reply || r.reply)));
  const size = 10;
  const pages = Math.max(1, Math.ceil(matches.length / size));
  const current = Math.min(pages, Math.max(1, Number.isInteger(Number(page)) ? Number(page) : 1));
  const start = (current - 1) * size;
  return {rows: matches.slice(start, start + size), total: matches.length, current, pages};
}

function concernCard(paper, groups) {
  const row = el("article", undefined, "question concern");
  row.dataset.paper = paper.id;
  const header = el("div", undefined, "byline");
  header.append(el("strong", paper.venue + " " + paper.year));
  const topics = new Set(paper.reports.map(r => en || !r.topic ? t(...groups[r.group]) : r.topic));
  header.append(el("span", [...topics].join(" · ")));
  const title = el("h2");
  title.append(anchor(paper.title + " ↗", paper.paper));
  row.append(header, title);
  for (const r of paper.reports) {
    const links = el("div", undefined, "references");
    if (r.sri) {
      const where = t("SRI 检索表标记了", "The SRI index flags ") + r.locator;
      row.append(el("p", where + t("。需结合图注、稿本和更正说明判断。", ". Check the caption, version and corrections.")));
      if (r.note) row.append(el("p", r.note, "follow"));
      links.append(localAnchor(t("SRI 条目和附注 →", "SRI entry and notes →"), "eth-sri.html#" + r.sri));
      links.append(anchor(t("原始数据 ↗", "Source data ↗"), r.url));
    } else {
      const note = el("p", r.note);
      note.lang = "zh-Hans";
      row.append(note);
      links.append(anchor(r.source + " ↗", r.url));
      if (r.reply) links.append(anchor(t("回应原文 ↗", "Reply ↗"), r.reply));
      if (r.page) links.append(anchor(t("论文对应页 ↗", "Cited page ↗"), r.page));
    }
    row.append(links);
  }
  const target = new URLSearchParams(params);
  target.set("view", "questions");
  target.set("case", paper.id);
  row.lastElementChild.append(localAnchor(t("完整记录 →", "Full record →"), "?" + target));
  return row;
}

async function setupConcerns() {
  const response = await fetch(new URL($("concern-list").dataset.src, document.baseURI));
  if (!response.ok) throw new Error(String(response.status));
  const {groups, items} = await response.json();
  const topic = $("concern-topic"), conf = $("concern-conf"), reply = $("concern-reply");
  const reset = $("reset-concerns"), pager = $("concern-pages");
  for (const [key, label] of Object.entries(groups)) topic.add(new Option(t(...label), key));
  for (const venue of [...new Set(items.map(p => p.venue))].sort()) conf.add(new Option(venue, venue));
  topic.setAttribute("aria-label", t("问题类型", "Topic"));
  conf.setAttribute("aria-label", t("会议", "Venue"));
  topic.value = params.get("topic");
  if (!topic.value) topic.value = "all";
  conf.value = params.get("conf") || "";
  if (!conf.value) conf.value = "";
  reply.checked = params.get("reply") === "1";

  function renderPage(page) {
    const {rows, total, current, pages} = concernPage(items, topic.value, conf.value, reply.checked, page);
    updateParam("topic", topic.value);
    updateParam("conf", conf.value);
    updateParam("reply", reply.checked ? "1" : "");
    updateParam("page", current > 1 ? current : "");
    sync();
    reset.hidden = topic.value === "all" && !conf.value && !reply.checked;
    $("concern-count").textContent = total
      ? t(`共 ${total} 篇 · 同一论文的不同质疑合并展示`, `${total} papers · Reports grouped by paper · Notes in Chinese`)
      : t("没有符合条件的论文，试试清除筛选。", "No matches. Try clearing the filters.");
    $("concern-items").replaceChildren(...rows.map(row => concernCard(row, groups)));
    pager.hidden = pages <= 1;
    pager.replaceChildren();
    function pageLink(label, number) {
      const url = new URLSearchParams(params);
      url.set("page", number);
      return localAnchor(label, "?" + url + "#questions");
    }
    if (current > 1) pager.append(pageLink(t("← 上一页", "← Previous"), current - 1));
    pager.append(el("span", current + " / " + pages));
    if (current < pages) pager.append(pageLink(t("下一页 →", "Next →"), current + 1));
  }
  $("concern-filters").onchange = () => renderPage(1);
  reset.onclick = () => {
    topic.value = "all";
    conf.value = "";
    reply.checked = false;
    renderPage(1);
    topic.focus();
  };
  $("concern-filters").hidden = false;
  renderPage(params.get("page"));
}

function setupOutcomes() {
  // Old links used show/order alone. Keep this page when those filters are cleared.
  updateParam("view", "updates");
  const toggle = $("record-toggle");
  toggle.onclick = () => {
    const links = $("record-links");
    links.hidden = !links.hidden;
    toggle.setAttribute("aria-expanded", String(!links.hidden));
  };
  const filters = $("outcome-filters");
  const order = $("outcome-order");
  if (en) filters.setAttribute("aria-label", "Outcomes");
  if (en) order.setAttribute("aria-label", "Sort updates");
  const buttons = [...filters.querySelectorAll("button")];
  const cards = [...$("results-line").children];
  const matches = (card, group) => group === "all" || card.dataset.groups.split(" ").includes(group);
  const date = card => card.querySelector("time")?.dateTime || "";
  const latest = [...cards].sort((a, b) => date(b).localeCompare(date(a)));
  order.value = params.get("order") === "priority" ? "priority" : "latest";
  function sort() {
    $("results-line").replaceChildren(...(order.value === "latest" ? latest : cards));
  }
  function filter(group) {
    for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.show === group));
    for (const card of cards) {
      card.hidden = !matches(card, group);
      const link = card.querySelector(".case-link");
      const url = new URL(link.href);
      if (group === "all") url.searchParams.delete("show");
      else url.searchParams.set("show", group);
      if (order.value === "priority") url.searchParams.set("order", "priority");
      else url.searchParams.delete("order");
      link.href = url.href;
    }
  }
  for (const button of buttons) {
    const group = button.dataset.show;
    button.hidden = !cards.some(card => matches(card, group));
    button.onclick = () => {
      filter(group);
      updateParam("show", group === "all" ? "" : group);
      sync();
    };
  }
  const current = () => buttons.find(b => !b.hidden && b.dataset.show === params.get("show"))?.dataset.show || "all";
  order.onchange = () => {
    updateParam("order", order.value === "priority" ? "priority" : "");
    sync();
    sort();
    filter(current());
  };
  if (order.value === "latest") sort();
  filter(current());
}

function returnToSection(target) {
  const ref = document.referrer && new URL(document.referrer);
  if (history.length > 1 && ref && ref.origin === location.origin && ref.pathname === location.pathname
      && frontView(ref.searchParams, Object.keys(axes)) === target.get("view")) {
    history.back();
  } else {
    // A shared case link has no previous page to restore.
    location.replace("?" + target);
  }
}

// Only match known URLs in the local catalog. A post can concern several papers.
function reportMatches(rows, raw) {
  const query = paperQuery(raw);
  const found = new Map();
  for (const row of rows) {
    if (row.source === raw || paperQuery(row.paper) === query)
      found.set(row.case_id || row.id, row.title);
  }
  return found;
}

function setupReport() {
  const dialog = $("report"), form = $("draft"), input = $("report-url");
  const preview = $("review-draft"), target = $("open-draft");
  const hint = $("report-match");
  let catalog, revision = 0;

  async function checkLink(raw, version) {
    // Sending a new link to a third-party lookup service would disclose the draft.
    catalog ??= fetch(new URL("data/participation.json", document.baseURI))
      .then(response => response.ok ? response.json() : null)
      .catch(() => null);
    const rows = await catalog;
    if (version !== revision || !dialog.open) return;
    if (!rows) {
      catalog = null;
      hint.textContent = t("暂时无法查重，仍可提交。", "Lookup unavailable. You can still submit.");
      return;
    }
    const found = reportMatches(rows, raw);
    hint.replaceChildren();
    if (!found.size) return;
    const [id, title] = found.entries().next().value;
    const query = new URLSearchParams({lang: t("zh", "en")});
    query.set(found.size === 1 ? "case" : "q", found.size === 1 ? id : raw);
    const link = localAnchor(found.size === 1 ? title : t("查看相关记录", "See related records"), "?" + query);
    link.target = "_blank";
    link.rel = "noopener";
    hint.append(t("目录已有相关记录 · ", "Related record in the catalog · "), link);
  }

  function edit() {
    revision++;
    hint.replaceChildren();
    preview.hidden = true;
    form.hidden = false;
    target.removeAttribute("href");
    input.focus();
  }
  $("submit-lead").onclick = e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    dialog.showModal();
    edit();
  };
  $("dismiss").onclick = () => dialog.close();
  dialog.onclose = () => {
    revision++;
    form.reset();
    input.setCustomValidity("");
    target.removeAttribute("href");
    $("preview-text").textContent = "";
  };
  $("edit-draft").onclick = edit;
  input.oninput = () => input.setCustomValidity("");
  form.onsubmit = e => {
    e.preventDefault();
    let link;
    try { link = new URL(input.value); } catch { /* Show the form error below. */ }
    if (!link || link.protocol !== "https:" || link.username || link.password) {
      input.setCustomValidity(t("请填写不含账号密码的公开 HTTPS 链接。", "Use a public HTTPS link without credentials."));
      input.reportValidity();
      return;
    }
    const note = $("report-note").value.trim();
    const identifier = paperQuery(input.value);
    const title = identifier !== input.value ? "[线索] " + identifier : "";
    $("preview-text").textContent = [title, input.value, note].filter(Boolean).join("\n\n");
    const url = new URL($("submit-lead").href);
    url.searchParams.set("link", input.value);
    if (note) url.searchParams.set("note", note);
    if (title) url.searchParams.set("title", title.slice(0, 200));
    target.href = url.href;
    form.hidden = true;
    preview.hidden = false;
    $("edit-draft").focus();
    hint.textContent = t("正在匹配站内记录…", "Checking the catalog…");
    checkLink(input.value, ++revision);
  };
}

if (typeof module !== "undefined") module.exports = {frontView, paperQuery, reportMatches, concernPage, recordText};

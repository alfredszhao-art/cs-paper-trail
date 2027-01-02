"use strict";

// A clean landing page must not swallow old links with a query, facet or case ID.
function frontView(params, facets) {
  const view = params.get("view") || "questions";
  const catalog = ["case", "scope", "q", "author", "group", "cohort", "status", "sort", ...facets];
  if (catalog.some(k => params.has(k))) return null;
  return ["questions", "checks", "updates"].includes(view) ? view : null;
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

function setupFront(view) {
  if ($("front")) $("front").hidden = !view;
  $("catalog-nav").hidden = $("directory").hidden = Boolean(view);
  document.body.classList.toggle("is-front", Boolean(view));
  setupReport();
  if (!view) return;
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
      document.title = "PaperTrail · " + (view === "questions" ? $("front").querySelector("h1") : tab).textContent;
    }
  }
  $("lang").onclick = () => {
    const target = new URL(location.href);
    target.searchParams.set("lang", en ? "zh" : "en");
    location.assign(target);
  };
  document.addEventListener("keydown", event => {
    if (event.key !== "/" || event.metaKey || event.ctrlKey || $("report").open ||
        ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)) return;
    event.preventDefault();
    $("lookup-input").focus();
  });

  if (view === "updates") setupOutcomes();
  if (view === "questions") {
    const cards = [...$("selections").children];
    const more = $("read-more");
    let limit = params.get("more") === "1" ? cards.length : 3;
    function reveal() {
      cards.forEach((card, i) => { card.hidden = i >= limit; });
      more.hidden = cards.length <= limit;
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

function setupOutcomes() {
  const filters = $("outcome-filters");
  if (en) filters.setAttribute("aria-label", "Outcomes");
  const buttons = [...filters.querySelectorAll("button")];
  const cards = [...$("results-line").children];
  const matches = (card, group) => group === "all" || card.dataset.groups.split(" ").includes(group);
  function filter(group) {
    for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.show === group));
    for (const card of cards) {
      card.hidden = !matches(card, group);
      const link = card.querySelector(".case-link");
      const url = new URL(link.href);
      if (group === "all") url.searchParams.delete("show");
      else url.searchParams.set("show", group);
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
  const requested = params.get("show");
  if (buttons.some(b => !b.hidden && b.dataset.show === requested)) filter(requested);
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

if (typeof module !== "undefined") module.exports = {frontView, paperQuery, reportMatches};

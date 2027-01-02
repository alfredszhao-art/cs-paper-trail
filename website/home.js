"use strict";

// A clean landing page must not swallow old links with a query, facet or case ID.
function frontView(params, facets) {
  const view = params.get("view") || "updates";
  const catalog = ["case", "scope", "q", "author", "group", "cohort", "status", "sort", ...facets];
  if (catalog.some(k => params.has(k))) return null;
  return ["home", "work", "updates"].includes(view) ? view : null;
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
    $("lookup-input").placeholder = "Paper title, ID or link";
    $("lookup-input").setAttribute("aria-label", $("lookup-input").placeholder);
    $("lookup").elements.lang.value = "en";
    $("kinds").setAttribute("aria-label", "Check by method");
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
  document.addEventListener("keydown", event => {
    if (event.key !== "/" || event.metaKey || event.ctrlKey || $("report").open ||
        ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)) return;
    event.preventDefault();
    $("lookup-input").focus();
  });

  if (view === "updates") setupOutcomes();
  if (view !== "work") return;
  const cards = [...document.querySelectorAll(".question")];
  const kinds = $("kinds").querySelectorAll("button");
  $("kinds").hidden = !cards.length;
  function filter(kind) {
    for (const item of kinds) item.setAttribute("aria-pressed", String(item.dataset.kind === kind));
    const shown = cards.filter(card => kind === "all" || card.dataset.kind === kind);
    for (const card of cards) {
      card.hidden = !shown.includes(card);
      card.open = card === shown[0];
    }
  }
  for (const item of kinds) {
    const kind = item.dataset.kind;
    item.hidden = kind !== "all" && !cards.some(c => c.dataset.kind === kind);
    item.onclick = () => filter(kind);
  }
  filter("all");
  for (const card of cards) {
    const copy = card.querySelector("[data-task]");
    copy.onclick = () => copyQuestion(card, copy);
  }
}

function setupOutcomes() {
  const filters = $("outcome-filters");
  if (en) filters.setAttribute("aria-label", "Outcomes");
  const buttons = [...filters.querySelectorAll("button")];
  const counts = [...document.querySelectorAll(".result-counts a")];
  const cards = [...$("results-line").querySelectorAll("[data-groups]")];
  const matches = (card, group) => card.dataset.groups.split(" ").includes(group);
  function filter(group) {
    const category = ["retracted", "withdrawn"].includes(group) ? "closed" : group;
    for (const button of buttons) button.setAttribute("aria-pressed", String(button.dataset.show === category));
    for (const count of counts) {
      if (new URL(count.href).searchParams.get("show") === group) count.setAttribute("aria-current", "true");
      else count.removeAttribute("aria-current");
    }
    for (const note of $("outcome-notes").children) note.hidden = note.dataset.note !== group;
    for (const card of cards) {
      card.hidden = !matches(card, group);
      const link = card.querySelector(".case-link");
      const url = new URL(link.href);
      if (group === "closed") url.searchParams.delete("show");
      else url.searchParams.set("show", group);
      link.href = url.href;
    }
  }
  for (const button of buttons) {
    const group = button.dataset.show;
    button.hidden = !cards.some(card => matches(card, group));
    button.onclick = () => {
      filter(group);
      const target = new URL(location.href);
      if (group === "closed") target.searchParams.delete("show");
      else target.searchParams.set("show", group);
      history.replaceState(null, "", target);
    };
  }
  const requested = params.get("show");
  const first = buttons.find(button => !button.hidden);
  if (requested && cards.some(card => matches(card, requested))) filter(requested);
  else if (first) filter(first.dataset.show);
  else $("outcome-notes").hidden = true;
}

async function copyQuestion(card, copy) {
  const row = JSON.parse(copy.dataset.task);
  row.topic = card.querySelector("summary > span:last-child").textContent;
  const task = PaperTrailTasks.task(row, "read", en);
  const extra = [...card.querySelectorAll(".references a")].slice(2).map(link => link.href);
  const brief = [card.querySelector("p").textContent, ...extra, PaperTrailTasks.prompt(task, en)].join("\n");
  const original = copy.textContent;
  try {
    await navigator.clipboard.writeText(brief);
    copy.textContent = t("已复制", "Copied");
    copy.disabled = true;
    setTimeout(() => { copy.textContent = original; copy.disabled = false; }, 1600);
  } catch {
    let field = card.querySelector("textarea");
    if (!field) {
      field = el("textarea");
      field.readOnly = true;
      field.setAttribute("aria-label", t("手动复制核查任务", "Copy task manually"));
      copy.parentNode.after(field);
    }
    field.value = brief;
    field.select();
  }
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

function setupReport() {
  const dialog = $("report"), form = $("draft"), input = $("report-url");
  const preview = $("review-draft"), target = $("open-draft");
  function edit() {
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
    $("preview-text").textContent = [input.value, note].filter(Boolean).join("\n\n");
    const url = new URL($("submit-lead").href);
    url.searchParams.set("link", input.value);
    if (note) url.searchParams.set("note", note);
    target.href = url.href;
    form.hidden = true;
    preview.hidden = false;
    $("edit-draft").focus();
  };
}

if (typeof module !== "undefined") module.exports = {frontView, paperQuery};

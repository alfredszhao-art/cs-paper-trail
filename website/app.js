"use strict";
const repo = "https://github.com/alfredszhao-art/cs-paper-trail";
const $ = id => document.getElementById(id);
const url = new URL(location.href);
let params = url.searchParams;
let en = params.has("lang") ? params.get("lang") === "en" : !navigator.language.startsWith("zh");
const t = (zh, eng) => en ? eng : zh;
const captions = {
  weekly:["周报","Weekly"], sources:["来源","Sources"], standards:["收录标准","Standards"],
  links:["跨论文关联 ↗","Connections ↗"], title:["论文线索与复核","Paper leads and reviews"],
  mission:["先收录公开线索，再整理复核与回应。待核信息不代表事实认定。","Search public reports, checks and responses. Unverified leads are not findings of misconduct."],
  scopeAll:["全部","All"], scopeLeads:["待核论文","Unverified leads"], scopeCases:["事件档案","Case files"],
  distribution:["事件档案的证据分布","Evidence in case files"],
  filters:["筛选","Filters"], reset:["清除全部","Clear all"], download:["导出 JSON","Export JSON"],
  recent:["最近更新","Recently updated"], newest:["会议年份从新到旧","Newest conference"], oldest:["会议年份从旧到新","Oldest conference"],
  name:["论文标题 A–Z","Title A–Z"], more:["显示更多","Show more"], guide:["参与指南","Contribute"],
  hint:["多个条件取交集。共同特征本身不能证明不端。","Filters intersect. Shared features alone do not establish misconduct."],
  lead:["提交线索","Submit a lead"], linked:["查看跨论文关联 ↗","Cross-paper links ↗"], allData:["档案 JSON","Cases JSON"], leadData:["线索 JSON","Leads JSON"], correct:["纠错或回应","Correct or respond"]
};
const axes = {
  venue:["会议","Conference"], year:["会议年份","Conference year"], origin:["线索来源","Lead source"], issues:["问题类型","Issue"],
  methods:["检测方法","Method"], evidence_level:["证据状态","Evidence"], resolution:["处理结果","Outcome"],
  feature:["共同特征","Shared feature"], directions:["研究方向","Field"], impact:["影响范围","Impact"],
  disciplines:["学科","Discipline"]
};
const colors = {report:"#9a7030",replication:"#257567",author:"#739556",action:"#63649b",finding:"#a34937"};
let data, tax, matches, searchable, limit=20;
const linked = new Map();
const caseFilters = Object.keys(axes).filter(key=>!["venue","year","origin"].includes(key));
function el(tag, text, cls) {
  const result = document.createElement(tag);
  if (text !== undefined) result.textContent = text;
  if (cls) result.className = cls;
  return result;
}
function anchor(text, href) {
  const node = el("a", text);
  const target = new URL(href, location.href);
  if (target.protocol === "https:") node.href = target.href;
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
  if(axis==="origin") return [...new Set((row.reports || row.relatedLeads || []).map(r=>r.source))];
  const value = axis === "feature" ? row.feature_keys : row[axis];
  if(value==null) return [];
  return (Array.isArray(value) ? value : [value]).map(String);
}
function evidence(row) {
  if(row.reports) return el("span",t("线索待核","Unverified"),"evidence pending");
  const dot = el("i", "", "dot");
  dot.style.setProperty("--color",colors[row.evidence_level]);
  const node = el("span", label("evidence_level",row.evidence_level),"evidence");
  node.prepend(dot);
  return node;
}
function updateParam(key, value) {
  if (value) params.set(key, value);
  else params.delete(key);
}
function sync(push=false) {
  const query = params.toString();
  history[push ? "pushState" : "replaceState"](null, "", location.pathname + (query ? "?" + query : ""));
}
function displayLang() {
  document.documentElement.lang = en ? "en" : "zh-Hans";
  document.title = "PaperTrail · " + t(...captions.title);
  document.querySelectorAll("[data-i]").forEach(x => {x.textContent=t(...captions[x.dataset.i]);});
  document.querySelectorAll("[data-doc]").forEach(x => {x.href = repo+x.dataset.doc;});
  $("lang").textContent = t("EN","中文");
  $("query").placeholder = innerWidth < 760 ? t("搜论文或贴链接…","Title or link…") :
    t("搜索论文、编号、数据集，或粘贴原帖链接…","Search papers, IDs, datasets, or paste a public link…");
  $("download").setAttribute("aria-label", t(...captions.download));
  $("download").title = t(...captions.download);
}
function buildFilters() {
  const target = $("filters");
  target.replaceChildren();
  for (const [key, names] of Object.entries(axes)) {
    const box = el("div");
    const name = el("label", t(...names));
    name.htmlFor = "f-"+key;
    const select = el("select");
    select.id = name.htmlFor;
    const counts = new Map();
    for (const r of data) for (const v of vals(r,key)) counts.set(v,(counts.get(v)||0)+1);
    const entries = [...counts].sort((a,b) => key==="year" ? Number(b[0])-Number(a[0]) :
      b[1]-a[1] || label(key,a[0]).localeCompare(label(key,b[0])));
    select.add(new Option(t("全部","All"),""));
    for (const [v,count] of entries) select.add(new Option(label(key,v)+" ("+count+")",v));
    select.onchange = () => change(key, select.value);
    box.append(name,select);
    target.append(box);
  }
}
function drawChart() {
  const pending = data.filter(r=>r.reports).length;
  $("stat").replaceChildren(el("b",pending),t(" 篇待核论文"," leads"),el("b",data.length-pending),t(" 份事件档案"," case files"));
  $("bar").replaceChildren();
  $("legend").replaceChildren();
  for (const [key, color] of Object.entries(colors)) {
    const n = data.filter(r=>r.evidence_level===key).length;
    if (!n) continue;
    const name = label("evidence_level",key);
    const selected = params.get("evidence_level")===key;
    const toggle = () => change("evidence_level",selected?"":key);
    const bar = button("",toggle);
    bar.title = name+" · "+n;
    bar.setAttribute("aria-label",bar.title);
    bar.style.flex = n;
    bar.style.setProperty("--color",color);
    $("bar").append(bar);
    const item = button(name,toggle);
    item.append(el("b",n));
    item.style.setProperty("--color",color);
    item.setAttribute("aria-pressed",String(selected));
    $("legend").append(item);
  }
}
function change(key, value) {
  if(key==="scope" && value==="leads") for(const k of caseFilters) params.delete(k);
  if(caseFilters.includes(key) && value && params.get("scope")==="leads") params.delete("scope");
  updateParam(key,value);
  sync();
  limit=20;
  render();
}
function reset() {
  for (const key of [...Object.keys(axes),"q","sort","case","scope"]) params.delete(key);
  sync();
  limit=20;
  render();
}
function openCase(row) {
  updateParam("case",row.id);
  sync(true);
  show(row);
}
function render() {
  $("query").value = params.get("q")||"";
  $("sort").value = params.get("sort")||"recent";
  const query = $("query").value.trim();
  const post = query.match(/^https?:\/\/(?:www\.)?(?:twitter\.com|x\.com)\/[^/]+\/status\/(\d+)/i);
  const terms = (post ? post[1] : query).toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const active = $("active");
  active.replaceChildren();
  matches = data.filter(r => terms.every(q => searchable.get(r).includes(q)));
  for (const key of Object.keys(axes)) {
    const select = $("f-"+key);
    const value = params.get(key);
    select.value = value||"";
    select.classList.toggle("used",!!value);
    if (!value) continue;
    matches = matches.filter(r => vals(r,key).includes(value));
    active.append(button(label(key,value)+"  ×",()=>change(key,""),"chip"));
  }
  const scope=params.get("scope")||"all";
  document.querySelectorAll("[data-scope]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.scope===scope)));
  for(const k of caseFilters) $("f-"+k).parentElement.hidden=scope==="leads";
  if(scope==="leads") matches=matches.filter(r=>r.reports);
  if(scope==="cases") matches=matches.filter(r=>!r.reports);
  const recent = (a,b) => (Date.parse(b.updated_at)||0)-(Date.parse(a.updated_at)||0) ||
    Number(!!a.reports?.[0].overview)-Number(!!b.reports?.[0].overview) || b.id.localeCompare(a.id);
  matches.sort({recent,newest:(a,b)=>b.year-a.year||recent(a,b),
    oldest:(a,b)=>a.year-b.year||recent(a,b),name:(a,b)=>a.title.localeCompare(b.title)}[$("sort").value] || recent);
  $("count").textContent = t(matches.length+" 条记录",matches.length+(matches.length===1?" result":" results"));
  $("download").disabled = !matches.length;
  drawChart();
  renderList();
}
function renderList() {
  $("rows").replaceChildren();
  for (const r of matches.slice(0,limit)) {
    const row = button("",()=>openCase(r),"row");
    const venue = el("span",r.venue||"—","venue");
    venue.append(el("small",r.year||""));
    const text = el("span",undefined,"mainrow");
    const meta = el("span",undefined,"metadata");
    if(r.reports) {
      meta.append(el("span",vals(r,"origin").join(" · ")));
      if(!en && r.reports[0].topic) meta.append(el("span",r.reports[0].topic));
    } else {
      const topic = en ? vals(r,"issues").map(v=>label("issues",v)).join(", ") : r.kind;
      meta.append(el("span",topic),el("span",r.id));
      if (r.resolution!=="unconfirmed") meta.append(el("span",label("resolution",r.resolution)));
    }
    text.append(el("span",r.title,"ptitle"),meta);
    row.append(venue,text,evidence(r),el("span","↗","arrow"));
    $("rows").append(row);
  }
  $("more").hidden = matches.length<=limit;
  if (!matches.length) {
    const blank=el("div",undefined,"empty");
    blank.append(el("p",t("没有符合这些条件的记录。","No results match these filters.")),
                 button(t(...captions.reset),reset,"text"));
    const query=$("query").value.trim();
    if(/^https:\/\/[^\s]+$/.test(query)) {
      const target=repo+"/issues/new?template=report.yml&link="+encodeURIComponent(query);
      blank.append(anchor(t("将这个链接提交到 GitHub ↗","Submit this link on GitHub ↗"),target));
    }
    $("rows").append(blank);
  }
}
function showReports(body, reports) {
  for(const report of reports) {
    const section=el("section",undefined,"lead-report");
    section.append(el("h3",report.topic||t("公开线索","Public lead")));
    const links=el("div",undefined,"actions");
    links.append(anchor(report.source+" ↗",report.url));
    for(const ref of report.links||[]) links.append(anchor(ref.label,ref.url));
    if(report.overview) links.append(anchor(t("来源说明","Methodology"),report.overview));
    section.append(links);
    if(report.locator) section.append(el("p",report.locator,"locator"));
    if(report.note) section.append(el("p",report.note));
    body.append(section);
  }
}
function show(row) {
  const d = $("details"), body = $("body");
  $("number").textContent = row.id+"  /  "+[row.venue,row.year].filter(Boolean).join(" ");
  body.replaceChildren();
  const heading=el("h2",row.title);
  heading.id="paper";
  const primary=el("div",undefined,"actions");
  if(row.reports) {
    primary.append(evidence(row),anchor(t("论文与会议信息","Paper record"),row.paper));
    body.append(heading,primary,el("p",t("待核线索仅供查找出处。尚未核实相关说法，不能据此认定论文有误或作者不端。",
      "These public reports have not been checked by PaperTrail. They establish neither error nor misconduct."),"lead-notice"));
    showReports(body,row.reports);
    const next=el("div",undefined,"actions");
    next.append(anchor(t(...captions.correct),repo+"/issues/new?template=correction.yml&case="+encodeURIComponent(row.title)),
      anchor(t("补充公开来源","Add a source"),repo+"/issues/new?template=report.yml&note="+encodeURIComponent(row.title)));
    body.append(next);
    if(!d.open) d.showModal();
    d.scrollTop=0;
    return;
  }
  primary.append(anchor(t("论文原文","Paper"),row.paper),anchor(t("录用依据","Acceptance"),row.acceptance.url),
    anchor(t("GitHub 档案","GitHub record"),repo+"/tree/main/"+row.path));
  const issue = row.id.match(/-I([1-9][0-9]*)$/);
  if(issue) primary.append(anchor(t("线索","Issue")+" #"+issue[1],repo+"/issues/"+issue[1]));
  for(const l of row.links)primary.append(anchor(t("关联论文","Related paper")+" · "+l.title,l.url));
  body.append(heading,primary);
  const chips=el("div",undefined,"actions");
  for(const k of ["evidence_level","resolution","impact"]) chips.append(el("span",label(k,row[k]),"chip"));
  body.append(chips);
  if (en) body.append(el("p","The original case notes below are in Chinese. Follow the sources for the underlying evidence.","hint"));
  body.append(el("h3",row.kind),el("p",row.finding),el("h3",t("范围与回应","Scope and responses")),el("p",row.limit));
  body.append(el("h3",t("公开证据","Public evidence")));
  const refs = el("ul");
  const derived = new Set(row.verifications.map(v=>v.source));
  for(const s of row.sources) {
    if(derived.has(s.id))continue;
    const li=el("li");
    li.append(anchor(s.label+" ↗",s.url));
    refs.append(li);
  }
  for(const v of row.verifications) {
    const li=el("li");
    li.append(anchor(t("复核报告","Verification")+" · "+v.title,repo+"/blob/main/"+row.path+"/"+v.report));
    if(v.recorded_at) li.append(" · ",anchor("#"+Number(v.id),repo+"/issues/"+Number(v.id)));
    refs.append(li);
  }
  body.append(refs,el("h3",t("数据库记录时间","Database timeline")));
  const trace=el("ol",undefined,"trace");
  for(const e of [...row.timeline].reverse()) {
    const line=el("li");
    const source=row.sources.find(s=>s.id===e.source);
    line.append(el("time",e.recorded_at.slice(0,10)),anchor(e.summary,source.url));
    trace.append(line);
  }
  const contribute = el("div",undefined,"actions");
  const form = name => repo+"/issues/new?template="+name+".yml&case="+encodeURIComponent(row.id);
  contribute.append(anchor(t("独立复核","Verify independently"),form("verification")),
    anchor(t(...captions.correct),form("correction")),
    anchor(t(...captions.guide),repo+"/blob/main/CONTRIBUTING.md"));
  body.append(trace);
  if(row.relatedLeads) {
    body.append(el("h3",t("其他公开线索 · 待核","Additional unverified leads")));
    showReports(body,row.relatedLeads);
  }
  body.append(contribute,el("h3",t("查找相似案例","Explore related cases")));
  const related=el("div",undefined,"actions");
  for(const k of ["feature","methods","issues","directions"]) for(const v of vals(row,k)) {
    const n=data.filter(r=>vals(r,k).includes(v)).length;
    related.append(button(label(k,v)+" · "+n,()=>{
      d.close();
      params=new URLSearchParams({lang:en?"en":"zh",[k]:v});
      sync(true);limit=20;render();
      $("search").scrollIntoView();
    },"chip"));
  }
  body.append(related,el("p",t(...captions.hint),"hint"));
  if (!d.open) d.showModal();
  d.scrollTop=0;
}
function fromURL() {
  params = new URLSearchParams(location.search);
  if (params.has("lang")) en = params.get("lang")==="en";
  displayLang();
  buildFilters();
  render();
  const key=params.get("case");
  const row=key && data.find(r=>r.id===(linked.get(key)||key) || r.legacy_id===key);
  if (row) show(row);
  else {
    if ($("details").open) $("details").close();
    if (key) $("active").append(button(t("未找到编号 · 清除","Unknown case · clear"),()=>change("case",""),"chip"));
  }
}
async function start() {
  displayLang();
  const [cases,taxonomy,papers]=await Promise.all(["cases","taxonomy","leads"].map(async name=>{
    const res=await fetch(new URL("data/"+name+".json",document.baseURI));
    if(!res.ok)throw new Error(String(res.status));
    return res.json();
  }));
  tax=taxonomy;
  data=[...cases];
  const byId=new Map(cases.map(r=>[r.id,r]));
  for(const p of papers) {
    const row=byId.get(p.case_id);
    if(row) {
      linked.set(p.id,row.id);
      (row.relatedLeads??=[]).push(...p.reports);
    } else data.push(p);
  }
  document.querySelectorAll("[data-scope]").forEach(b=>{
    b.onclick=()=>change("scope",b.dataset.scope==="all"?"":b.dataset.scope);
  });
  searchable = new Map(data.map(r=>{
    const terms = Object.keys(axes).flatMap(k=>vals(r,k).flatMap(v=>tax[k]?.[v]||[]));
    if(r.venue==="NeurIPS")terms.push("NIPS");
    return [r,(JSON.stringify(r)+" "+terms.join(" ")).toLocaleLowerCase()];
  }));
  $("query").oninput = e=>change("q",e.target.value);
  $("sort").onchange = e=>change("sort",e.target.value);
  $("search").onsubmit = e=>e.preventDefault();
  $("reset").onclick=reset;
  $("more").onclick=()=>{limit+=20;renderList();};
  $("mobile").onclick=()=>$("mobile").setAttribute("aria-expanded",String($("panel").classList.toggle("open")));
  $("lang").onclick=()=>{updateParam("lang",en?"zh":"en");sync();fromURL();};
  $("close").onclick=()=>$("details").close();
  $("details").onclose=()=>{
    if(!$("details").open&&params.has("case")){params.delete("case");sync();}
  };
  $("details").onclick=e=>{
    const box=$("details").getBoundingClientRect();
    if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)$("details").close();
  };
  $("download").onclick=()=>{
    const a=el("a");
    const href=URL.createObjectURL(new Blob([JSON.stringify(matches,null,2)],{type:"application/json"}));
    a.href=href;a.download="papertrail-"+matches.length+".json";a.click();
    setTimeout(()=>URL.revokeObjectURL(href),1000);
  };
  document.addEventListener("keydown",e=>{
    if(e.key==="/"&&!$("details").open&&!e.metaKey&&!e.ctrlKey&&!["INPUT","SELECT"].includes(e.target.tagName)) {
      e.preventDefault();$("query").focus();
    }
  });
  window.addEventListener("popstate",fromURL);
  fromURL();
}
start().catch(error=>{
  console.error(error);
  $("rows").replaceChildren(anchor(t("数据暂不可用，前往 GitHub 目录","Data unavailable. Open the GitHub records."),repo+"/tree/main/cases"));
});

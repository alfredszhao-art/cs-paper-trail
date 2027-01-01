"""Turn the generated Markdown into browsable Pages files, leaving sources on GitHub."""
import html
import posixpath
import re
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

from .catalog import REPO, ROOT

OUTPUT = ROOT / "_site"
MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")


def page_path(path):
    if path == "INDEX.md":
        return "browse.html"
    if path == "README.md":
        return "catalog.html"
    if path.endswith("/README.md"):
        return posixpath.dirname(path) + "/index.html"
    return path.removesuffix(".md") + ".html"


def destination(path, href, generated):
    target = urlsplit(href)
    if target.scheme or target.netloc or not target.path:
        return href
    directory = posixpath.dirname(path)
    key = posixpath.normpath(posixpath.join(directory, unquote(target.path)))
    if key == ".":
        key = "index.html"
    elif key + "/README.md" in generated:
        key += "/README.md"
    if key in generated:
        name = page_path(key) if key.endswith(".md") else key
        return posixpath.relpath(name, directory or ".") + href[len(target.path):]
    kind = "tree" if target.path.endswith("/") else "blob"
    return f"{REPO}/{kind}/main/{quote(key)}" + href[len(target.path):]


def html_page(path, content, generated):
    tokens = MARKDOWN.parse(content)
    title = "PaperTrail"
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            name = tokens[i + 1].content
            token.attrSet("id", re.sub(r"[^\w-]", "", name.lower().replace(" ", "-")))
            if token.tag == "h1":
                title = name
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", destination(path, child.attrGet("href"), generated))
    body = MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    root = "../" * path.count("/")
    return f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · PaperTrail</title>
<link rel="icon" type="image/svg+xml" href="{root}website/mark.svg">
<link rel="stylesheet" href="{root}website/catalog.css"></head>
<body>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{root}index.html"><img alt="" src="{root}website/mark.svg" width="22" height="22"><span>PaperTrail</span></a>
<nav class="links" aria-label="Primary">
<a href="{root}index.html?view=search">查论文</a>
<a href="{root}browse.html">事件档案</a>
<a href="{root}index.html?view=progress">案件进展</a>
<a href="{root}leads.html">被质疑的论文</a>
<a href="{root}participate.html">参与复核</a>
<a href="{root}index/weekly/">周报</a>
<a href="{root}sources/">来源</a>
<a href="{root}index/links.html">关联</a>
</nav>
<a class="submit-btn" href="{REPO}/issues/new?template=correction.yml">回应与更正</a>
</div></header>
<main class="wrap doc">{body}</main>
<footer class="wrap site-footer"><span class="foot-brand">PaperTrail</span>
<div class="foot-links">
<a href="{root}index.html?view=search">查论文</a>
<a href="{root}index/latest.html">最近更新</a>
<a href="{root}feed.xml">RSS</a>
<a href="{REPO}/blob/main/STANDARDS.md">收录标准</a>
<a href="{REPO}">GitHub ↗</a>
</div></footer>
</body></html>
"""


def publish(rendered):
    # Preserve the skill's YAML front matter and absolute links for standalone readers.
    yield "SKILL.md", (ROOT / ".agents/skills/papertrail-review/SKILL.md").read_text(encoding="utf-8")
    files = dict(rendered)
    for name in ("app.js", "style.css", "bylines.js", "bylines.css", "catalog.css", "mark.svg"):
        path = "website/" + name
        files[path] = (ROOT / path).read_text(encoding="utf-8")
    for path, content in files.items():
        if path.endswith(".md"):
            clean = content.split("\n\n", 1)[1]
            yield page_path(path), html_page(path, clean, files)
            # Raw Markdown links to original files and attachments should also resolve.
            def source_link(match):
                link = match[1]
                resolved = destination(path, link, files)
                return "](" + (resolved if resolved.startswith(REPO + "/") else link) + ")"
            content = re.sub(r"\]\(([^)]+)\)", source_link, content)
        yield path, content

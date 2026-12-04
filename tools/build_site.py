# -*- coding: utf-8 -*-
"""按 网站页面.docx 生成站点页面（模板：左目录 1 份 + 右内容 5 份）。"""
import html
import io
import re
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

DOCX = r"D:\集合\文档\GitHub\兔子站\网站页面.docx"
ROOT = r"D:\集合\文档\GitHub\兔子站"
SITE = "铃仙-live-妖梦"

NAV = [
    ("index.html", "首页", "首页"),
    ("c-tutorial.html", "C 语言教程", "C语言教程"),
    ("music.html", "音乐", "音乐界面"),
    ("about.html", "关于", "关于"),
]

doc = docx.Document(DOCX)


def para_text(p):
    return p.text


def esc(text):
    return html.escape(text, quote=False)


# ---------------------------------------------------------------- 解析 docx
sections = []
current = None

for child in doc.element.body.iterchildren():
    tag = child.tag.split("}")[-1]
    if tag == "p":
        p = Paragraph(child, doc)
        style = p.style.name
        text = p.text
        if style == "Heading 1":
            current = {"name": text.strip(), "template": "", "blocks": []}
            sections.append(current)
            continue
        if current is None:
            continue
        if not text.strip():
            continue
        if text.strip().startswith("Template ="):
            current["template"] = text.split("=", 1)[1].strip()
            continue
        if style == "Heading 2":
            current["blocks"].append(("h2", text.strip()))
        elif style == "Heading 3":
            current["blocks"].append(("h3", text.strip()))
        elif style == "Heading 4":
            current["blocks"].append(("h4", text.strip()))
        elif style == "List Paragraph":
            current["blocks"].append(("li", text.strip()))
        else:
            current["blocks"].append(("p", text))
    elif tag == "tbl":
        if current is None:
            continue
        table = Table(child, doc)
        rows = [[cell.text for cell in row.cells] for row in table.rows]
        if len(rows) == 1 and len(rows[0]) == 1:
            current["blocks"].append(("code", rows[0][0]))
        else:
            current["blocks"].append(("table", rows))

by_template = {}
for sec in sections:
    by_template[sec["template"] or sec["name"]] = sec


# ---------------------------------------------------------------- 渲染正文
DOMAIN_RE = re.compile(
    r"(?<![\w./-])((?:https?://)?(?:www\.)?(?:[a-zA-Z0-9-]+\.)+(?:com|cn|org|net|io|dev)"
    r"(?:/[^\s<\"，。；、）]*)?)(?![\w/])"
)


def autolink(text):
    """把正文里的网址变成按钮样式，word 里手写的链接也能点。"""

    def repl(match):
        url = match.group(1)
        href = url if url.startswith("http") else "https://" + url
        return (
            '<a class="link-btn" href="%s" target="_blank" rel="noopener noreferrer">%s</a>'
            % (href, url)
        )

    return DOMAIN_RE.sub(repl, text)


def render_blocks(blocks):
    out = []
    chapter = 0
    sub = 0
    i = 0
    while i < len(blocks):
        kind, value = blocks[i]

        if kind == "h2":
            out.append('<h1 class="page-heading">%s</h1>' % esc(value))
        elif kind == "h3":
            chapter += 1
            sub = 0
            out.append('</section>' if chapter > 1 else "")
            out.append('<section class="chapter" id="s%02d">' % chapter)
            out.append(
                '<h2 class="chapter-title"><span class="chapter-no">%02d</span>%s</h2>'
                % (chapter, esc(value))
            )
        elif kind == "h4":
            sub += 1
            out.append(
                '<h3 class="sub-title" id="s%02d-%d">%s</h3>' % (chapter, sub, esc(value))
            )
        elif kind == "p":
            if (
                value.strip() in ("注意：", "注意:")
                and i + 1 < len(blocks)
                and blocks[i + 1][0] == "li"
            ):
                i += 1
                items = []
                while i < len(blocks) and blocks[i][0] == "li":
                    items.append("<li>%s</li>" % autolink(esc(blocks[i][1])))
                    i += 1
                out.append(
                    '<div class="note-box"><p class="note-title">注意</p>'
                    "<ol>%s</ol></div>" % "".join(items)
                )
                continue
            body = autolink(esc(value).replace("\n", "<br>"))
            out.append("<p>%s</p>" % body)
        elif kind == "li":
            items = []
            while i < len(blocks) and blocks[i][0] == "li":
                items.append("<li>%s</li>" % autolink(esc(blocks[i][1])))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue
        elif kind == "code":
            code = esc(value.strip("\n"))
            out.append(
                '<div class="code-block"><div class="code-bar">'
                '<span class="code-file">代码</span>'
                '<button class="copy-code" type="button"><span class="copy-label">复制</span></button>'
                "</div><pre><code>%s</code></pre></div>" % code
            )
        elif kind == "table":
            head = value[0]
            body = value[1:]
            th = "".join("<th>%s</th>" % esc(c) for c in head)
            trs = "".join(
                "<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in row) for row in body
            )
            out.append(
                '<div class="table-wrap"><table class="kv-table"><thead><tr>%s</tr></thead>'
                "<tbody>%s</tbody></table></div>" % (th, trs)
            )
        i += 1

    if chapter:
        out.append("</section>")
    return "\n".join(x for x in out if x)


def build_chapters(blocks):
    """返回 [(no, title, [(sub_no, sub_title), ...])]，用于目录树。"""
    chapters = []
    for kind, value in blocks:
        if kind == "h3":
            chapters.append([value, []])
        elif kind == "h4" and chapters:
            chapters[-1][1].append(value)
    return chapters


def render_tree(chapters, prefix=""):
    if not chapters:
        return ""
    lis = []
    for index, (title, subs) in enumerate(chapters, start=1):
        link = (
            '<a class="tree-link" href="%s#s%02d"><span class="tree-no">%02d</span>'
            '<span class="tree-label">%s</span></a>' % (prefix, index, index, esc(title))
        )
        if subs:
            items = "".join(
                '<li><a href="%s#s%02d-%d">%s</a></li>' % (prefix, index, n, esc(s))
                for n, s in enumerate(subs, start=1)
            )
            link += (
                '<details class="tree-sub"><summary>%d 个小节</summary><ul>%s</ul></details>'
                % (len(subs), items)
            )
        lis.append("<li>%s</li>" % link)
    return (
        '<details class="tree-group" open><summary class="tree-root">本页目录</summary>'
        '<ul class="tree-list">%s</ul></details>' % "".join(lis)
    )


def render_site_tree(active):
    lis = []
    for href, label, _ in NAV:
        cls = "tree-link is-current" if href == active else "tree-link"
        lis.append('<li><a class="%s" href="%s">%s</a></li>' % (cls, href, esc(label)))
    lis.append(
        '<li><a class="%s" href="music-principle.html">%s</a></li>'
        % ("tree-link is-current" if active == "music-principle.html" else "tree-link",
           "音乐播放器原理")
    )
    return (
        '<details class="tree-group" open><summary class="tree-root">站点</summary>'
        '<ul class="tree-list">%s</ul></details>' % "".join(lis)
    )


def render_page(title, template, active, body, tree_html):
    navs = []
    for href, label, tpl in NAV:
        cls = " is-active" if href == active else ""
        cur = ' aria-current="page"' if href == active else ""
        navs.append('<a class="nav%s" href="%s"%s>%s</a>' % (cls, href, cur, esc(label)))

    return """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="%s：%s">
<title>%s – %s</title>
<link rel="icon" type="image/webp" href="assets/img/rabbit-icon.webp">
<link rel="stylesheet" href="assets/css/site.css">
<script>
(function () {
    try {
        var saved = localStorage.getItem("rabbit-theme");
        var theme = saved || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
        document.documentElement.dataset.theme = theme;
        document.documentElement.classList.toggle("dark", theme === "dark");
    } catch (error) { /* ignore */ }
})();
</script>
</head>
<body class="site-body">
<a class="skip-link" href="#content">跳到正文</a>
<div class="shell">
<aside class="sidebar" id="sidebar">
<a class="brand" href="index.html">
<img class="brand-mark" src="assets/img/rabbit-icon.webp" alt="">
<span class="brand-copy">
<span class="brand-name">%s</span>
<span class="brand-sub">TSUKI USAGI NOTES</span>
</span>
</a>
<div class="sidebar-scroll">
<p class="sidebar-kicker">章节导航</p>
<nav class="tree" aria-label="章节导航">
%s
</nav>
</div>
<p class="sidebar-foot">%s – %s</p>
</aside>
<div class="workarea">
<header class="topbar">
<button class="drawer-toggle js-drawer-toggle" type="button" aria-label="打开目录" aria-controls="sidebar" aria-expanded="false">&#9776;</button>
<p class="topbar-title">%s</p>
<nav class="topnav" aria-label="主导航">%s</nav>
<button class="theme-toggle js-theme-toggle" type="button" aria-label="切换主题">
<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M20.2 14.2A8.5 8.5 0 0 1 9.8 3.8 8.5 8.5 0 1 0 20.2 14.2Z"/></svg>
<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42M17.65 17.65l1.42 1.42M2 12h2M20 12h2M4.93 19.07l1.42-1.42M17.65 6.35l1.42-1.42"/></svg>
</button>
</header>
<main class="content" id="content">
<article class="card">
%s
</article>
</main>
</div>
</div>
<div class="backdrop js-backdrop"></div>
<script src="assets/js/site.js"></script>
</body>
</html>
""" % (
        SITE,
        esc(template),
        esc(SITE),
        esc(template),
        SITE,
        tree_html,
        esc(SITE),
        esc(template),
        esc(template),
        "".join(navs),
        body,
    )


# ---------------------------------------------------------------- 生成页面
def section_of(template):
    if template not in by_template:
        raise SystemExit("docx 里没找到 Template = " + template)
    return by_template[template]


def doc_page(template, active, page_no, intro_after=""):
    sec = section_of(template)
    blocks = sec["blocks"]
    if not any(kind == "h2" for kind, _ in blocks):
        blocks = [("h2", template)] + blocks
    chapters = build_chapters(blocks)
    body = '<div class="doc">\n' + render_blocks(blocks)
    body += intro_after
    body += (
        '\n<div class="page-foot"><span class="foot-page">页面 %d · %s</span>'
        "<br>© 2026 %s</div>\n</div>"
        % (page_no, esc(template), SITE)
    )
    tree = render_tree(chapters) + render_site_tree(active)
    return render_page(template, template, active, body, tree)


pages = {
    "index.html": doc_page("首页", "index.html", 1),
    "c-tutorial.html": doc_page("C语言教程", "c-tutorial.html", 2),
    "about.html": doc_page("关于", "about.html", 5),
    "music-principle.html": doc_page("音乐播放器原理", "music-principle.html", 4),
}

for name, content in pages.items():
    io.open(ROOT + "\\" + name, "w", encoding="utf-8").write(content)
    print("wrote", name, len(content))

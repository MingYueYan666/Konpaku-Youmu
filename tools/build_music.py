# -*- coding: utf-8 -*-
"""把原来的音乐播放器套进新外壳（左目录 + 顶栏 + 圆角内容区）。"""
import html
import io
import re
import docx

ROOT = r"D:\集合\文档\GitHub\兔子站"
SRC = ROOT + r"\_backup_20261204\music.html"
SITE = "铃仙-live-妖梦"

doc = docx.Document(ROOT + r"\网站页面.docx")

# 取「音乐界面」这一节的说明文字，放在播放器上面
blocks = []
extra = []
inside = False
for p in doc.paragraphs:
    if p.style.name == "Heading 1":
        inside = p.text.strip() == "音乐界面"
        continue
    if not inside or not p.text.strip():
        continue
    if p.text.strip().startswith("Template ="):
        continue
    if p.style.name == "Heading 2":
        blocks.append(("h1", p.text.strip()))
    elif p.style.name == "Heading 3":
        extra.append(("h3", p.text.strip()))
    elif p.style.name == "Heading 4":
        extra.append(("h4", p.text.strip()))
    elif extra:
        extra.append(("p", p.text.strip()))
    else:
        blocks.append(("p", p.text.strip()))

intro = '<div class="music-intro">\n'
for kind, text in blocks:
    if kind == "h1":
        intro += "<h1>%s</h1>\n" % html.escape(text, quote=False)
    else:
        intro += "<p>%s</p>\n" % html.escape(text, quote=False).replace("\n", "<br>")
intro += '<p>它是怎么响起来的，写在 <a class="link-btn" href="music-principle.html">音乐播放器原理</a> 那一页。</p>\n</div>'

# 播放器下面的使用说明（来自 docx 的「音乐界面」小节）
extra_html = ""
extra_tree = ""
if extra:
    extra_html = '<div class="doc music-doc">\n'
    chapter = 0
    for kind, text in extra:
        body = html.escape(text, quote=False).replace("\n", "<br>")
        if kind == "h3":
            if chapter:
                extra_html += "</section>\n"
            chapter += 1
            extra_html += (
                '<section class="chapter" id="m%02d"><h2 class="chapter-title">%s</h2>\n'
                % (chapter, body)
            )
            extra_tree += (
                '<li><a class="tree-link" href="#m%02d"><span class="tree-no">%02d</span>'
                '<span class="tree-label">%s</span></a></li>' % (chapter, chapter, body)
            )
        elif kind == "h4":
            extra_html += '<h3 class="sub-title">%s</h3>\n' % body
        else:
            extra_html += "<p>%s</p>\n" % body
    extra_html += "</section>\n</div>\n"

src = io.open(SRC, encoding="utf-8").read()

head_inner = re.search(r"<head>([\s\S]*)</head>", src).group(1)
head_inner = re.sub(r"<title>[\s\S]*?</title>", "<title>%s – %s</title>" % (SITE, "音乐界面"), head_inner)

# 强调色改回模板里的灰，别让播放器一个人用旧配色
head_inner = head_inner.replace("primary: '#6366f1'", "primary: '#4a4a4a'")
head_inner = head_inner.replace("secondary: '#f472b6'", "secondary: '#808080'")

# 原来那张背景图换掉，页面底色交给站点样式
head_inner = re.sub(
    r"body \{\s*background-image:[\s\S]*?background-attachment: fixed;\s*\}",
    "",
    head_inner,
    count=1,
)

body_inner = re.search(r"<body[^>]*>([\s\S]*)</body>", src).group(1)

# 去掉原来的导航栏和页脚
body_inner = re.sub(r'<nav class="glass sticky[\s\S]*?</nav>', "", body_inner, count=1)
body_inner = re.sub(r"<footer[\s\S]*?</footer>", "", body_inner, count=1)

main_match = re.search(r"<main[^>]*>([\s\S]*?)</main>", body_inner)
main_inner = main_match.group(1)
tail = body_inner[main_match.end():]

# 内部滚动容器不会触发 AOS 的 window scroll，动画元素会一直透明，干脆去掉
main_inner = re.sub(r'\s*data-aos="[^"]*"', "", main_inner)
tail = re.sub(r'\s*data-aos="[^"]*"', "", tail)

# 音乐页自己的主题按钮改成同步全站主题
tail = tail.replace(
    """function toggleTheme() {
            if (document.documentElement.classList.contains('dark')) {
                document.documentElement.classList.remove('dark');
                localStorage.theme = 'light';
            } else {
                document.documentElement.classList.add('dark');
                localStorage.theme = 'dark';
            }
        }""",
    """function toggleTheme() {
            var root = document.documentElement;
            var next = root.classList.contains('dark') ? 'light' : 'dark';
            root.classList.toggle('dark', next === 'dark');
            root.dataset.theme = next;
            try {
                localStorage.setItem('rabbit-theme', next);
                localStorage.theme = next;
            } catch (error) { /* ignore */ }
        }""",
)

navs = []
for href, label, active in [
    ("index.html", "首页", False),
    ("c-tutorial.html", "C 语言教程", False),
    ("music.html", "音乐", True),
    ("about.html", "关于", False),
]:
    cls = " is-active" if active else ""
    navs.append(
        '<a class="nav%s" href="%s"%s>%s</a>'
        % (cls, href, ' aria-current="page"' if active else "", label)
    )

site_tree = "".join(
    '<li><a class="%s" href="%s">%s</a></li>'
    % (
        "tree-link is-current" if href == "music.html" else "tree-link",
        href,
        label,
    )
    for href, label in [
        ("index.html", "首页"),
        ("c-tutorial.html", "C 语言教程"),
        ("music.html", "音乐"),
        ("music-principle.html", "音乐播放器原理"),
        ("about.html", "关于"),
    ]
)

if extra_tree:
    toc_tree = (
        '<details class="tree-group" open><summary class="tree-root">本页说明</summary>'
        '<ul class="tree-list">%s</ul></details>' % extra_tree
    )
else:
    toc_tree = ""

page = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
%s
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
%s<details class="tree-group" open><summary class="tree-root">站点</summary>
<ul class="tree-list">%s</ul></details>
</nav>
</div>
<p class="sidebar-foot">%s – 音乐界面</p>
</aside>
<div class="workarea">
<header class="topbar">
<button class="drawer-toggle js-drawer-toggle" type="button" aria-label="打开目录" aria-controls="sidebar" aria-expanded="false">&#9776;</button>
<p class="topbar-title">音乐界面</p>
<nav class="topnav" aria-label="主导航">%s</nav>
<button class="theme-toggle" id="theme-toggle" type="button" aria-label="切换主题">
<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M20.2 14.2A8.5 8.5 0 0 1 9.8 3.8 8.5 8.5 0 1 0 20.2 14.2Z"/></svg>
<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42M17.65 17.65l1.42 1.42M2 12h2M20 12h2M4.93 19.07l1.42-1.42M17.65 6.35l1.42-1.42"/></svg>
</button>
</header>
<main class="content" id="content">
<article class="card player-frame">
%s
<div class="player-body">
%s
</div>
%s</article>
</main>
</div>
</div>
<div class="backdrop js-backdrop"></div>
<script src="assets/js/site.js"></script>
%s
</body>
</html>
""" % (head_inner, SITE, toc_tree, site_tree, SITE, "".join(navs), intro, main_inner, extra_html, tail)

io.open(ROOT + r"\music.html", "w", encoding="utf-8").write(page)
print("wrote music.html", len(page))

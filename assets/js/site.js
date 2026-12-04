/* ============================================================
   站点脚本：主题切换 / 移动端目录 / 复制代码 / 目录高亮
   ============================================================ */
(function () {
    "use strict";

    var root = document.documentElement;
    var STORAGE_KEY = "rabbit-theme";

    function applyTheme(theme) {
        root.dataset.theme = theme;
        root.classList.toggle("dark", theme === "dark");
        try {
            localStorage.setItem(STORAGE_KEY, theme);
        } catch (error) {
            /* 忽略隐私模式下的写入失败 */
        }
    }

    // 先把 class 和 data-theme 对齐，避免音乐页里两套主题各走各的
    applyTheme(root.dataset.theme === "dark" ? "dark" : "light");

    var themeBtn = document.querySelector(".js-theme-toggle");
    if (themeBtn) {
        themeBtn.addEventListener("click", function () {
            applyTheme(root.dataset.theme === "dark" ? "light" : "dark");
        });
    }

    // ------------------------------------------------------ 移动端目录抽屉
    var sidebar = document.getElementById("sidebar");
    var drawerBtn = document.querySelector(".js-drawer-toggle");
    var backdrop = document.querySelector(".js-backdrop");

    function closeDrawer() {
        if (!sidebar) return;
        sidebar.classList.remove("is-open");
        if (backdrop) backdrop.classList.remove("is-on");
        if (drawerBtn) drawerBtn.setAttribute("aria-expanded", "false");
    }

    if (sidebar && drawerBtn) {
        drawerBtn.addEventListener("click", function () {
            var open = !sidebar.classList.contains("is-open");
            sidebar.classList.toggle("is-open", open);
            if (backdrop) backdrop.classList.toggle("is-on", open);
            drawerBtn.setAttribute("aria-expanded", String(open));
        });
    }

    if (backdrop) {
        backdrop.addEventListener("click", closeDrawer);
    }

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") closeDrawer();
    });

    // 从别的页面带 #锚点 进来时，滚动的是 .content 这个内层容器
    window.addEventListener("load", function () {
        if (!location.hash) return;
        var target = document.getElementById(location.hash.slice(1));
        if (target) target.scrollIntoView({ block: "start" });
    });

    // ------------------------------------------------------ 复制代码
    var copyButtons = document.querySelectorAll(".copy-code");
    Array.prototype.forEach.call(copyButtons, function (button) {
        button.addEventListener("click", function () {
            var block = button.closest(".code-block");
            var code = block ? block.querySelector("pre code") : null;
            if (!code) return;

            var text = code.textContent;
            var label = button.querySelector(".copy-label") || button;
            var done = function () {
                label.textContent = "已复制";
                button.classList.add("is-done");
                setTimeout(function () {
                    label.textContent = "复制";
                    button.classList.remove("is-done");
                }, 1600);
            };

            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(done, function () {
                    fallbackCopy(text, done);
                });
            } else {
                fallbackCopy(text, done);
            }
        });
    });

    function fallbackCopy(text, done) {
        var area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.top = "-1000px";
        document.body.appendChild(area);
        area.select();
        try {
            document.execCommand("copy");
            done();
        } catch (error) {
            /* 复制失败就不提示 */
        }
        document.body.removeChild(area);
    }

    // ------------------------------------------------------ 目录高亮
    var content = document.querySelector(".content");
    var links = Array.prototype.slice.call(document.querySelectorAll(".tree a[href^='#']"));
    if (!content || links.length === 0) return;

    var targets = links.map(function (link) {
        var id = link.getAttribute("href").slice(1);
        return { link: link, el: document.getElementById(id) };
    }).filter(function (item) {
        return item.el;
    });

    var currentLink = null;

    function setCurrent(link) {
        if (!link || link === currentLink) return;
        if (currentLink) {
            currentLink.classList.remove("is-current");
            currentLink.removeAttribute("aria-current");
        }
        currentLink = link;
        link.classList.add("is-current");
        link.setAttribute("aria-current", "true");

        var details = link.closest("details");
        if (details && !details.open) details.open = true;
    }

    function updateCurrent() {
        var viewTop = content.getBoundingClientRect().top + 90;
        var best = null;

        for (var i = 0; i < targets.length; i++) {
            var rect = targets[i].el.getBoundingClientRect();
            if (rect.top <= viewTop) {
                best = targets[i].link;
            } else {
                break;
            }
        }

        if (!best) best = targets[0].link;
        setCurrent(best);
    }

    var ticking = false;
    content.addEventListener("scroll", function () {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(function () {
            updateCurrent();
            ticking = false;
        });
    });

    links.forEach(function (link) {
        link.addEventListener("click", function () {
            closeDrawer();
        });
    });

    updateCurrent();
})();

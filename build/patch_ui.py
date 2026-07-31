#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add collapsible sidebar + floating hub-return button to all 8 guide pages. Idempotent."""
import re, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
FILES = {
    "vllm.html": "zh", "sglang.html": "zh", "trtllm.html": "zh", "llamacpp.html": "zh",
    "vllm-en.html": "en", "sglang-en.html": "en", "trtllm-en.html": "en", "llamacpp-en.html": "en",
}

CSS = """  /* 侧边栏收起 + 返回门户浮钮 */
  .rail-toggle {
    position: absolute; top: 24px; right: 12px;
    width: 26px; height: 26px; border-radius: 7px;
    border: 1px solid var(--line); background: var(--card); color: var(--muted);
    cursor: pointer; font-size: 13px; line-height: 1;
    display: grid; place-items: center; padding: 0;
  }
  .rail-toggle:hover { color: var(--ink); border-color: var(--gold); }
  .shell.rail-hidden .rail { display: none; }
  .shell.rail-hidden { grid-template-columns: 1fr; }
  .rail-open {
    position: fixed; top: 14px; left: 14px; z-index: 90; display: none;
    width: 38px; height: 38px; border-radius: 10px; padding: 0;
    border: 1px solid var(--line); background: var(--card); color: var(--ink);
    cursor: pointer; font-size: 16px; box-shadow: var(--shadow);
    place-items: center;
  }
  .rail-open:hover { border-color: var(--gold); }
  .hub-fab {
    position: fixed; right: 18px; bottom: 18px; z-index: 60;
    font-family: var(--font-mono); font-size: 12.5px; font-weight: 600;
    background: var(--card); color: var(--ink); border: 1px solid var(--line);
    border-radius: 999px; padding: 9px 16px; box-shadow: var(--shadow);
  }
  .hub-fab:hover { border-color: var(--gold); text-decoration: none; }
  @media (max-width: 960px) {
    .rail-toggle { position: static; margin-left: auto; flex: none; }
    .hub-fab { right: 14px; bottom: 14px; }
  }

"""

JS = """  /* ============ 侧边栏收起 ============ */
  (function () {
    var KEY = "llmstudy-rail";
    var shell = document.querySelector(".shell");
    var openBtn = document.getElementById("rail-open");
    var toggle = document.getElementById("rail-toggle");
    if (!shell || !openBtn || !toggle) return;
    function apply(hidden) {
      shell.classList.toggle("rail-hidden", hidden);
      openBtn.style.display = hidden ? "grid" : "none";
      try { localStorage.setItem(KEY, hidden ? "1" : "0"); } catch (e) {}
    }
    var saved = "0";
    try { saved = localStorage.getItem(KEY) || "0"; } catch (e) {}
    apply(saved === "1");
    toggle.addEventListener("click", function () { apply(true); });
    openBtn.addEventListener("click", function () { apply(false); });
  })();

"""

L = {
    "zh": {"collapse": "收起侧边栏", "expand": "展开侧边栏", "fab": "⌂ 学习中心"},
    "en": {"collapse": "Collapse sidebar", "expand": "Expand sidebar", "fab": "⌂ Study Hub"},
}

for f, lang in FILES.items():
    p = ROOT + "/" + f
    s = open(p, encoding="utf-8").read()
    if 'id="rail-toggle"' in s:
        print(f, "already patched, skip")
        continue
    t = L[lang]

    # 1) CSS：插在响应式块之前
    anchor = "  @media (max-width: 960px) {\n    .shell { grid-template-columns: 1fr; }"
    assert anchor in s, (f, "css anchor")
    s = s.replace(anchor, CSS + anchor, 1)

    # 2) rail 内的收起按钮：紧跟 rail-logo 之后
    m = re.search(r'(<div class="rail-logo">.*?</div>)', s)
    assert m, (f, "rail-logo")
    s = s.replace(m.group(1), m.group(1) +
        '\n  <button class="rail-toggle" id="rail-toggle" title="%s" aria-label="%s">⟨</button>' % (t["collapse"], t["collapse"]), 1)

    # 3) 浮动按钮：插在 cmt-btn 之前（.shell 之外）
    anchor2 = '<button id="cmt-btn"'
    assert anchor2 in s, (f, "cmt-btn")
    hub_href = "index.html" if lang == "zh" else "en.html"
    s = s.replace(anchor2,
        '<button id="rail-open" class="rail-open" title="%s" aria-label="%s">☰</button>\n' % (t["expand"], t["expand"]) +
        '<a id="hub-fab" class="hub-fab" href="%s">%s</a>\n\n' % (hub_href, t["fab"]) + anchor2, 1)

    # 4) JS：收起逻辑插在氛围动画之前；hub 解析扩展到 hub-fab
    anchor3 = "  /* ============ 导览页氛围动画 ============ */"
    assert anchor3 in s, (f, "js anchor")
    s = s.replace(anchor3, JS + anchor3, 1)

    old_hub = '''    var hub = document.getElementById("nav-hub");
    if (hub) { var h = guideHref("hub", SELF_LANG); if (h) hub.setAttribute("href", h); }'''
    assert old_hub in s, (f, "hub resolver")
    new_hub = '''    var hubTarget = guideHref("hub", SELF_LANG);
    ["nav-hub", "hub-fab"].forEach(function (hid) {
      var hEl = document.getElementById(hid);
      if (hEl && hubTarget) hEl.setAttribute("href", hubTarget);
    });'''
    s = s.replace(old_hub, new_hub, 1)

    open(p, "w", encoding="utf-8").write(s)
    print(f, "patched")
print("done")

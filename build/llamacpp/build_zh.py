#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "vllm.html"), encoding="utf-8").read()

css_all = re.findall(r"<style>.*?</style>", src, re.S)
assert len(css_all) == 2
css1, css2 = css_all
script = re.search(r"<script>.*?</script>", src, re.S).group(0)
fixedui = re.search(r'<button id="cmt-btn".*?\n</div>', src, re.S).group(0)

def rep(s, old, new):
    if old not in s:
        print("MISS:", old[:70]); sys.exit(1)
    return s.replace(old, new)

script = rep(script, 'SELF_GUIDE = "vllm"', 'SELF_GUIDE = "llamacpp"')
script = rep(script, '"vllm-study-progress"', '"lcpp-study-progress"')
script = rep(script, '"vllm-study-notes"', '"lcpp-study-notes"')
script = rep(script, '"vllm-study-comments"', '"lcpp-study-comments"')
script = rep(script,
 '''  var CH_TITLES = {
    c1: "第 1 章 · 前置知识", c2: "第 2 章 · 上手与使用", c3: "第 3 章 · 显存与调度",
    c4: "第 4 章 · 推理加速技术", c5: "第 5 章 · 源码精读", c6: "第 6 章 · 分布式与生产"
  };''',
 '''  var CH_TITLES = {
    c1: "第 1 章 · 端侧哲学与生态", c2: "第 2 章 · 上手与构建", c3: "第 3 章 · GGUF 与量化动物园",
    c4: "第 4 章 · 运行机制", c5: "第 5 章 · 进阶与生态"
  };''')
script = rep(script, '"# vLLM 学习笔记"', '"# llama.cpp 学习笔记"')
script = rep(script, '"> 由 vLLM-study 学习指南导出"', '"> 由 llama.cpp 学习指南导出"')
script = rep(script, '"vllm-study-notes.md"', '"llamacpp-study-notes.md"')
script = rep(script,
 'var TERM_GROUPS = { hw: "硬件与体系结构", ml: "模型与算法", sys: "系统与工程", ops: "运维与生态" };',
 'var TERM_GROUPS = { gg: "GGML 生态核心", q: "量化", sys: "系统与硬件", eco: "应用与协议" };')

terms = open(os.path.join(D, "terms-zh.js"), encoding="utf-8").read().rstrip()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms, script, count=1, flags=re.S)
assert n == 1

anims = open(os.path.join(D, "anims.js"), encoding="utf-8").read().rstrip()
start = script.index("  /* ============ 动画 · prefill / decode ============ */")
end = script.index("  /* ============ 跨指南导航 ============ */")
script = script[:start] + anims + "\n\n" + script[end:]

LCPP_CSS = """
  /* ===== llama.cpp 动画 ===== */
  .qp-row { display: flex; gap: 5px; flex-wrap: wrap; margin-bottom: 9px; align-items: center; }
  .qp-lab { font-family: var(--font-mono); font-size: 11px; color: var(--muted); width: 112px; text-align: right; flex: none; }
  .qp-c {
    min-width: 46px; height: 30px; border-radius: 6px; display: grid; place-items: center;
    font-family: var(--font-mono); font-size: 11.5px; background: var(--paper);
    border: 1.5px solid var(--line); transition: all .3s;
  }
  .qp-c.mx { border-color: var(--gold); background: var(--gold-soft); color: var(--gold-ink); font-weight: 700; }
  .qp-c.code { background: var(--teal); border-color: var(--teal); color: #fff; font-weight: 600; }
  .qp-scale { font-family: var(--font-mono); font-size: 12.5px; color: var(--gold-ink); opacity: 0; transition: opacity .4s; }
  .qp-pack {
    display: flex; height: 28px; border-radius: 7px; overflow: hidden; opacity: 0;
    transition: opacity .4s; border: 1px solid var(--line); width: min(320px, 100%);
    font-family: var(--font-mono); font-size: 11px;
  }
  .qp-pack .ps { background: var(--gold); color: #1A1205; flex: 0 0 34%; display: grid; place-items: center; }
  .qp-pack .pc { background: var(--teal); color: #fff; flex: 1; display: grid; place-items: center; }
  .ol-zone {
    border: 1.5px dashed var(--line); border-radius: 10px; padding: 10px 12px;
    margin-bottom: 10px; min-height: 50px; display: flex; gap: 6px; flex-wrap: wrap; align-items: center;
  }
  .ol-zone .z-lab { font-family: var(--font-mono); font-size: 11px; color: var(--muted); width: 44px; flex: none; }
  .ol-chip {
    padding: 3px 10px; border-radius: 6px; font-family: var(--font-mono); font-size: 11.5px;
    background: var(--paper); border: 1.5px solid var(--line); transition: all .3s; color: var(--ink);
  }
  .ol-chip.gpu { background: var(--gold); border-color: var(--gold); color: #1A1205; font-weight: 600; }
  .ol-chip.kv { border-color: var(--teal); color: var(--teal-ink); }
  .ol-chip.kv.gpu { background: var(--teal); border-color: var(--teal); color: #fff; }
  .ol-vram { display: inline-block; height: 9px; background: var(--line); border-radius: 5px; overflow: hidden; width: 160px; }
  .ol-vram i { display: block; height: 100%; width: 0; background: var(--gold); transition: width .5s; }
"""
css2 = css2.replace("</style>", LCPP_CSS + "</style>")

parts = [open(os.path.join(D, "body-%d.html" % i), encoding="utf-8").read() for i in range(6)]
body = "\n".join(parts) + "\n</main>\n</div>\n"
out = ("<title>llama.cpp 学习指南 · 你笔记本上的推理引擎</title>\n"
       + css1 + "\n\n" + body + "\n" + fixedui + "\n\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "llamacpp.html"), "w", encoding="utf-8").write(out)
print("llamacpp.html written:", len(out.encode("utf-8")), "bytes")

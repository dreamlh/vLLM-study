#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble sglang.html: vllm.html skeleton (CSS/JS) + SGLang bodies + new anims/terms."""
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "vllm.html"), encoding="utf-8").read()

css_all = re.findall(r"<style>.*?</style>", src, re.S)
assert len(css_all) == 2
css1, css2 = css_all
script = re.search(r"<script>.*?</script>", src, re.S).group(0)
fixedui = re.search(r'<button id="cmt-btn".*?\n</div>', src, re.S).group(0)

def rep(s, old, new, what):
    if old not in s:
        print("MISS [%s]: %s" % (what, old[:70])); sys.exit(1)
    return s.replace(old, new)

# ---- script surgery ----
script = rep(script, 'SELF_GUIDE = "vllm"', 'SELF_GUIDE = "sglang"', "guide id")
script = rep(script, '"vllm-study-progress"', '"sgl-study-progress"', "progress key")
script = rep(script, '"vllm-study-notes"', '"sgl-study-notes"', "notes key")
script = rep(script, '"vllm-study-comments"', '"sgl-study-comments"', "comments key")
script = rep(script,
 '''  var CH_TITLES = {
    c1: "第 1 章 · 前置知识", c2: "第 2 章 · 上手与使用", c3: "第 3 章 · 显存与调度",
    c4: "第 4 章 · 推理加速技术", c5: "第 5 章 · 源码精读", c6: "第 6 章 · 分布式与生产"
  };''',
 '''  var CH_TITLES = {
    c1: "第 1 章 · 定位与上手", c2: "第 2 章 · RadixAttention", c3: "第 3 章 · 调度与执行",
    c4: "第 4 章 · 前端 DSL", c5: "第 5 章 · 源码结构", c6: "第 6 章 · 大规模与生态"
  };''', "chapter titles")
script = rep(script, '"# vLLM 学习笔记"', '"# SGLang 学习笔记"', "md title")
script = rep(script, '"> 由 vLLM-study 学习指南导出"', '"> 由 SGLang 学习指南导出"', "md sub")
script = rep(script, '"vllm-study-notes.md"', '"sglang-study-notes.md"', "md filename")
script = rep(script,
 'var TERM_GROUPS = { hw: "硬件与体系结构", ml: "模型与算法", sys: "系统与工程", ops: "运维与生态" };',
 'var TERM_GROUPS = { sgl: "SGLang 核心概念", ml: "模型与算法", sys: "系统与工程", eco: "生态与背景" };',
 "term groups")

terms = open(os.path.join(D, "terms-zh.js"), encoding="utf-8").read().rstrip()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms, script, count=1, flags=re.S)
assert n == 1, "TERMS not replaced"

anims = open(os.path.join(D, "anims.js"), encoding="utf-8").read().rstrip()
start = script.index("  /* ============ 动画 · prefill / decode ============ */")
end = script.index("  /* ============ 跨指南导航 ============ */")
script = script[:start] + anims + "\n\n" + script[end:]

# ---- new anim CSS ----
SGL_CSS = """
  /* ===== SGLang 动画 ===== */
  .rx-tree { font-family: var(--font-mono); font-size: 12.5px; line-height: 1.5; }
  .rx-row { display: flex; align-items: center; margin-bottom: 6px; }
  .rx-ind { color: var(--muted); white-space: pre; }
  .rx-node {
    border: 1.5px solid var(--line); border-radius: 7px; padding: 3px 11px;
    background: var(--paper); transition: all .35s ease;
    display: inline-flex; gap: 9px; align-items: center;
  }
  .rx-meta { font-size: 10.5px; color: var(--muted); }
  .rx-node.new { border-color: var(--teal); background: var(--teal-soft); }
  .rx-node.hit { border-color: var(--gold); background: var(--gold-soft); box-shadow: 0 0 0 3px color-mix(in srgb, var(--gold) 35%, transparent); }
  .rx-node.split { border-color: var(--purple); background: color-mix(in srgb, var(--purple) 14%, var(--paper)); }
  .rx-node.gone { opacity: .3; border-style: dashed; }
  .cs-row { display: flex; gap: 8px; align-items: center; margin-bottom: 8px; font-family: var(--font-mono); font-size: 12.5px; flex-wrap: wrap; }
  .cs-lab { font-size: 11px; color: var(--muted); width: 96px; text-align: right; flex: none; }
  .cs-req { border-radius: 7px; padding: 3px 10px; border: 1.5px solid; display: inline-flex; gap: 7px; align-items: center; transition: all .35s; }
  .cs-req.p1 { border-color: var(--gold); background: color-mix(in srgb, var(--gold) 16%, transparent); }
  .cs-req.p2 { border-color: var(--teal); background: color-mix(in srgb, var(--teal) 14%, transparent); }
  .cs-badge { font-size: 10.5px; padding: 1px 7px; border-radius: 999px; }
  .cs-badge.cs-hit { background: var(--green); color: #fff; }
  .cs-badge.cs-miss { background: var(--red); color: #fff; }
  .jf-strip { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 4px; }
  .jf-c {
    min-width: 24px; height: 32px; padding: 0 8px; border-radius: 6px;
    display: grid; place-items: center; font-family: var(--font-mono); font-size: 12.5px;
    background: var(--paper); border: 1.5px dashed var(--line); color: transparent; transition: all .3s;
  }
  .jf-c.jump { background: color-mix(in srgb, var(--muted) 16%, var(--paper)); border-style: solid; border-color: var(--muted); color: var(--ink); }
  .jf-c.genc { background: var(--teal); border-style: solid; border-color: var(--teal); color: #fff; font-weight: 600; }
"""
css2 = css2.replace("</style>", SGL_CSS + "</style>")

# ---- assemble ----
parts = [open(os.path.join(D, "body-%d.html" % i), encoding="utf-8").read() for i in range(7)]
body = "\n".join(parts) + "\n</main>\n</div>\n"
out = ("<title>SGLang 学习指南 · 树与调度的另一种答案</title>\n"
       + css1 + "\n\n" + body + "\n" + fixedui + "\n\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "sglang.html"), "w", encoding="utf-8").write(out)
print("sglang.html written:", len(out.encode("utf-8")), "bytes")

leftover = [x for x in re.findall(r"builders\.(\w+)", script)]
print("builders present:", sorted(set(leftover)))

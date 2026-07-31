#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble trtllm.html: vllm.html skeleton + TRT bodies + tactic anim + terms."""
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

script = rep(script, 'SELF_GUIDE = "vllm"', 'SELF_GUIDE = "trtllm"')
script = rep(script, '"vllm-study-progress"', '"trt-study-progress"')
script = rep(script, '"vllm-study-notes"', '"trt-study-notes"')
script = rep(script, '"vllm-study-comments"', '"trt-study-comments"')
script = rep(script,
 '''  var CH_TITLES = {
    c1: "第 1 章 · 前置知识", c2: "第 2 章 · 上手与使用", c3: "第 3 章 · 显存与调度",
    c4: "第 4 章 · 推理加速技术", c5: "第 5 章 · 源码精读", c6: "第 6 章 · 分布式与生产"
  };''',
 '''  var CH_TITLES = {
    c1: "第 1 章 · 编译哲学与生态", c2: "第 2 章 · 上手与两条流程", c3: "第 3 章 · 编译与运行时",
    c4: "第 4 章 · 极限量化与加速", c5: "第 5 章 · 部署与源码地图"
  };''')
script = rep(script, '"# vLLM 学习笔记"', '"# TensorRT-LLM 学习笔记"')
script = rep(script, '"> 由 vLLM-study 学习指南导出"', '"> 由 TensorRT-LLM 学习指南导出"')
script = rep(script, '"vllm-study-notes.md"', '"trtllm-study-notes.md"')
script = rep(script,
 'var TERM_GROUPS = { hw: "硬件与体系结构", ml: "模型与算法", sys: "系统与工程", ops: "运维与生态" };',
 'var TERM_GROUPS = { trt: "编译栈核心", q: "量化与加速", sys: "系统与工程", eco: "部署与生态" };')

terms = open(os.path.join(D, "terms-zh.js"), encoding="utf-8").read().rstrip()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms, script, count=1, flags=re.S)
assert n == 1

anims = open(os.path.join(D, "anims.js"), encoding="utf-8").read().rstrip()
start = script.index("  /* ============ 动画 · prefill / decode ============ */")
end = script.index("  /* ============ 跨指南导航 ============ */")
script = script[:start] + anims + "\n\n" + script[end:]

TRT_CSS = """
  /* ===== TRT-LLM 动画 ===== */
  .tc-row { display: grid; grid-template-columns: 150px 1fr 64px; gap: 12px; align-items: center; margin-bottom: 9px; transition: opacity .4s; }
  .tc-name { font-family: var(--font-mono); font-size: 12px; color: var(--ink); text-align: right; }
  .tc-track { display: block; background: var(--paper); border: 1px solid var(--line); border-radius: 6px; height: 18px; overflow: hidden; }
  .tc-bar { display: block; height: 100%; width: 0; background: var(--teal); border-radius: 5px; transition: width .9s ease; }
  .tc-bar.win { background: var(--gold); }
  .tc-us { font-family: var(--font-mono); font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }
  .tc-row.lose { opacity: .4; }
  .tc-row.winrow .tc-name { color: var(--gold-ink); font-weight: 700; }
"""
css2 = css2.replace("</style>", TRT_CSS + "</style>")

parts = [open(os.path.join(D, "body-%d.html" % i), encoding="utf-8").read() for i in range(6)]
body = "\n".join(parts) + "\n</main>\n</div>\n"
out = ("<title>TensorRT-LLM 学习指南 · 编译出来的极限性能</title>\n"
       + css1 + "\n\n" + body + "\n" + fixedui + "\n\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "trtllm.html"), "w", encoding="utf-8").write(out)
print("trtllm.html written:", len(out.encode("utf-8")), "bytes")

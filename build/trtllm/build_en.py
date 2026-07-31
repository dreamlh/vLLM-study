#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble trtllm-en.html from trtllm.html skeleton + EN bodies."""
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "trtllm.html"), encoding="utf-8").read()

css_all = re.findall(r"<style>.*?</style>", src, re.S)
assert len(css_all) == 2
css1, css2 = css_all
script = re.search(r"<script>.*?</script>", src, re.S).group(0)

def rep(s, old, new):
    if old not in s:
        print("MISS:", old[:80]); sys.exit(1)
    return s.replace(old, new)

R = [
 ('"重播"', '"Replay"'), ('"暂停"', '"Pause"'), ('"继续"', '"Resume"'),
 ('"再点一次确认"', '"Click again to confirm"'),
 ('"# TensorRT-LLM 学习笔记"', '"# TensorRT-LLM Study Notes"'),
 ('"> 由 TensorRT-LLM 学习指南导出"', '"> Exported from the TensorRT-LLM study guide"'),
 ('"### 笔记"', '"### Notes"'),
 ('"### 行内评论"', '"### Inline comments"'),
 ('"- **引文**：" + c.text', '"- **Quote**: " + c.text'),
 ('"  - **评论**：" + c.comment', '"  - **Comment**: " + c.comment'),
 ('"## 其他页面的评论"', '"## Comments on other pages"'),
 ('点击「播放」开始', 'Press Play to start'),
 ('SELF_LANG = "zh"', 'SELF_LANG = "en"'),
 ('''  var CH_TITLES = {
    c1: "第 1 章 · 编译哲学与生态", c2: "第 2 章 · 上手与两条流程", c3: "第 3 章 · 编译与运行时",
    c4: "第 4 章 · 极限量化与加速", c5: "第 5 章 · 部署与源码地图"
  };''',
  '''  var CH_TITLES = {
    c1: "Chapter 1 · Compilation Philosophy", c2: "Chapter 2 · Hands-on, Two Flows", c3: "Chapter 3 · Compile & Runtime",
    c4: "Chapter 4 · Quantization at the Limit", c5: "Chapter 5 · Deploy & Source Map"
  };'''),
 ('var TERM_GROUPS = { trt: "编译栈核心", q: "量化与加速", sys: "系统与工程", eco: "部署与生态" };',
  'var TERM_GROUPS = { trt: "Compilation Stack", q: "Quantization & Acceleration", sys: "Systems & Engineering", eco: "Deployment & Ecosystem" };'),
 # tactic anim
 ('{ id: "t0", name: "cuBLAS 通用", us: 118 }', '{ id: "t0", name: "cuBLAS generic", us: 118 }'),
 ('{ id: "t3", name: "融合专用 kernel", us: 78 }', '{ id: "t3", name: "fused specialized", us: 78 }'),
 ('{ id: "t4", name: "cuBLASLt 启发式", us: 103 }', '{ id: "t4", name: "cuBLASLt heuristic", us: 103 }'),
 ('"构建期 · 目标形状 GEMM [64 × 4096 × 4096]，5 个候选 kernel 入场 —— 用秒表说话"',
  '"Build time · target GEMM shape [64 × 4096 × 4096], 5 candidate kernels enter — the stopwatch decides"'),
 ('"实测候选 " + (i + 1) + "/5 ·「" + c.name + "」跑多次取稳定计时：" + c.us + " µs"',
  '"Measuring candidate " + (i + 1) + "/5 · " + c.name + ", repeated runs for stable timing: " + c.us + " µs"'),
 ('"冠军诞生 ·「CUTLASS 64×256」以 71 µs 胜出 → 写入 engine，运行时零选择开销"',
  '"A champion · CUTLASS 64×256 wins at 71 µs → written into the engine; zero selection cost at runtime"'),
 ('"结局 · 启发式选择常有 10~30% 误差，实测没有 —— 但换一个形状档位冠军可能易主，所以每档各赛各的（这就是构建耗时的来源）"',
  '"Finale · heuristics miss by 10~30%, measurement never does — but a new shape bucket may crown a new champion, so every bucket races (hence the build time)"'),
]
for old, new in R:
    script = rep(script, old, new)

terms = open(os.path.join(D, "terms-en.js"), encoding="utf-8").read().rstrip()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms, script, count=1, flags=re.S)
assert n == 1

cjk = re.findall(r"[一-鿿]{2,}", re.sub(r"/\*.*?\*/", "", script, flags=re.S))
if cjk:
    print("WARN remaining CJK:", cjk[:12])

fixedui = """
<button id="cmt-btn" type="button">✎ Comment</button>
<div id="cmt-pop">
  <div class="cp-quote" id="cp-quote"></div>
  <textarea id="cp-text" placeholder="Write your comment…"></textarea>
  <div class="cp-row">
    <button class="btn cp-del" id="cp-del" type="button">Delete</button>
    <button class="btn" id="cp-cancel" type="button">Cancel</button>
    <button class="btn primary" id="cp-save" type="button">Save</button>
  </div>
</div>
"""

parts = [open(os.path.join(D, "en-%d.html" % i), encoding="utf-8").read() for i in range(6)]
body = "\n".join(parts) + "\n</main>\n</div>\n"
out = ("<title>TensorRT-LLM Study Guide · Performance, Compiled</title>\n"
       + css1 + "\n\n" + body + fixedui + "\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "trtllm-en.html"), "w", encoding="utf-8").write(out)
print("trtllm-en.html written:", len(out.encode("utf-8")), "bytes")

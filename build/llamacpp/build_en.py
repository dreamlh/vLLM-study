#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "llamacpp.html"), encoding="utf-8").read()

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
 ('"# llama.cpp 学习笔记"', '"# llama.cpp Study Notes"'),
 ('"> 由 llama.cpp 学习指南导出"', '"> Exported from the llama.cpp study guide"'),
 ('"### 笔记"', '"### Notes"'),
 ('"### 行内评论"', '"### Inline comments"'),
 ('"- **引文**：" + c.text', '"- **Quote**: " + c.text'),
 ('"  - **评论**：" + c.comment', '"  - **Comment**: " + c.comment'),
 ('"## 其他页面的评论"', '"## Comments on other pages"'),
 ('点击「播放」开始', 'Press Play to start'),
 ('SELF_LANG = "zh"', 'SELF_LANG = "en"'),
 ('''  var CH_TITLES = {
    c1: "第 1 章 · 端侧哲学与生态", c2: "第 2 章 · 上手与构建", c3: "第 3 章 · GGUF 与量化动物园",
    c4: "第 4 章 · 运行机制", c5: "第 5 章 · 进阶与生态"
  };''',
  '''  var CH_TITLES = {
    c1: "Chapter 1 · The Edge Philosophy", c2: "Chapter 2 · Hands-on & Building", c3: "Chapter 3 · GGUF & the Quant Zoo",
    c4: "Chapter 4 · The Runtime", c5: "Chapter 5 · Beyond & Ecosystem"
  };'''),
 ('var TERM_GROUPS = { gg: "GGML 生态核心", q: "量化", sys: "系统与硬件", eco: "应用与协议" };',
  'var TERM_GROUPS = { gg: "GGML Core", q: "Quantization", sys: "Systems & Hardware", eco: "Apps & Protocols" };'),
 # qpack anim
 ('FP16 权重 · 16 B', 'FP16 weights · 16 B'),
 ('4-bit 码字', '4-bit codes'),
 ('打包结果 · 6 B', 'packed · 6 B'),
 ('压缩比', 'Compression'),
 ('"一块 8 个 FP16 权重，共 16 字节（真实 Q4_0 为 32 个/块）"',
  '"One block of 8 FP16 weights, 16 bytes total (real Q4_0 uses 32 per block)"'),
 ('"第一步 · 找块内最大绝对值：|1.20| —— 它将决定整块的缩放"',
  '"Step 1 · find the block max absolute value: |1.20| — it will set the whole block\\u0027s scale"'),
 ('"第二步 · scale = 最大值 ÷ 7（4-bit 有符号整数的范围是 -8~7）"',
  '"Step 2 · scale = max ÷ 7 (signed 4-bit integers span -8~7)"'),
 ('"第三步 · 每个权重 ÷ scale 后四舍五入：0.82÷0.171≈5，-0.44÷0.171≈-3 ……"',
  '"Step 3 · each weight ÷ scale, then round: 0.82÷0.171≈5, -0.44÷0.171≈-3 …"'),
 ('"第四步 · 打包：1 个 FP16 scale + 8 个 4-bit 码 = 6 字节 —— 解码时 w ≈ code × scale，一次乘法"',
  '"Step 4 · pack: one FP16 scale + eight 4-bit codes = 6 bytes — decoding is w ≈ code × scale, one multiply"'),
 ('"弱点 · 若块里混进一个 outlier，scale 被撑大、其余权重精度全毁 —— K-quant 的超块（scale 再量化）与 imatrix（保护重要权重）都是对这个弱点的修补"',
  '"The weakness · one outlier in the block inflates the scale and wrecks everyone else — K-quant super-blocks (re-quantized scales) and imatrix (protect important weights) both patch this"'),
 ('"结局 · 无校准、即到即量、SIMD 一条指令解一串 —— 这就是 GGUF 动物园全部成员的共同地基"',
  '"Finale · no calibration, instant quantization, SIMD decodes a string per instruction — the shared foundation of the whole GGUF zoo"'),
 ('el("qp-ratio").textContent = "16B → 6B ≈ 2.7×";', 'el("qp-ratio").textContent = "16B → 6B ≈ 2.7×";'),
 # offload anim
 ('"-ngl 0 · 全部在 CPU 内存：SIMD 拼尽全力也只有内存带宽的速度"',
  '"-ngl 0 · everything in CPU RAM: even heroic SIMD only goes as fast as memory bandwidth"'),
 ('"-ngl 4 · 前 4 层搬进显存：这 4 层的权重访存改走 GPU 带宽，立刻见效"',
  '"-ngl 4 · first 4 layers into VRAM: their weight traffic now rides GPU bandwidth — instant effect"'),
 ('"-ngl 8 · 层越多越快 —— 每一层 offload 都是纯赚"',
  '"-ngl 8 · more layers, more speed — every offloaded layer is pure profit"'),
 ('"-ngl 12 · 层全部上卡，但 KV cache 还在 CPU：每个 token 仍要跨边界搬运激活与 KV"',
  '"-ngl 12 · all layers on GPU, but the KV cache still lives in CPU RAM: every token still crosses the boundary"'),
 ('"KV cache 也上卡 · 边界搬运消失，速度跳变最大 —— 这就是「装得下就全放」的原因"',
  '"KV cache joins the GPU · the boundary vanishes and speed takes its biggest leap — why the rule is: if it fits, put it all on"'),
 ('"结局 · -ngl 是端侧第一旋钮：4.2 → 38 tok/s（9×）。Mac 统一内存天然无此边界 —— Metal 后端默认全量"',
  '"Finale · -ngl is the edge\\u0027s #1 dial: 4.2 → 38 tok/s (9×). Mac unified memory has no such boundary — Metal defaults to full offload"'),
 ('显存占用', 'VRAM usage'),
 ('生成速度', 'Speed'),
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
out = ("<title>llama.cpp Study Guide · The Engine on Your Laptop</title>\n"
       + css1 + "\n\n" + body + fixedui + "\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "llamacpp-en.html"), "w", encoding="utf-8").write(out)
print("llamacpp-en.html written:", len(out.encode("utf-8")), "bytes")

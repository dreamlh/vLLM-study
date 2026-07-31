#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble en.html from index.html (CSS/JS skeleton) + translated body parts."""
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
EN_DIR = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "vllm.html"), encoding="utf-8").read()

# ---- extract pieces from the Chinese page ----
css1 = re.search(r"<style>.*?</style>", src, re.S).group(0)            # main CSS
css2_all = re.findall(r"<style>.*?</style>", src, re.S)
assert len(css2_all) == 2, len(css2_all)
css2 = css2_all[1]                                                      # anim CSS
script = re.search(r"<script>.*?</script>", src, re.S).group(0)

# ---- translate JS strings ----
R = [
 # UI generic
 ('"重播"', '"Replay"'), ('"暂停"', '"Pause"'), ('"继续"', '"Resume"'),
 ('"再点一次确认"', '"Click again to confirm"'),
 # export markdown
 ('"# vLLM 学习笔记"', '"# vLLM Study Notes"'),
 ('"> 由 vLLM-study 学习指南导出"', '"> Exported from the vLLM-study guide"'),
 ('"### 笔记"', '"### Notes"'),
 ('"### 行内评论"', '"### Inline comments"'),
 ('"- **引文**：" + c.text', '"- **Quote**: " + c.text'),
 ('"  - **评论**：" + c.comment', '"  - **Comment**: " + c.comment'),
 ('"## 其他页面的评论"', '"## Comments on other pages"'),
 # CH_TITLES
 ('c1: "第 1 章 · 前置知识", c2: "第 2 章 · 上手与使用", c3: "第 3 章 · 显存与调度",',
  'c1: "Chapter 1 · Prerequisites", c2: "Chapter 2 · Hands On", c3: "Chapter 3 · Memory & Scheduling",'),
 ('c4: "第 4 章 · 推理加速技术", c5: "第 5 章 · 源码精读", c6: "第 6 章 · 分布式与生产"',
  'c4: "Chapter 4 · Inference Acceleration", c5: "Chapter 5 · Source Deep Dive", c6: "Chapter 6 · Distributed & Production"'),
 # shared narr default
 ('点击「播放」开始', 'Press Play to start'),
 # pd
 ('var PROMPT = ["把", "KV", "cache", "讲", "清楚"];', 'var PROMPT = ["Explain", "the", "KV", "cache", "clearly"];'),
 ('var GEN = ["它", "缓存", "历史", "的", "K/V", "&lt;eos&gt;"];', 'var GEN = ["It", "caches", "past", "keys", "values", "&lt;eos&gt;"];'),
 ('"PREFILL · 5 个 prompt token 一次并行计算，KV 一次写入 —— compute-bound"',
  '"PREFILL · all 5 prompt tokens computed in parallel, KV written at once — compute-bound"'),
 ('"DECODE step " + (gi + 1) + " · 读取全部 " + upto + " 格 KV，只新增 1 个 token —— memory-bound"',
  '"DECODE step " + (gi + 1) + " · reads all " + upto + " KV cells, adds just 1 token — memory-bound"'),
 ('"完成 · decode 走了 6 步；每一步都要重读整段 KV，序列越长访存越重"',
  '"Done · decode took 6 steps; each one re-reads the whole KV — longer sequence, heavier traffic"'),
 # paged
 ('连续预分配（按声明的最大长度）', 'Contiguous pre-allocation (declared max length)'),
 ('PagedAttention（4 格一块，按需领取）', 'PagedAttention (4-cell blocks, on demand)'),
 ('实际使用 <b id="pg-nuse">0</b> / 64 格', 'In use <b id="pg-nuse">0</b> / 64 cells'),
 ('实际使用 <b id="pg-puse">0</b> / 64 格', 'In use <b id="pg-puse">0</b> / 64 cells'),
 ('"请求 A 到达（声明最大 12）· 左：预留 12 格连续段，先用 6；右：领 2 块，最后一块没写满"',
  '"Request A arrives (max 12 declared) · left: reserves a 12-cell run, uses 6; right: claims 2 blocks, last part-filled"'),
 ('"请求 B 到达（声明最大 20）· 左：斜纹 = 预留未用的内部碎片；右：只拿实际需要的 3 块"',
  '"Request B arrives (max 20 declared) · left: hatching = reserved-but-unused internal fragmentation; right: takes only the 3 blocks it needs"'),
 ('"请求 C 到达（声明最大 16）· 显存越来越紧，但左侧真正在用的格子并不多"',
  '"Request C arrives (max 16 declared) · memory tightens, yet few cells on the left hold real data"'),
 ('"A 继续生成，用满 12 格 · 右侧写满旧块后再领新块 —— 浪费最多只有最后一块的尾巴"',
  '"A keeps generating, fills all 12 · right claims new blocks only as old ones fill — waste is at most the last block\'s tail"'),
 ('"B 完成离开 · 左：留下 20 格的空洞；右：3 块归还池子，立刻可复用"',
  '"B finishes · left: a 20-cell hole remains; right: 3 blocks return to the pool, instantly reusable"'),
 ('"请求 D 到达，需要 24 格 · 左：空闲共 36 格，最大连续只有 20 → 分配失败 ✕；右：6 块散落各处，成功"',
  '"Request D arrives needing 24 · left: 36 free but only 20 contiguous → allocation fails ✕; right: 6 scattered blocks, success"'),
 ('"结局 · 同样的流量：左侧利用率 20/64 ≈ 31%，右侧 44/64 ≈ 69% —— 省出的显存全变成更大的 batch"',
  '"Finale · same traffic: left utilization 20/64 ≈ 31%, right 44/64 ≈ 69% — the saved memory all becomes bigger batches"'),
 # cb
 ('"静态 batching · 整批进整批出"', '"Static batching · whole batch in, whole batch out"'),
 ('"Continuous batching · 逐 step 换人"', '"Continuous batching · swap per step"'),
 ("'<div class=\"cb-row\"><span class=\"cb-lab\">槽位 ' + (r + 1)", "'<div class=\"cb-row\"><span class=\"cb-lab\">Slot ' + (r + 1)"),
 ('"槽位利用率 "', '"Slot utilization "'),
 ('" · 全部完成 ✓（第 15 步）"', '" · all done ✓ (step 15)"'),
 ('"step 5 · 上：最短的请求已完成，槽位开始空转等整批；下：完成者立即下车，队列中的请求（蓝）补位"',
  '"step 5 · top: shortest request done, its slot idles awaiting the batch; bottom: finishers leave, queued requests (teal) board"'),
 ('"step 12 · 上：整批终于结束，第二批才能上车；下：第二批早就在跑了"',
  '"step 12 · top: the batch finally ends, batch 2 may board; bottom: batch 2 has long been running"'),
 ('"step 15 · 下方已全部完成；上方还要拖到第 20 步"',
  '"step 15 · bottom fully done; top drags on to step 20"'),
 ('"结局 · 同样 8 个请求：静态 20 步 / 利用率 66%，continuous 15 步 / 利用率 88%"',
  '"Finale · same 8 requests: static 20 steps / 66% utilization, continuous 15 steps / 88%"'),
 # prefix
 ('物理块池', 'Physical pool'),
 ('[["请求 1", "写周报"], ["请求 2", "改 bug"], ["请求 3", "查文档"]]', '[["Req 1", "report"], ["Req 2", "fix bug"], ["Req 3", "docs"]]'),
 ('"算 4 块"', '"computed 4"'),
 ('"只算 1 块"', '"computed 1"'),
 ('"请求 1 到达 · 3 块 system prompt 没有缓存，完整 prefill（金色 = 真实计算）"',
  '"Request 1 arrives · the system prompt\'s 3 blocks aren\'t cached; full prefill (gold = real compute)"'),
 ('"请求 1 · 写满的块按「前缀累积哈希」登记入池：P0、P1、P2 已缓存"',
  '"Request 1 · filled blocks register by cumulative prefix hash: P0, P1, P2 now cached"'),
 ('"请求 2 到达 · 逐块查哈希：3 块全部命中！页表直接指向 P0-P2，引用计数 +1"',
  '"Request 2 arrives · block-by-block lookup: all 3 hit! Page table points at P0-P2, refcount +1"'),
 ('"请求 2 · prefill 从第一个未命中的块开始 —— 只需计算自己的问题部分，TTFT 大幅下降"',
  '"Request 2 · prefill starts at the first miss — only its own question computes; TTFT plummets"'),
 ('"请求 3 · 同样命中。物理显存里 system prompt 只存在一份，被 3 个请求共享"',
  '"Request 3 · hits likewise. One physical copy of the system prompt, shared by 3 requests"'),
 ('"结局 · 9 块前缀的计算量只算了 3 块；命中条件是严格前缀匹配 —— 别把时间戳放在 prompt 开头"',
  '"Finale · 9 prefix blocks computed as 3; hits require strict prefix match — never put timestamps at the prompt\'s start"'),
 # sd
 ('var CTX = ["它", "把"];', 'var CTX = ["It", "keeps"];'),
 ('var DRAFT = ["KV", "cache", "连续", "存储"];', 'var DRAFT = ["KV", "cache", "contiguous", "always"];'),
 ('fix.textContent = "分页";', 'fix.textContent = "paged";'),
 ('"已确认序列「它 把」· 目标：让一次大模型前向产出不止 1 个 token"',
  '"Confirmed sequence: It keeps · goal: more than 1 token per big-model forward pass"'),
 ('"起草者猜第 1 个：「KV」 —— 小模型 / EAGLE 头 / n-gram，成本可忽略"',
  '"Drafter guesses #1: KV — small model / EAGLE head / n-gram; negligible cost"'),
 ('"起草者猜第 2 个：「cache」"', '"Drafter guesses #2: cache"'),
 ('"起草者猜第 3 个：「连续」"', '"Drafter guesses #3: contiguous"'),
 ('"起草者猜第 4 个：「存储」· 4 个草稿就绪"', '"Drafter guesses #4: always · 4 drafts ready"'),
 ('"目标大模型一次前向，并行算出 4 个位置的真实分布 —— decode 是 memory-bound，多算几个位置几乎免费"',
  '"One target-model forward pass computes all 4 positions\' true distributions — decode is memory-bound, extra positions nearly free"'),
 ('"位置 1、2 · 以概率 min(1, p/q) 接受 ✓✓"', '"Positions 1, 2 · accepted with prob min(1, p/q) ✓✓"'),
 ('"位置 3 · 拒绝「连续」→ 从修正分布 (p−q)₊ 采样出「分页」；其后的草稿作废"',
  '"Position 3 · contiguous rejected → sampled paged from the residual (p−q)₊; later drafts discarded"'),
 ('"本轮收获 3 个 token（2 接受 + 1 修正），只花了 1 次大模型前向 · 分布与直接采样严格相同"',
  '"Harvest: 3 tokens (2 accepted + 1 correction) for one forward pass · distribution exactly matches direct sampling"'),
 # term groups
 ('var TERM_GROUPS = { hw: "硬件与体系结构", ml: "模型与算法", sys: "系统与工程", ops: "运维与生态" };',
  'var TERM_GROUPS = { hw: "Hardware & Architecture", ml: "Models & Algorithms", sys: "Systems & Engineering", ops: "Operations & Ecosystem" };'),
]

for old, new in R:
    if old not in script:
        print("MISS:", old[:60]); sys.exit(1)
    script = script.replace(old, new)

# ---- replace the TERMS array wholesale ----
terms_en = open(os.path.join(EN_DIR, "terms_en.js"), encoding="utf-8").read()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms_en.rstrip(), script, count=1, flags=re.S)
assert n == 1, "TERMS block not replaced"

# ---- flip language constant (nav/lang logic is now embedded in the source script) ----
script = script.replace('SELF_LANG = "zh"', 'SELF_LANG = "en"')

# leftover CJK check in script
cjk = re.findall(r"[一-鿿]{2,}[^\n]{0,30}", script)
if cjk:
    print("WARN remaining CJK in script:", cjk[:10])

# ---- fixed UI (translated) ----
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

# ---- assemble ----
parts = []
for i in range(7):
    parts.append(open(os.path.join(EN_DIR, "body-%d.html" % i), encoding="utf-8").read())
body = "\n".join(parts) + "\n</main>\n</div>\n"

out = ("<title>vLLM Study Guide · From User to Source-Level Expert</title>\n"
       + css1 + "\n\n" + body + fixedui + "\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "vllm-en.html"), "w", encoding="utf-8").write(out)
print("en.html written:", len(out), "bytes")

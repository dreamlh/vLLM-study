#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble sglang-en.html from sglang.html skeleton + EN bodies + JS string translation."""
import re, os, sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ROOT, "sglang.html"), encoding="utf-8").read()

css_all = re.findall(r"<style>.*?</style>", src, re.S)
assert len(css_all) == 2
css1, css2 = css_all
script = re.search(r"<script>.*?</script>", src, re.S).group(0)

def rep(s, old, new, what=""):
    if old not in s:
        print("MISS:", (what or old)[:80]); sys.exit(1)
    return s.replace(old, new)

R = [
 # generic UI
 ('"重播"', '"Replay"'), ('"暂停"', '"Pause"'), ('"继续"', '"Resume"'),
 ('"再点一次确认"', '"Click again to confirm"'),
 ('"# SGLang 学习笔记"', '"# SGLang Study Notes"'),
 ('"> 由 SGLang 学习指南导出"', '"> Exported from the SGLang study guide"'),
 ('"### 笔记"', '"### Notes"'),
 ('"### 行内评论"', '"### Inline comments"'),
 ('"- **引文**：" + c.text', '"- **Quote**: " + c.text'),
 ('"  - **评论**：" + c.comment', '"  - **Comment**: " + c.comment'),
 ('"## 其他页面的评论"', '"## Comments on other pages"'),
 ('点击「播放」开始', 'Press Play to start'),
 ('SELF_LANG = "zh"', 'SELF_LANG = "en"'),
 # chapter titles
 ('''  var CH_TITLES = {
    c1: "第 1 章 · 定位与上手", c2: "第 2 章 · RadixAttention", c3: "第 3 章 · 调度与执行",
    c4: "第 4 章 · 前端 DSL", c5: "第 5 章 · 源码结构", c6: "第 6 章 · 大规模与生态"
  };''',
  '''  var CH_TITLES = {
    c1: "Chapter 1 · Positioning", c2: "Chapter 2 · RadixAttention", c3: "Chapter 3 · Scheduling & Execution",
    c4: "Chapter 4 · The Frontend DSL", c5: "Chapter 5 · Source Structure", c6: "Chapter 6 · Scale & Ecosystem"
  };'''),
 ('var TERM_GROUPS = { sgl: "SGLang 核心概念", ml: "模型与算法", sys: "系统与工程", eco: "生态与背景" };',
  'var TERM_GROUPS = { sgl: "SGLang Core Concepts", ml: "Models & Algorithms", sys: "Systems & Engineering", eco: "Ecosystem & Background" };'),
 # radix anim
 ('"「你是天气助手…」"', '"\\"You are a weather bot…\\""'),
 ('"「北京明天天气」"', '"\\"Beijing tmrw wx\\""'),
 ('"「追问：后天呢」"', '"\\"Follow-up: day after?\\""'),
 ('"「上海今天有雨吗」"', '"\\"Shanghai today rain?\\""'),
 ('"「有雨吗」"', '"\\"rain?\\""'),
 ('"「限行吗」"', '"\\"traffic ban?\\""'),
 ('"「上海今天」"', '"\\"Shanghai today\\""'),
 ('共享节点服务请求数', 'Requests sharing the node'),
 ('缓存命中 token', 'Cache-hit tokens'),
 ('"请求 1「天气助手 + 北京明天天气」· 树是空的，全部 miss —— 完整 prefill，算完把两段挂进树"',
  '"Request 1 (weather bot + Beijing tmrw) · empty tree, all miss — full prefill, both spans inserted after"'),
 ('"请求 2「天气助手 + 上海今天有雨吗」· 沿树最长前缀匹配：system 段命中（48 token 免算），只算自己的问题"',
  '"Request 2 (weather bot + Shanghai rain?) · longest-prefix match: system span HITS (48 tokens free), only its question computes"'),
 ('"请求 3 是多轮追问 · 命中两层（system + 上一轮），任意深度复用 —— 多轮对话就是沿树加深"',
  '"Request 3 is a follow-up turn · two levels hit (system + last turn): any-depth reuse — multi-turn chat = descending the tree"'),
 ('"请求 4「上海今天限行吗」· 失配发生在边中间 → 节点分裂：「上海今天」成为公共父节点 —— token 级粒度的来源"',
  "\"Request 4 (Shanghai traffic ban?) · mismatch lands mid-edge → node split: \\\"Shanghai today\\\" becomes the shared parent — where token granularity comes from\""),
 ('"显存吃紧 · LRU 逐出：ref=0 且最久未用的叶子被释放；被共享的内部节点（ref>0）天然受保护"',
  '"Memory tightens · LRU eviction: the ref=0, least-recent leaf is freed; shared internal nodes (ref>0) are protected by construction"'),
 ('"结局 · 一份 system KV 服务了 4 条请求，152 个 token 免于重算 —— 这就是树版前缀缓存"',
  '"Finale · one system KV served 4 requests; 152 tokens never recomputed — the tree-shaped prefix cache"'),
 # csched anim
 ('FCFS 到达序', 'FCFS arrivals'),
 ('LPM 重排后', 'LPM reordered'),
 ('FCFS 命中<', 'FCFS hits<'),
 ('LPM 命中<', 'LPM hits<'),
 ('"设定 · A 组共享前缀 P1，B 组共享前缀 P2；显存只装得下一种前缀的缓存"',
  "\"Setup · the A requests share prefix P1, the B requests share P2; memory fits only one prefix cache\""),
 ('badge("f-A1", false, "算 P1"); narr.textContent = "FCFS · A1 到达：P1 入缓存（首算不算失误）";',
  'badge("f-A1", false, "compute P1"); narr.textContent = "FCFS · A1 arrives: P1 enters the cache (first compute, no foul)";'),
 ('badge("f-B1", false, "挤掉 P1"); narr.textContent = "FCFS · B1 到达：P2 入缓存，P1 被逐出";',
  'badge("f-B1", false, "evicts P1"); narr.textContent = "FCFS · B1 arrives: P2 enters, P1 gets evicted";'),
 ('badge("f-A2", false, "重算!"); narr.textContent = "FCFS · A2 到达：P1 已被逐出 → 白白重算";',
  'badge("f-A2", false, "recompute!"); narr.textContent = "FCFS · A2 arrives: P1 already gone → wasted recompute";'),
 ('badge("f-B2", false, "重算!");', 'badge("f-B2", false, "recompute!");'),
 ('"FCFS · B2 同样扑空 —— 交错执行让缓存来回失效，命中 0"',
  '"FCFS · B2 whiffs too — interleaving thrashes the cache back and forth: zero hits"'),
 ('badge("l-A1", false, "算 P1"); narr.textContent = "LPM 重排 · 相同前缀扎堆：A1 先算 P1";',
  'badge("l-A1", false, "compute P1"); narr.textContent = "LPM reorder · same prefixes cluster: A1 computes P1 first";'),
 ('badge("l-A2", true, "命中 ✓");', 'badge("l-A2", true, "HIT ✓");'),
 ('"LPM · A2 紧随其后 —— P1 还热着，直接命中"',
  '"LPM · A2 follows immediately — P1 still warm, direct hit"'),
 ('badge("l-B1", false, "算 P2"); narr.textContent = "LPM · 切到 B 组：P2 入缓存（此时 P1 已服务完，逐出无伤）";',
  'badge("l-B1", false, "compute P2"); narr.textContent = "LPM · switch to the B group: P2 enters (P1 is done serving, eviction is harmless now)";'),
 ('badge("l-B2", true, "命中 ✓");', 'badge("l-B2", true, "HIT ✓");'),
 ('"LPM · B2 命中 —— 同样 4 条请求，重算从 2 次降到 0 次"',
  '"LPM · B2 hits — same 4 requests, recomputes drop from 2 to 0"'),
 ('"结局 · 调度器「看着树」排队，把命运从到达顺序手里夺了回来；公平性由等待老化兜底"',
  '"Finale · the scheduler queues with the tree in view, taking fate back from arrival order; aging backstops fairness"'),
 # jumpf anim
 ('{ id: "g1", txt: "小", kind: "gen", naive: 1 }', '{ id: "g1", txt: "Mi", kind: "gen", naive: 1 }'),
 ('{ id: "g2", txt: "明", kind: "gen", naive: 1 }', '{ id: "g2", txt: "ng", kind: "gen", naive: 1 }'),
 ('jump-forward 前向次数', 'jump-forward passes'),
 ('逐 token 前向次数', 'token-by-token passes'),
 ("'FSM 断定开头必然是 {\"name\": \" → 整段直接写入序列，0 次前向（逐 token 则要 5 步）'",
  "'The FSM knows the opening must be {\"name\": \" → whole span written at once, 0 passes (5 if token-by-token)'"),
 ('"「name」的值需要模型决策 → 正常前向生成"', '"The value of name needs a real decision → normal forward pass"'),
 ('"继续生成值的第 2 个 token"', '"Second token of the value"'),
 ("'FSM 又确定了 \", \"age\":  → 再跳一段'", "'The FSM is certain again: \", \"age\":  → another jump'"),
 ('"数字部分由模型生成"', '"Digits are the model\'s call"'),
 ('"数字第 2 位"', '"Second digit"'),
 ('"收尾的 } 也是注定的 → 跳过"', '"The closing } is fated too → skipped"'),
 ('"结局 · 4 次前向 vs 逐 token 的 14 次 ≈ 3.5×，且格式合法性 100% —— 骨架越重的 JSON 赚得越多"',
  '"Finale · 4 passes vs 14 token-by-token ≈ 3.5×, with 100% format validity — the heavier the JSON skeleton, the bigger the win"'),
]
for old, new in R:
    script = rep(script, old, new)

terms = open(os.path.join(D, "terms-en.js"), encoding="utf-8").read().rstrip()
script, n = re.subn(r"var TERMS = \[.*?\n  \];", terms, script, count=1, flags=re.S)
assert n == 1

cjk = re.findall(r"[一-鿿]{2,}", re.sub(r"/\*.*?\*/", "", script, flags=re.S))
if cjk:
    print("WARN remaining CJK in script:", cjk[:12])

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

parts = [open(os.path.join(D, "en-%d.html" % i), encoding="utf-8").read() for i in range(7)]
body = "\n".join(parts) + "\n</main>\n</div>\n"
out = ("<title>SGLang Study Guide · The Tree-Shaped Answer</title>\n"
       + css1 + "\n\n" + body + fixedui + "\n" + css2 + "\n\n" + script + "\n")
open(os.path.join(ROOT, "sglang-en.html"), "w", encoding="utf-8").write(out)
print("sglang-en.html written:", len(out.encode("utf-8")), "bytes")

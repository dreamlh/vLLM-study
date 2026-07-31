# LLM 推理学习中心 · LLM Inference Study Hub

四套按同一标准制作的大模型推理引擎深度学习指南（中英双语）：**vLLM · SGLang · TensorRT-LLM · llama.cpp**。

Four deep-dive study guides for LLM inference engines, built to one standard, in Chinese and English.

**在线阅读 / Live site**: https://zihan-zhang.net/vLLM-study/（亦可经 https://dreamlh.github.io/vLLM-study/ 访问）

## 内容 / Contents

| 页面 | 中文 | English |
|---|---|---|
| 学习中心（入口） | [index.html](index.html) | [en.html](en.html) |
| vLLM 指南（6 章） | [vllm.html](vllm.html) | [vllm-en.html](vllm-en.html) |
| SGLang 指南（6 章） | [sglang.html](sglang.html) | [sglang-en.html](sglang-en.html) |
| TensorRT-LLM 指南（5 章） | [trtllm.html](trtllm.html) | [trtllm-en.html](trtllm-en.html) |
| llama.cpp 指南（5 章） | [llamacpp.html](llamacpp.html) | [llamacpp-en.html](llamacpp-en.html) |

## 特性 / Features

- **11 个交互动画**：PagedAttention 分页对比、continuous batching、prefix caching、投机解码、RadixAttention 基数树、cache-aware 调度、jump-forward 解码、tactic 调优赛马、块量化打包、-ngl 层级 offload 等
- **20+ 张原创 SVG 图**：GPU 体系结构、请求生命周期、并行通信、生态栈等
- **~110 条术语悬停解释** + 各指南附录术语表
- **学习工具**：章节清单进度、章末笔记、划词行内评论、Markdown 一键导出（数据保存在本机浏览器 localStorage，各指南独立存储）
- **界面**：深/浅色主题、中英双语切换、可收起侧边栏、门户进度聚合

## 本地使用 / Local usage

纯静态站，零依赖——直接双击任意 `.html` 文件即可，或：

```bash
python3 -m http.server 8000   # 然后访问 http://localhost:8000
```

## 目录结构 / Layout

- 根目录 10 个 `.html`：全部自包含（内联 CSS/JS，无外部依赖）
- `build/`：英文版组装脚本与正文分片（中文版为源，英文版由 `build_en.py` 从骨架 + 分片生成）、`patch_ui.py`（UI 补丁，幂等）

## 版本基准 / Baseline

内容基准 2026-07：vLLM v0.26（V1 引擎）、SGLang v0.5、TensorRT-LLM 1.x（PyTorch 后端默认）、llama.cpp 滚动主线。核心机制长期稳定，具体参数以各项目当版本文档为准。

---

*Generated with [Claude Code](https://claude.com/claude-code)*

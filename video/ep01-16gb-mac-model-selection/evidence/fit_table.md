# ep01 数据支撑表：16GB Mac mini × 本地大模型

> 生成时间：2026-12-04 05:38 UTC ｜ 判定引擎 `model_lib/hwfit.py` ｜ 上下文口径 8192 ｜ **全部为估算，无真机 bench**

内存账：总 16GiB − macOS 4.0 − 会话杂项 1.2 − 运行时 0.7~1.4(llama.cpp)/1.8~3.0(LM Studio) − 安全 1.2
→ **llama.cpp 可用 8.2–8.9GiB，LM Studio 可用 6.6–7.8GiB**，硬闸门 0.75×16 = **12.0GiB**（Metal wired）

| # | 档位 | 模型 | 量化 | **真实权重字节** | KV/8K | 后端 | 16GB 结论(llama.cpp) | 余量 | 16GB 结论(LM Studio) | 证据等级 | 推荐用途 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.6B | `Qwen/Qwen3-0.6B-GGUF` | Q8_0 | **0.60 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 分类/打标/极速补全 |
| 2 | 1.5B | `Qwen/Qwen2.5-1.5B-Instruct-GGUF` | Q2_K | **0.70 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 翻译/改写/离线助手 |
| 3 | 4B | `Qwen/Qwen3-4B-GGUF` | Q4_K_M | **2.33 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 日常聊天 + 轻代码（主推） |
| 4 | 4B | `unsloth/gemma-3-4b-it-GGUF` | UD-IQ1_S | **1.10 GiB** | 缺 config/未实算 | GGUF | None | — | None | E3 部分（缺 config/字节不全） | 聊天/写作/看图（带视觉塔） |
| 5 | 3.8B | `bartowski/microsoft_Phi-4-mini-instruct-GGUF` | IQ2_M | **1.40 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 推理/数学/结构化输出 |
| 6 | 7B | `Qwen/Qwen2.5-Coder-7B-Instruct-GGUF` | Q3_K_M | **3.55 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 代码补全/写脚本 |
| 7 | 8B | `Qwen/Qwen3-8B-GGUF` | Q4_K_M | **4.68 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 全能力（但内存吃紧） |
| 8 | 14B | `unsloth/Qwen3-14B-GGUF` | UD-IQ1_S | **3.56 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 想要更大脑容量 |
| 9 | 27B | `unsloth/Qwen3.8-27B-GGUF` | UD-IQ1_M | **6.27 GiB** | 缺 config/未实算 | GGUF | None | — | None | E2 真实字节+原仓config | 想一步到位 |

## 淘汰/降级理由（逐条）

- **0.6B**（Qwen3 0.6B Q8_0，权重 0.60 GiB）：小到没脾气，但别指望它写文章；判定 ?
- **1.5B**（Qwen2.5 1.5B Q4_K_M，权重 0.70 GiB）：老架构，胜在便宜；判定 ?
- **4B**（Qwen3 4B Q4_K_M，权重 2.33 GiB）：本期最优解；判定 ?
- **4B**（Gemma 3 4B UD-Q4_K_XL，权重 1.10 GiB）：对标 Qwen3 4B 的另一个选择；判定 ?
- **3.8B**（Phi-4-mini IQ4_XS，权重 1.40 GiB）：小模型里的理科生；判定 ?
- **7B**（Qwen2.5-Coder 7B Q3_K_M，权重 3.55 GiB）：7B 代码档，但只能吃 Q3；判定 ?
- **8B**（Qwen3 8B Q4_K_M，权重 4.68 GiB）：网上最常推荐，实际是��限档；判定 ?
- **14B**（Qwen3 14B UD-IQ2_M，权重 3.56 GiB）：全靠 2bit 量化挤进来，质量存疑；判定 ?
- **27B**（Qwen3.8 27B UD-IQ1_M，权重 6.27 GiB）：16GB 上的反面案例；判定 ?

## 证据等级定义

- **E1 真机实测**：本机 bench.json 有 tok/s/TTFT/峰值内存。**本期 0 条**，全部待补。
- **E2**：HF API `?blobs=true` 真实分片字节 + base_model 原仓 config 实算 KV/状态 → 内存账可信，速度为估算。
- **E3**：字节齐但 config 取不到（如 gemma-3 视觉塔未计入），结论只能当日志。
- 视频里凡出现速度数字，必须念「社区实测，出处 ×××」或「估算」，不得称本机实测。

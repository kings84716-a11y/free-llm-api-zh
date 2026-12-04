# EP01 决策树摘要（16/24/32/48GB × 4K/8K/32K × 三后端）

> 生成 2026-12-04T06:18:20Z ｜ 判定引擎 `model_lib/hwfit.py::fit_one` ｜ 全部 `needs_verify=true`

## 一张总表：给定内存 × 上下文，各用途该装哪个（llama.cpp）

| 内存 | 上下文 | 聊天/写作 | 写代码 | 看图 | 数学/结构化 | 离线隐私 |
|---|---|---|---|---|---|---|
| 16GB | 4K | 14B Q3_K_M（+4.0G） | 7B Q4_K_M（+4.4G） | 4B Q3_K_M（+5.8G） | 4B Q4_K_M（+5.3G） | 14B Q3_K_M（+4.0G） |
| 16GB | 8K | 4B Q4_K_M（+4.8G） | 7B Q4_K_M（+4.2G） | 4B Q3_K_M（+5.3G） | 4B Q4_K_M（+4.8G） | 4B Q4_K_M（+4.8G） |
| 16GB | 32K | 1.5B Q4_K_M（+6.6G） | 1.5B Q4_K_M（+6.6G） | 4B Q3_K_M ⚠️只能凑合（+2.1G） | 0.6B Q8_0（+4.1G） | —（没有能当主力的档） |
| 24GB | 4K | 27B UD-IQ3_XXS（+6.4G） | 8B Q4_K_M（+8.9G） | 4B Q3_K_M（+11.7G） | 4B Q4_K_M（+11.2G） | 27B UD-IQ3_XXS（+6.4G） |
| 24GB | 8K | 27B UD-IQ3_XXS（+6.2G） | 8B Q4_K_M（+8.3G） | 4B Q3_K_M（+11.2G） | 4B Q4_K_M（+10.7G） | 27B UD-IQ3_XXS（+6.2G） |
| 24GB | 32K | 27B UD-IQ3_XXS（+4.7G） | 8B Q4_K_M（+4.9G） | 4B Q3_K_M（+8.0G） | 4B Q4_K_M（+7.3G） | 27B UD-IQ3_XXS（+4.7G） |
| 32GB | 4K | 27B UD-IQ3_XXS（+13.4G） | 8B Q4_K_M（+15.9G） | 4B Q3_K_M（+18.7G） | 4B Q4_K_M（+18.2G） | 27B UD-IQ3_XXS（+13.4G） |
| 32GB | 8K | 27B UD-IQ3_XXS（+13.2G） | 8B Q4_K_M（+15.3G） | 4B Q3_K_M（+18.2G） | 4B Q4_K_M（+17.6G） | 27B UD-IQ3_XXS（+13.2G） |
| 32GB | 32K | 27B UD-IQ3_XXS（+11.7G） | 8B Q4_K_M（+11.9G） | 4B Q3_K_M（+15.0G） | 4B Q4_K_M（+14.3G） | 27B UD-IQ3_XXS（+11.7G） |
| 48GB | 4K | 27B UD-IQ3_XXS（+28.4G） | 8B Q4_K_M（+30.9G） | 4B Q3_K_M（+33.7G） | 4B Q4_K_M（+33.2G） | 27B UD-IQ3_XXS（+28.4G） |
| 48GB | 8K | 27B UD-IQ3_XXS（+28.2G） | 8B Q4_K_M（+30.3G） | 4B Q3_K_M（+33.2G） | 4B Q4_K_M（+32.6G） | 27B UD-IQ3_XXS（+28.2G） |
| 48GB | 32K | 27B UD-IQ3_XXS（+26.7G） | 8B Q4_K_M（+26.9G） | 4B Q3_K_M（+30.0G） | 4B Q4_K_M（+29.3G） | 27B UD-IQ3_XXS（+26.7G） |

> 同一台机器换后端（LM Studio 运行时多 1.6–2.4GiB）会整档往下掉，见下表。

| 后端 | 内存 | 4K | 8K | 32K |
|---|---|---|---|---|
| llama.cpp | 16GB | 14B Q3_K_M（可当日常主力, +4.01G） | 4B Q4_K_M（可当日常主力, +4.22G） | 1.5B Q4_K_M（可当日常主力, +6.62G） |
| llama.cpp | 24GB | 27B UD-IQ3_XXS（可当日常主力, +6.41G） | 27B UD-IQ3_XXS（可当日常主力, +6.16G） | 27B UD-IQ3_XXS（可当日常主力, +4.66G） |
| llama.cpp | 32GB | 27B UD-IQ3_XXS（可当日常主力, +13.41G） | 27B UD-IQ3_XXS（可当日常主力, +13.16G） | 27B UD-IQ3_XXS（可当日常主力, +11.66G） |
| llama.cpp | 48GB | 27B UD-IQ3_XXS（可当日常主力, +28.41G） | 27B UD-IQ3_XXS（可当日常主力, +28.16G） | 27B UD-IQ3_XXS（可当日常主力, +26.66G） |
| lmstudio | 16GB | 1.5B Q4_K_M（可当日常主力, +4.20G） | 1.5B Q4_K_M（可当日常主力, +4.20G） | 1.5B Q4_K_M（可当日常主力, +5.02G） |
| lmstudio | 24GB | 27B UD-IQ3_XXS（可当日常主力, +4.81G） | 27B UD-IQ3_XXS（可当日常主力, +4.56G） | 4B Q4_K_M（可当日常主力, +7.20G） |
| lmstudio | 32GB | 27B UD-IQ3_XXS（可当日常主力, +11.81G） | 27B UD-IQ3_XXS（可当日常主力, +11.56G） | 27B UD-IQ3_XXS（可当日常主力, +10.06G） |
| lmstudio | 48GB | 27B UD-IQ3_XXS（可当日常主力, +26.81G） | 27B UD-IQ3_XXS（可当日常主力, +26.56G） | 27B UD-IQ3_XXS（可当日常主力, +25.06G） |
| mlx-lm | 16GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 24GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 32GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 48GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |

## 16GB 重点：8K 上下文下的用途分层（llama.cpp）

| 用途 | 首选 | 判定 | 余量 | 证据 | 说明 |
|---|---|---|---|---|---|
| 聊天 / 写作 / 翻译 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |
| 写代码 / 补全 / 改脚本 | 7B Q4_K_M | smooth | +4.22 GiB | E2_config_file |  |
| 看图 / 截图问答 | 4B Q3_K_M | smooth | +5.27 GiB | E3_partial |  |
| 数学 / 结构化输出 / 表单提取 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |
| 离线 / 隐私数据 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |

## 16GB / llama.cpp / 8K：逐模型内存账

| 模型 | 量化 | 权重 | KV@8K | 余量 | 判定 | 证据 |
|---|---|---|---|---|---|---|
| 1.5B Q4_K_M | Q4_K_M | 0.70 | 0.22 | +7.28 | 🟢 流畅干活 | E2_config_file |
| 0.6B Q8_0 | Q8_0 | 0.60 | 0.88 | +6.73 | 🟢 流畅干活 | E2_config_file |
| 3.8B Q3_K_M | Q3_K_M | 1.40 | 1.00 | +5.80 | 🟢 流畅干活 | E2_config_file |
| 4B Q3_K_M | Q3_K_M | 1.10 | 1.06 | +5.27 | 🟢 流畅干活 | E3_partial |
| 4B Q4_K_M | Q4_K_M | 2.33 | 1.12 | +4.75 | 🟢 流畅干活 | E2_config_file |
| 7B Q4_K_M | Q4_K_M | 3.55 | 0.44 | +4.22 | 🟢 流畅干活 | E2_config_file |
| 14B Q3_K_M | Q3_K_M | 3.56 | 1.25 | +3.38 | 🟡 能跑但慢 | E2_config_file |
| 8B Q4_K_M | Q4_K_M | 4.68 | 1.12 | +2.39 | 🟡 能跑但慢 | E2_config_file |
| 27B UD-IQ3_XXS | UD-IQ3_XXS | 6.27 | 0.50 | +0.26 | 🟠 只能演示 | E2_config_file |

## 风险清单（16GB）

- 16GB 的 Metal 可 wired 上限 ≈12GiB（0.75×16，社区实测 recommendedMaxWorkingSetSize=12713MB 印证）。超过就不报错而是疯狂换页——所以必须留 ≥4GiB 余量给系统和你的浏览器。

## 速度数据：只有 C 级，无 E1

| ID | 数字 | 出处 |
|---|---|---|
| C5 | Qwen3-4B Q4_K_M 在 M4 16GB MacBook Air 上 33.4 tok/s 生成、355.8 tok/s 读提示（llama.cpp b11960） | https://llamaperf.com/gpu/m4-16gb |
| C1 | Qwen2.5-3B-Instruct Q4_K_M 在 M4 16GB Mac mini 上 47.37 tok/s（llama-bench tg128） | https://picklog.cc/blog/local-llm-mac-mini-16gb |
| C2 | Llama-3.1-8B-Instruct Q4_K_M 在 M4 16GB Mac mini 上 20.95 tok/s；8K RSS 6.14GB，32K 起 swap 0.95GiB | https://picklog.cc/blog/llama-3-1-8b-mac-mini-m4 |
| C5 | Qwen3-8B 4bit 在 M4 16GB 上中位 16.6 tok/s（llamaperf，37 份报告） | https://llamaperf.com/gpu/m4-16gb |
| C4 | 7B Q4_0 在 M4 10 核 GPU 上 TG 24.11 tok/s（llama.cpp discussion #4167） | https://github.com/ggml-org/llama.cpp/discussions/4167 |

**本机 16GB Mac mini 的 E1 实测为 0 条**：视频里出现 tok/s 必须念「社区实测，出处 ×××」，不得称本机实测。

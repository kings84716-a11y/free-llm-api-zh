# EP01 决策树摘要（16/24/32/48GB × 4K/8K/32K × 三后端）

> 生成 2026-12-04T06:35:18Z ｜ 判定引擎 `model_lib/hwfit.py::fit_one` ｜ 全部 `needs_verify=true`

## 口径：24GB 拍摄机，按 16GB 预算测

> **视频服务 16GB 用户，所以拍摄机（24GB）不能拿物理余量跑模型。**
> 每个候选先过 16GB 预算闸门：超限 = 不加载，并录下拒绝原因；预算内才装、才测。
> 证据等级是 `E1_limited_budget_sim`（受限实测），**不是** 16GB 物理机实测。

**预算公式**：16 GiB − (macOS + 日常 App 基线) − 后端运行时 − KV/上下文 − 安全余量 = 权重上限

| 档位 | 16GB 预算（heavy 设计假设） | 说明 |
|---|---|---|
| llama.cpp / 8K | 6.7 GiB | 系统 4.0 + 日常App 1.5 + 杂项 1.2 + 运行时 1.4 + 安全 1.2 |
| llama.cpp / 32K | 6.7 GiB | 系统 4.0 + 日常App 1.5 + 杂项 1.2 + 运行时 1.4 + 安全 1.2 |
| LM Studio / 8K | 5.1 GiB | 系统 4.0 + 日常App 1.5 + 杂项 1.2 + 运行时 3.0 + 安全 1.2 |

> 上下文两档（8K / 32K）用的是**同一套预算**，差别在 KV：KV 计入「权重 + KV + 状态」而不占预算额度，所以 32K 的拒绝更多来自总量超限。Metal wired 闸门按 16 算 = **12.0 GiB**（不是 24GB 的 18GiB）。

## 一张总表：给定内存 × 上下文，各用途该装哪个（llama.cpp）

| 内存 | 上下文 | 聊天/写作 | 写代码 | 看图 | 数学/结构化 | 离线隐私 |
|---|---|---|---|---|---|---|
| 16GB | 4K | 4B Q4_K_M（+5.3G） | 4B Q4_K_M（+5.3G） | 4B Q3_K_M（+4.9G） | 4B Q4_K_M（+5.3G） | 4B Q4_K_M（+5.3G） |
| 16GB | 8K | 4B Q4_K_M（+4.8G） | 4B Q4_K_M（+4.8G） | 4B Q3_K_M（+4.4G） | 4B Q4_K_M（+4.8G） | 4B Q4_K_M（+4.8G） |
| 16GB | 32K | 1.5B Q4_K_M（+6.3G） | 1.5B Q4_K_M（+6.3G） | 1.5B Q4_K_M（+6.3G） | 0.6B Q8_0（+4.1G） | 1.5B Q4_K_M（+6.3G） |
| 24GB | 4K | 8B Q4_K_M（+8.9G） | 8B Q4_K_M（+8.9G） | 4B Q3_K_M（+10.8G） | 4B Q4_K_M（+11.2G） | 8B Q4_K_M（+8.9G） |
| 24GB | 8K | 8B Q4_K_M（+8.3G） | 8B Q4_K_M（+8.3G） | 4B Q3_K_M（+10.3G） | 4B Q4_K_M（+10.7G） | 8B Q4_K_M（+8.3G） |
| 24GB | 32K | 8B Q4_K_M（+4.9G） | 8B Q4_K_M（+4.9G） | 4B Q3_K_M（+7.1G） | 4B Q4_K_M（+7.3G） | 8B Q4_K_M（+4.9G） |
| 32GB | 4K | 8B Q4_K_M（+15.9G） | 8B Q4_K_M（+15.9G） | 4B Q3_K_M（+17.8G） | 4B Q4_K_M（+18.2G） | 8B Q4_K_M（+15.9G） |
| 32GB | 8K | 8B Q4_K_M（+15.3G） | 8B Q4_K_M（+15.3G） | 4B Q3_K_M（+17.3G） | 4B Q4_K_M（+17.6G） | 8B Q4_K_M（+15.3G） |
| 32GB | 32K | 8B Q4_K_M（+11.9G） | 8B Q4_K_M（+11.9G） | 4B Q3_K_M（+14.1G） | 4B Q4_K_M（+14.3G） | 8B Q4_K_M（+11.9G） |
| 48GB | 4K | 8B Q4_K_M（+30.9G） | 8B Q4_K_M（+30.9G） | 4B Q3_K_M（+32.8G） | 4B Q4_K_M（+33.2G） | 8B Q4_K_M（+30.9G） |
| 48GB | 8K | 8B Q4_K_M（+30.3G） | 8B Q4_K_M（+30.3G） | 4B Q3_K_M（+32.3G） | 4B Q4_K_M（+32.6G） | 8B Q4_K_M（+30.3G） |
| 48GB | 32K | 8B Q4_K_M（+26.9G） | 8B Q4_K_M（+26.9G） | 4B Q3_K_M（+29.1G） | 4B Q4_K_M（+29.3G） | 8B Q4_K_M（+26.9G） |

> 同一台机器换后端（LM Studio 运行时多 1.6–2.4GiB）会整档往下掉，见下表。

| 后端 | 内存 | 4K | 8K | 32K |
|---|---|---|---|---|
| llama.cpp | 16GB | 4B Q4_K_M（可当日常主力, +5.31G） | 4B Q4_K_M（可当日常主力, +4.75G） | 1.5B Q4_K_M（可当日常主力, +6.28G） |
| llama.cpp | 24GB | 8B Q4_K_M（可当日常主力, +6.66G） | 8B Q4_K_M（可当日常主力, +6.03G） | 8B Q4_K_M（可当日常主力, +4.92G） |
| llama.cpp | 32GB | 8B Q4_K_M（可当日常主力, +9.49G） | 8B Q4_K_M（可当日常主力, +9.24G） | 8B Q4_K_M（可当日常主力, +7.74G） |
| llama.cpp | 48GB | 8B Q4_K_M（可当日常主力, +24.49G） | 8B Q4_K_M（可当日常主力, +24.24G） | 8B Q4_K_M（可当日常主力, +22.74G） |
| lmstudio | 16GB | 1.5B Q4_K_M（可当日常主力, +4.13G） | 1.5B Q4_K_M（可当日常主力, +5.34G） | 1.5B Q4_K_M（可当日常主力, +4.68G） |
| lmstudio | 24GB | 8B Q4_K_M（可当日常主力, +5.06G） | 8B Q4_K_M（可当日常主力, +4.43G） | 4B Q4_K_M（可当日常主力, +5.67G） |
| lmstudio | 32GB | 8B Q4_K_M（可当日常主力, +7.89G） | 8B Q4_K_M（可当日常主力, +7.64G） | 8B Q4_K_M（可当日常主力, +6.14G） |
| lmstudio | 48GB | 8B Q4_K_M（可当日常主力, +22.89G） | 8B Q4_K_M（可当日常主力, +22.64G） | 8B Q4_K_M（可当日常主力, +21.14G） |
| mlx-lm | 16GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 24GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 32GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |
| mlx-lm | 48GB | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） | n/a（候选是 GGUF 仓） |

## 16GB 重点：8K 上下文下的用途分层（llama.cpp）

| 用途 | 首选 | 判定 | 余量 | 证据 | 说明 |
|---|---|---|---|---|---|
| 聊天 / 写作 / 翻译 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |
| 写代码 / 补全 / 改脚本 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |
| 看图 / 截图问答 | 4B Q3_K_M | smooth | +4.41 GiB | E3_partial |  |
| 数学 / 结构化输出 / 表单提取 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |
| 离线 / 隐私数据 | 4B Q4_K_M | smooth | +4.75 GiB | E2_config_file |  |

## 16GB / llama.cpp / 8K：逐模型内存账 + 预算闸门结果

> 预算：总 16.0 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2 = **权重上限 6.70 GiB**；Metal wired（0.75×16）= **12.0 GiB**

| 模型 | 量化 | 权重 | KV@8K | 合计 | 闸门 | 判定 | 证据 |
|---|---|---|---|---|---|---|---|
| 1.5B Q4_K_M | Q4_K_M | 1.04 | 0.22 | 1.26 | ✅ 放行 | 🟢 流畅干活 | E2_config_file |
| 0.6B Q8_0 | Q8_0 | 0.60 | 0.88 | 1.48 | ✅ 放行 | 🟢 流畅干活 | E2_config_file |
| 3.8B Q3_K_M | Q3_K_M | 1.97 | 1.00 | 2.97 | ✅ 放行 | 🟢 流畅干活 | E2_config_file |
| 4B Q4_K_M | Q4_K_M | 2.33 | 1.12 | 3.45 | ✅ 放行 | 🟢 流畅干活 | E2_config_file |
| 4B Q3_K_M | Q3_K_M | 1.95 | 1.06 | 3.78 | ✅ 放行 | 🟢 流畅干活 | E3_partial |
| 8B Q4_K_M | Q4_K_M | 4.68 | 1.12 | 5.80 | ✅ 放行 | 🟡 能跑但慢 | E2_config_file |
| 14B Q3_K_M | Q3_K_M | 6.82 | 1.25 | 8.07 | ⛔ 拒绝（over_budget） | 🟠 只能演示 | E2_config_file |
| 7B Q4_K_M | Q4_K_M | 8.72 | 0.44 | 9.16 | ⛔ 拒绝（over_budget） | 🟤 只能 SSD offload（体验级） | E2_config_file |
| 27B UD-IQ3_XXS | UD-IQ3_XXS | 10.18 | 0.50 | 11.86 | ⛔ 拒绝（over_budget） | 🟤 只能 SSD offload（体验级） | E2_config_file |

> ⛔ 拒绝 = 真机测试时**不加载**，并把这个拒绝原因直接做成画面素材。

## 16GB / llama.cpp / 32K：同两档对比

| 模型 | 量化 | 权重 | KV@32K | 合计 | 闸门 | 判定 |
|---|---|---|---|---|---|---|
| 1.5B Q4_K_M | Q4_K_M | 1.04 | 0.88 | 1.92 | ✅ 放行 | 🟢 流畅干活 |
| 0.6B Q8_0 | Q8_0 | 0.60 | 3.50 | 4.10 | ✅ 放行 | 🟢 流畅干活 |
| 3.8B Q3_K_M | Q3_K_M | 1.97 | 4.00 | 5.97 | ✅ 放行 | 🟡 能跑但慢 |
| 4B Q4_K_M | Q4_K_M | 2.33 | 4.50 | 6.83 | ⛔ 拒绝（over_budget） | 🟠 只能演示 |
| 4B Q3_K_M | Q3_K_M | 1.95 | 4.25 | 6.97 | ⛔ 拒绝（over_budget） | 🟠 只能演示 |
| 8B Q4_K_M | Q4_K_M | 4.68 | 4.50 | 9.18 | ⛔ 拒绝（over_budget） | 🟤 只能 SSD offload（体验级） |
| 7B Q4_K_M | Q4_K_M | 8.72 | 1.75 | 10.47 | ⛔ 拒绝（over_budget） | 🟤 只能 SSD offload（体验级） |
| 14B Q3_K_M | Q3_K_M | 6.82 | 5.00 | 11.82 | ⛔ 拒绝（over_budget） | 🟤 只能 SSD offload（体验级） |
| 27B UD-IQ3_XXS | UD-IQ3_XXS | 10.18 | 2.00 | 13.36 | ⛔ 拒绝（over_metal_wired） | 🟤 只能 SSD offload（体验级） |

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

**本机 16GB 物理机实测为 0 条**：视频里出现 tok/s 必须念「社区实测，出处 ×××」，不得称本机实测；24GB 机按 16GB 预算跑出来的读数只能叫「受限实测」。

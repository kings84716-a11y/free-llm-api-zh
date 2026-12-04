# EP01 · 你的 Mac 到底能跑哪个本地模型？（16GB 预算主线）

> **定位：选型教程 / 决策工具**，不是模型清单，也不是「别装 9B」的劝退片。
>
> 主线三问：**我的 Mac 能不能跑？该装哪个？怎么验证它真的适合我？**

## 口径（最重要，改之前先读）

我们只有一台 **24GB Mac mini**，但视频服务的是 **16GB 用户**。
所以这台机器在本期的角色不是「24GB 对照机」，而是 **16GB 预算的试验台**：

```
物理内存 24GB  ─┐
                ├─→  不参与预算计算
预算档   16GB  ─┘    ↓
16 − (macOS + 日常App 基线) − 后端运行时 − KV/上下文 − 安全余量 = 模型权重上限
```

- 每个候选模型**先过预算闸门**：超限 = **直接不加载**，并录下拒绝原因（这是证据，不是失败）。
- 预算内才安装/加载，同时记录 RSS / swap / 内存压力 / tok/s / 首 token。
- Metal wired 闸门按 **0.75 × 16 = 12.0 GiB** 算——**不是**按物理 24GB 算的 18 GiB。

**做不到的事（别吹）**：macOS 没有 cgroups，Apple Silicon 上 `ulimit -v/-m` 被内核拒绝，
所以没有任何办法「把 24GB 机器变成 16GB 机器」。能做的是**预算守门 + 真机观测 + 压力反应模拟**。

## 证据等级

| 等级 | 含义 | 本期状态 |
|---|---|---|
| `E1_measured` | **16GB 物理机**上跑出来的 tok/s / 峰值内存 | **0 条**（等真 16GB 机器） |
| `E1_limited_budget_sim` | 24GB 拍摄机**按 16GB 预算守门**后跑出来的真机读数 | 目标等级，拍摄后产生 |
| `E2_config_file` | HF 真实字节 + 原仓 config 实算（只有账，没有本机读数） | 当前全部结论 |
| `E3_partial` | 缺量化档 / KV 参数 / 原仓 config → 可信度低 | Gemma 3 视觉档 |
| `C` | 社区一手实测（带 URL），非本机 | 所有速度数字 |

**表述红线**：
- ✅「24GB 机器按 16GB 预算测试」「受限实测」「预算内实测」
- ❌「16GB 真机实测」「模拟出一台 16GB Mac」「把内存限制到 16GB」

## 文件地图

| 文件 | 作用 |
|---|---|
| `model_picker_guide.md` | **5 步决策法教程**（发布用长文，含预算公式与检查清单） |
| `budget_gate.py` | **16GB 预算闸门**：算预算、逐模型判定放行/拒绝并给人话原因 |
| `plan_16gb_sim.py` | **真机测试流程**：`collect / gate / run / pressure-test / check` |
| `build_decision_tree.py` | 生成 `evidence/decision_tree.{json,md}` 与指南数据 |
| `evidence/decision_tree.json` | 决策树：4 内存 × 3 上下文 × 3 后端 = 36 分支 + 16GB 闸门计划 |
| `evidence/decision_tree.md` | 可读摘要（含 16GB 闸门通过的模型与拒绝理由） |
| `storyboard_vertical.json` | 上一轮竖屏分镜（18 场景，已被 round2 取代） |
| `narration_script.md` | 上一轮中文旁白稿（数字来源对照表仍有效） |
| `live_shot_list.json` | 真机素材清单：G1 闸门（必拍）/ G2 预算内实测 / G3 24GB 全余量 / D 16GB 物理机缺口 |
| `publish_kit.md` | 标题 / 封面 / 简介 / 标签 / 60s 剪辑点 / 发布红线 |
| `evidence/fit_table.json` | 权重字节与逐模型内存账（hwfit 实算） |
| `evidence/external_perf_ledger.json` | 社区速度数据台账（C 级，带 URL） |
| `competitor_breakdown.md` | 13 个竞品拆解（抄什么 / 躲什么） |
| **`competitor_breakdown_round2.md`** | **第二轮：15 个样本「怎么拍怎么剪」——章节节奏、画面形态、证据等级与限制** |
| **`video_blueprint_round2.md`** | **逐镜头蓝图（15 镜 / 5:40，时间码来自 edge-tts 实测）** |
| **`shot_execution_checklist.md`** | **Mac 侧录屏执行清单（G1/G2/G3 组、每镜头录多久、失败怎么留）** |
| **`visual_budget_disclosure.md`** | **24GB 物理机按 16GB 预算测试的视觉方案（防误认成 16GB 机器）** |
| `storyboard_vertical_round2.json` | 第二轮分镜（下游做图/做片的唯一数据源） |
| `cards_round2/*.png` | 声明卡 / 内存账瀑布图 / 闸门拒绝卡（最小可用版，已目检） |
| `evidence/round2/samples.json` | 15 个样本的结构化数据（含证据等级） |
| `evidence/round2/budget_numbers.json` | 画面用预算数字（由 budget_gate 实算，勿手改） |

## 16GB 预算表（8K / llama.cpp / heavy）

| 项 | 值 |
|---|---|
| 总内存（预算档） | 16.0 GiB |
| macOS 系统常驻 | 4.0 |
| 日常 App（heavy） | 1.5 |
| 会话杂项 | 1.2 |
| 推理运行时（llama.cpp 取高值） | 1.4 |
| 安全余量 | 1.2 |
| **权重上限** | **6.70 GiB** |
| Metal wired 闸门（0.75×16） | 12.0 GiB |

同一模型换后端：**LM Studio 上限 5.10 GiB**（运行时 3.0），比 llama.cpp 少 1.6 GiB。
32K 上下文算术不变，但 KV 涨 4 倍 → 更多模型被拒。

## 16GB 闸门结果（8K / llama.cpp）

| 模型 | 量化 | 换算（权重+KV） | 闸门 |
|---|---|---|---|
| Qwen3 4B | Q4_K_M | 3.45 GiB | ✅ 放行（🟢 主力） |
| Qwen3 8B | Q4_K_M | 5.80 GiB | ✅ 放行（🟡 上限档） |
| Qwen3 14B | Q3_K_M | 8.07 GiB | ⛔ 拒绝 |
| Qwen2.5-Coder 7B | Q4_K_M | 9.16 GiB | ⛔ 拒绝 |
| Qwen3.8 27B | UD-IQ3_XXS | 11.86 GiB | ⛔ 拒绝 |

**目前没有任何一条是 16GB 物理机实测。** 视频里凡出现速度，必须念「社区实测 · 出处」。

## 真机测试流程（24GB 机器，16GB 预算）

```bash
cd ~/free-api-hub/video/ep01-16gb-mac-model-selection

# 1) 量基线（替换设计假设；Mac 上跑，heavy 负载下量两次取一致值）
python3 plan_16gb_sim.py collect --out evidence/16gb_sim/baseline.json

# 2) 全部候选过闸门（8K / 32K 两档），超限的打印拒绝原因
python3 plan_16gb_sim.py gate --baseline evidence/16gb_sim/baseline.json

# 3) 只加载放行的模型，采 RSS / swap / 压力 / tok/s / 首 token
python3 plan_16gb_sim.py run --file ./models/Qwen3-4B-Q4_K_M.gguf --kv-kib 144 \
    --ctx 8192,32768 --baseline evidence/16gb_sim/baseline.json

# 4) 校验记录完整性（缺列的不能当证据）
python3 plan_16gb_sim.py check

# 5) 可选：warn 级压力反应模拟（只证明系统怎么反应，不是 16GB 证据）
python3 plan_16gb_sim.py pressure-test --seconds 20
```

每条 `run` 记录必带：`evidence_level=E1_limited_budget_sim`、
`evidence_limits=[host_is_larger_than_budget, not_a_16gb_physical_machine]`、`gates`、`baseline_source`。

## 复现 / 校验

```bash
# 重新算决策树（只调 model_lib/hwfit.py + budget_gate.py，不手算）
python3 video/ep01-16gb-mac-model-selection/build_decision_tree.py

# 单模型 / 全部候选过 16GB 闸门
python3 video/ep01-16gb-mac-model-selection/budget_gate.py --candidates video/ep01-16gb-mac-model-selection/evidence/fit_table.json

# 测口播时长（改稿后必跑，刷新时间码要配合脚本）
python3 video/ep01-16gb-mac-model-selection/measure_narration.py   # 需要 edge-tts

# ---- round2 视频蓝图链路（顺序不能颠倒）----
V=video/ep01-16gb-mac-model-selection
# 1) 测旁白真实时长（.venv-video 里有 edge-tts）
~/free-api-hub/.venv-video/bin/python $V/measure_narration_round2.py
# 2) 生成分镜 JSON（时间码/预算数字都从实算来，禁止手改）
python3 $V/build_storyboard_round2.py
# 3) 渲染人读版蓝图 + 三张关键卡
python3 $V/render_blueprint_round2.py
python3 $V/render_cards_round2.py
# 4) 一致性校验（24GB/16GB 标注、禁用表述、时间码、样本字段）
python3 $V/check_round2.py

# 校验：产出物一致性 + 预算闸门 + 35 项 hwfit 回归 + round2
python3 tests/test_ep01_assets.py
python3 tests/test_ep01_budget_gate.py
python3 tests/test_hwfit.py
python3 tests/test_ep01_round2.py
```

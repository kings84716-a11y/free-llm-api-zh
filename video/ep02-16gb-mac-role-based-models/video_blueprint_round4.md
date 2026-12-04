# EP02 · 16GB Mac 的真实常驻模型：按分工推荐（round4）

> 资产目录：`video/ep02-16gb-mac-role-based-models/`
> 机器可读源：`models_final.json`（名单）· `bench/tasks/*.json`（30 题）· `storyboard_round4.json`（分镜）
> 校验：`python3 check_round4.py`（名单/任务数/虚构实测/预算口径/反例 五类硬规则）
>
> **本集证据等级：E2（预算账）。本机实测条数：0。** 所有 pass / 质量分 / TTFT / tok/s 为 `pending`。

---

## 0. 这一集和 EP01 的区别

| | EP01 round3 | EP02 round4（本集） |
|---|---|---|
| 主线 | 五模型横评，谁最好用 | **16GB 真实常驻，按分工推荐** |
| 后端 | llama.cpp（GGUF） | **oMLX（MLX 仓）** |
| 预算 | 6.70 GiB | **7.30 GiB**（旧口径只用于对账） |
| 反例 | 14B 超预算 + Gemma 3（试装） | **14B 超预算 + Ornith 无 license**（性质完全不同） |
| 时长 | 横屏 6:34 | **竖屏 ~6:00** |

两套预算口径**不可混用**，理由见 §1。任何一张表同屏只能出现一套数，`check_round4.py` 会拦混用。

---

## 1. 预算口径（本集唯一判定依据）

```
oMLX heavy：16 − 系统 4.0 − 杂项 1.2 − 运行时 2.3 − 安全 1.2 = 7.30 GiB
```

- 运行时 2.3 取自 `model_lib/hwfit.RUNTIME_FIXED['omlx'] = (1.3, 2.3)` 的**上限**（保守）。
- 旧视频的 llama.cpp 口径：`16 − 4.0 − 日常App 1.5 − 1.2 − 1.4 − 1.2 = 6.70`，与 `budget_gate.load_baseline(None,'heavy')` 完全一致（已核）。
- 差值 **0.60 GiB**：主要是运行时固定开销（2.3 vs 1.4），旧口径另把日常 App 单列 1.5。
- **只算单独常驻**。同时装两个必然破账：M1 + M3 = 3.08 + 4.43 = **7.51 > 7.30**。所以「切换 = 卸载再加载」，不是共驻。
- 共同条件：ctx = 8K，单并发，thinking off。超过 8K 的 KV 增长不在本表。

---

## 2. 五个推荐格（按分工，不按大小）

| 格 | 分工 | 仓 | 权重 | KV@8K | 常驻 | 余量 | License |
|---|---|---|---|---|---|---|---|
| **M1** | 通用 / 中文 | `mlx-community/Qwen3.5-4B-MLX-4bit` | 2.83 | 0.25 | 3.08 | **+4.22** | Apache-2.0 |
| **M2** | 轻量高速 / 后台摘要 | `mlx-community/Qwen3.5-2B-MLX-4bit` | 1.60 | 0.09 | 1.70 | **+5.60** | Apache-2.0 |
| **M3** | 代码 | `mlx-community/Qwen2.5-Coder-7B-Instruct-4bit` | 3.99 | 0.44 | 4.43 | **+2.87** | Apache-2.0 |
| **M4** | Agent / 工具调用 | `mlx-community/Spark-X2.6-4B-OptiQ-4bit` | 2.83 | 1.12 | 3.96 | **+3.34** | Apache-2.0 |
| **M5** | 结构化 / 推理 | `rapid-mlx/Ling-3.0-tiny-MLX-4bit` | 4.14 | 0.21 | 4.35 | **+2.95** | MIT |

**本集唯一硬结论（不依赖 bench）**：

1. M1 是「只装一个」的默认格（余量最大且是通用格）。
2. M2 余量最大（5.60）但只适合后台活——**余量不是能力**。
3. M3、M5 余量不到 3 G，是代价最高的一格与权重最大的一格。
4. M4 与 M1 同为 4B 级字节量，**KV 差 4.5 倍**（1.12 vs 0.25），上下文一长它先吃紧。
5. M5 的参数量未确认 → 全片只说字节（4.14 G），不说「几 B」。

**没做的事**：谁更强、谁更快、谁更稳。这三件事要等 30 题同卷跑完。

---

## 3. 两个反例（性质必须分开讲）

### X1 `mlx-community/Qwen3-14B-4bit` — 超预算

- 常驻 ≈ 8.99 G（权重 8.09 + KV 0.90，粗拆）→ 余量 **−1.69 G**。
- 说法：「七点三零的账里差一点六九 G，按闸门不加载」。**是账不够，不是模型坏了。**
- 权重/KV 是 `resident − kv` 的粗拆，不是 HF 实拉读数 → 画面标「E2 粗拆」，别把 1.69 念成精确实测。

### X2 `ornith-ai/Ornith-1.5-9B-MLX-4bit` — 证据不足，**不是**超预算

- 常驻 ≈ 4.94 G（权重 4.73 + KV 0.21）→ 余量 **+2.36 G**，**装得下**。
- 划掉的理由只有一条：**HF 仓没有 license 字段**，org 是个人组织，无独立验证。
- 画面**必须**同屏出现「余量 +2.36 G」与「license 缺失」。禁止写成「跑不动 / 超预算」——那是另一件事。
- 证据等级 E3_partial。

---

## 4. 30 题任务集（`bench/tasks/`）

一条题一个 JSON，6 类 × 5 条，`taskset_version = ep02.2026.12.1`。改题必须升版本号，否则跨模型不可比。

| 类 | 代号 | 判分器 | 通过标准 |
|---|---|---|---|
| 中文邮件/总结 | `zh_mail` | 汉字数上限、关键词命中/禁用、行数、每行长度 | 命中 ≥ `min_checks` 条检查 |
| 代码生成+修 bug | `code` | 子进程跑预置 assert（`sys.executable -I`，超时 8s 判失败） | 入口函数存在 + 全测通过 |
| JSON/结构化 | `json` | 严格 JSON 解析（禁围栏）+ 最小 schema 子集 + 字段值 | 解析成功 + schema + 值 |
| 8K 长上下文 | `long` | 与 `facts.answer` 精确比对（容忍空白） | 完全一致且不超 160 字节 |
| 多轮指令 | `chat` | 逐轮约束（末轮 + 会话约束） | 保持第 1 轮格式约束 |
| 工具调用 | `tool` | `tool_calls` 名称 + 参数 JSON 校验；不该调用的题判「未调用 + 直接答」 | 名称与参数对上 |

要点：

- **8K 文档** `bench/tasks/needle.txt`（8272 字节，sha256 记在每题的 `checks.doc_sha256`）作为**独立 user 消息**投喂，避免被 system prompt 挤掉。
- 文档里的 needle 词（提级 / 风险： / 8531 / 延迟峰值）都做过**去重审计**：单一出现或明确可数，不看文档猜不出答案。
- 每题 `min_checks` 由生成器按「实际能产生的 check 数」自动收紧，不会出现永远判不过的题。
- 人工质量分 1–5（正确/完整/自然/不啰嗦）不在自动判分里，落盘到结果的 `quality` 字段；缺就是 `null`，评分卡标的 `quality_avg` 也是 `null`。

---

## 5. 跑批与评分卡

```
# 离线：只验证任务集可加载 + 判分器链路
python3 bench/run_bench.py --mode dry-run --out bench/results/dryrun.jsonl
# 离线 smoke：用标准答案把 30 题走一遍判分（产物 synthetic，评分卡拒收）
python3 bench/run_bench.py --mode dry-run --smoke-fake --out bench/results/dryrun_fake.jsonl

# 真机（Mac 上起 oMLX 的 OpenAI 兼容口后；本集默认不跑）
python3 bench/run_bench.py --mode live --endpoint http://127.0.0.1:8000/v1 \
    --slot M1 --model Qwen3.5-4B-MLX-4bit --out bench/results/M1_E1.jsonl

# 汇总（无真实结果 → 全 pending + 拒收清单）
python3 bench/build_scorecard.py
```

**评分卡的诚实机制**：

- `_meta.synthetic == true`、`mode != live`、文件名为 `dryrun*/fake*/smoke*` 的**一律拒收**，记进 `rejected`。
- 缺格写 `null` + `status: pending`，并在 `missing` 里列出「M1：0/30 题」。
- `error` 的题不计入分母也不当 0 分，单独计 `errors` 并标 `partial`。
- 内存/swap 本脚本不采集、不估，恒为 `null`（由 `plan_16gb_sim.py` 同口径采集）。

---

## 6. 分镜结构（`storyboard_round4.json`，12 镜 / 360 s 设计值）

| 镜 | 时间 | 内容 | 需要实测 |
|---|---|---|---|
| s0 | 0:00–0:16 | 钩子：别只装一个 | 否 |
| s1 | 0:16–0:46 | 预算账 7.30 + 旧口径 6.70 对账 | 否 |
| s2 | 0:46–1:26 | M1 通用/中文 | 否 |
| s3 | 1:26–1:56 | M2 余量最大≠能力最强 | 否 |
| s4 | 1:56–2:34 | M3 代码 + 余量代价 | 否 |
| s5 | 2:34–3:06 | M4 同 4B KV 差 4.5 倍 | 否 |
| s6 | 3:06–3:36 | M5 结构化/权重最大 | 否 |
| s7 | 3:36–4:06 | X1 14B 超预算 1.69 | 否 |
| s8 | 4:06–4:38 | X2 装得下但缺 license | 否 |
| s9 | 4:38–5:22 | 30 题同卷：全部待测 | 是（留 pending） |
| s10 | 5:22–5:45 | 场景→模型 收敛 | 否 |
| s11 | 5:45–6:00 | CTA + 证据声明 | 否 |

**全片只有 s9 依赖 bench**，且它现在**故意没有数字**：镜头设计就是「30 格全盖 pending 章」。等真机跑完，把 s9 换成真的分数镜，其余镜头不动。

---

## 7. 发布前红线（`check_round4.py` 逐条机器校验）

1. 名单必须 5 推荐 + 2 反例，repo 与模型逐一对应，字段齐（license/权重/KV/常驻/余量/证据级）。
2. 余量 = 7.30 − 常驻（容差 0.01）；每一格记账自洽。
3. 任务集 30 条、6 类各 5 条、ID 不重、版本号一致。
4. **无 bench 结果时**：分镜里不得出现任何 pass/tok-s/质量分数字；不得出现结果性动词（实测/跑过/测过/最快/最好/满分…）。
5. 预算口径：全片只出现 7.30；出现 6.70 时必须同屏写「旧口径 / 不可混用」。
6. X1 必须带负余量且被标 refuse；**X2 禁止**被标成 refuse/超预算，必须带 +2.36 余量与 license 缺失。
7. 评分卡若存在：必须由 `build_scorecard.py` 生成（带 `_generated_by`），且 `measured=false` 时所有分数为 `null`。

跑法：`python3 check_round4.py`（退出码 0 = 可以拿去配音；非 0 = 不许开拍/发布）。

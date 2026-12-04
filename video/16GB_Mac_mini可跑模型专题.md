# 16GB Mac mini 可跑模型专题 — 可执行方案 v1.0

> 定位修正的依据：**普通用户买 Mac mini 就是 16GB**（Apple 官网基础配置），我们手上的 24GB 是加配机。
> 原方案（`HF模型安装调试视频_方案.md`）第六节的硬件分工全部按 24GB 写，本专题是它的**低配分支**，
> 不是重复栏目：同一套「真装 + 真报错 + 真读数」方法论，换成用户真实拥有的机器口径。
> 事实基线（2026-12-03 本机实测核验）：`model_lib/modellib.db` 已 42 列、19 条模型入库；
> `model_lib/mac16.py`（新）+ `scripts/screen.py --mac16 / --pipeline`（新）已跑通，输出见第五节。

---

## 一、先定预算：16GB Mac mini 到底能拿出多少内存

这是整个专题的地基。**不能用模型文件大小判"能不能跑"** —— 文件只是权重，下面还有一整排要扣的东西。

### 1.1 统一内存的真实结构

```
16.0 GB 统一内存（内存与 GPU 共用同一块，没有独立显存）
 − 4.0G   macOS 自身常驻（Sonoma/Sequoia 基线，无 Chrome/无 Mail/无 Spotlight 索引在建）
 − 1.2G   会话杂项（终端 + 一个浏览器标签 + 小工具；开 Chrome 5-8 个标签再加 3-5G）
 − 0.8~1.6G 运行时固定开销（llama.cpp；见 1.3 表，ollama/mlx/omlx/LM Studio 各不相同）
 − 1.2G   安全余量（碎片、Electron 抖动、prefill 峰值无法精确预测）
 = 8.0~8.8G  ← 真正能给「权重 + KV cache」的额度
```

**为什么余量不能省**：统一内存一旦撞上限，macOS 不是"拒绝加载"，而是**压缩 + swap**。
技能实测：24GB 机上 swap 涨到 2.7-3.7GB 时速度靠 SSD 换页硬撑，**swap 一涨到阈值 tok/s 直接从 20 掉到 <1**。
所以"跑起来了"和"能干活"是两件事，中间隔着的就是这 1.2G。

**Metal 建议工作集 ≈ 0.75×RAM**（16GB ≈ 12G）是苹果给的软上限，超过就开始压缩。
它比 8G 宽，说明 **12G 不是目标，8G 才是**——12G 那档只是"能加载"，不是"能干活"。

### 1.2 KV cache 必须按 config.json 实算，不能用经验公式

原方案 2.3 的 `kv ≈ params_b × 0.06 GiB / 8K` 只适用 24GB 的保守估算，**在 16GB 上会给出方向都错的结论**。
2026-12-03 逐条读 config 实算的结果：

| 模型 | 架构 | 层数 | 吃 KV 的层 | fp16 KV | 8K | 16K | 32K | 128K |
|---|---|---|---|---|---|---|---|---|
| `AaravAggarwal/Vyom-9b`(qwen3_5 hybrid) | 3/4 层 linear_attention | 32 | **8** | 32 KiB/tok | 0.25G | 0.5G | 1.0G | 4.0G |
| `joykirat/TMin-27B`(qwen3_5 hybrid) | 3/4 层 linear | 64 | **16** | 64 KiB/tok | 0.5G | 1.0G | 2.0G | 8.0G |
| `openbmb/MiniCPM5-15B-A2.5B`(MoE) | 全注意力 | 28 | 28 | 28 KiB/tok | 0.22G | 0.44G | 0.88G | 3.5G |
| `Qwen/Qwen3-8B`(dense 标准) | **全注意力** | 36 | 36 | **144 KiB/tok** | **1.12G** | 2.25G | 4.5G | **18G** |

两个方向的错都被抓到了：
- 经验公式给 Vyom-9b 算 0.55G，**真值 0.19G → 高估 2.9 倍**（hybrid 只有 1/4 层吃 KV）；
- 经验公式给 Qwen3-8B 算 0.49G，**真值 1.12G → 低估 2.3 倍**（全注意力 dense）。

> **这是本专题最有价值的一条认知**：16GB 上能不能跑长上下文，**不看模型多大，看它是不是 hybrid 架构**。
> 27B 的 Qwen3.8 因为每 4 层只有 1 层吃 KV，32K 上下文只要 2G；8B 的 Qwen3-8B 反而要 4.5G。
> 观众一直被"参数越大越吃内存"误导，这一集能把账翻过来。

**两个实现坑（已写进代码，改脚本的人别再踩）**：
1. `Qwen3_5ForConditionalGeneration` 这类 wrapper 模型，**顶层没有 `num_hidden_layers`**，真超参在 `text_config` 里 → 只读顶层会静默拿到 `None`，KV 变 null，然后"推荐上下文"算不出来也不报错。
2. **GGUF/MLX 量化仓通常没有 config.json**。实测 `mradermacher/TMin-27B-GGUF`、`unsloth/Inkling-2-Mini-GGUF`、`Qwen/Qwen3-8B-GGUF` 全是 `Entry not found` → 必须回退到 `cardData.base_model` 的原仓取 config，否则 13 条里 6 条拿不到 KV。

### 1.3 运行时开销不是常数（同期对比）

| 运行路径 | 固定开销 | 16GB 可用（权重+KV） | 说明 |
|---|---|---|---|
| llama.cpp (`llama-server`) | 0.8-1.6G | **8.0-8.8G** | 最省，`-c` 越大 ComputeBuffer 越大，prefill 是临时峰值 |
| mlx-lm | 0.9-1.8G | 7.8-8.7G | Apple 原生，语言模型首选之一 |
| Ollama | 1.3-2.2G | **7.4-8.3G** | 自带 runner，比裸 llama.cpp 多吃 0.5-0.8G |
| oMLX | 1.3-2.3G | 7.3-8.2G | 多 hot cache 256-512MB + 内存护栏 |
| LM Studio | 1.8-3.0G | **6.6-7.8G** | Electron UI 很贵，16GB 机上明显吃亏 |

同一条命令 `python3 scripts/screen.py --mac16 --backend ollama` 就能重算，**视频里"换个软件跑不动了"是有账可算的，不是玄学**。

---

## 二、分级：四档 + 两个附加标记

分级只看两个东西：**内存余量**（硬约束）和 **实测速度/上下文**（软约束，没实测就只报内存档）。

| 档 | 条件 | 用户语义 | 视频结论句式 |
|---|---|---|---|
| 🟢 `smooth` **流畅干活** | 余量 ≥4G 且 ≥20 tok/s 且 4K prefill <60s 且上下文 ≥8K | 可以当日常助手 | 「16GB 上能干活，速度 X tok/s，Y 上下文」 |
| 🟡 `ok_slow` **能跑但慢** | 余量 ≥2G 且 ≥5 tok/s | 能用但会等 | 「能用，但长任务要有心理准备」 |
| 🟠 `demo` **只能演示** | 余量 1-2G | 拍个视频可以，别拿来干活 | 「能跑给你看，别指望它干活」 |
| 🔴 `no` **跑不动** | 权重+KV 超预算 / Metal 分配失败 / 余量 <1G 且无低档位可退 | — | 「白下 N G，直接放弃」 |

**附加标记**
- `demo2`：内存只够 Q4，**且仓库没有更低档位**（没有 IQ3/IQ2 可退）→ 升级到 `no`。判据：`quant_tiers` 里没有 ≤3.8G 的档位。实测 13 条里 `unsloth/Inkling-2-Mini-GGUF`（7.23G，余量仅 0.02G）就落这一档。
- `risky_16`（3-8G 权重、margin 1-4G 区间）：能装下，但**必须把内存压到 OS 建议线以下**。
  → 开跑前在画面上弹黄色**内存压力警告**，实测要采 `memory_pressure` 的 swapout 增长率判 red/amber/green 三色，不能只报一个 tok/s。

**已有平台的对照口径**（LM Studio / Ollama 的"fits in memory"是别家的算法，别抄）：
它们只算"权重 + 上下文 ≤ RAM"，不扣 OS 常驻、不扣安全余量、不区分 hybrid KV。
**LMS 说能跑、我们实测 OOM，这本身就是一集**——但结论必须是我们的实测，不能拿 LMS 的绿灯当背书。

---

## 三、运行路径：同一个模型，四套账

`mac16.routes()` 现在会把每条候选拆成四条路径，并给"最优路径"。这决定了专题的主线叙事。

| 路径 | 代表仓库 | 权重识别 | 16GB 适配特点 | 后端 |
|---|---|---|---|---|
| **GGUF** | `unsloth/*-GGUF`、`mradermacher/*-GGUF`、`bartowski/*` | 按 `Q*_*`/`IQ*` 文件名聚合多档位，多分片必须同档求和 | **首选**。档位最多，能一路降到 IQ2；但注意部分作者的最小档是残缺的（原方案已修 `clean_tiers`） | llama.cpp / Ollama / LM Studio |
| **MLX** | `mlx-community/*-MLX-*` | safetensors 总大小即权重，`-4bit/-6bit` 体现在目录名 | Apple 原生，速度好；但**没有多档位**，装不下就是装不下。实测 `Inkling-2-Mini-MLX-Affine` 22.6G → 16GB 上直接出局 | mlx-lm / oMLX |
| **CoreML / ANE** | `*anemll*`、`*-coreml` | 已 palettize 的包 | 走神经引擎，功耗最低、速度好；工具链坑最多（转换、per-token 延迟、上下文短） | CoreML / ANE |
| **原生 safetensors** | 原始权重仓（如 `Qwen/Qwen3.8-27B`） | 分片求和 = bf16 体积 | **一般不可用**：bf16 是 Q4 的近 2 倍。只能自己 `mlx_lm.convert` 转 4bit，或走 transformers（16GB 基本否决） | transformers / mlx-lm.convert |

**关键结论：一个模型"能不能跑"取决于走哪条路**。
例：`unsloth/Qwen3.8-27B-GGUF` 最小档 5.77G → 16GB 上是 `demo`；
而同一个模型的原始仓 `Qwen/Qwen3.8-27B` 是 51.7G bf16 → `no`（差 9 倍）。
**视频里"换个下载链接就能跑了"不是玄学，是路径选择。**

---

## 四、首批选题（从 19 条库 + 31 条监控候选中筛）

口径：16GB / llama.cpp / 8K 上下文。**全部 `needs_verify=True`，表格里的数字是"按文件大小 + config 实算的估算"，不是实测。**

| 优先级 | 模型 | 权重/路径 | 预算结论 | 集型 | 为什么做 |
|---|---|---|---|---|---|
| **P1** | `mradermacher/RAVO-VAD-9B-GGUF` | 3.65G / gguf（IQ4_XS，8 档位） | 🟢 smooth，余量 4.0G，KV 32 KiB/tok | 开篇「立信任」 | hybrid 9B + 视觉塔，**16GB 上少见的"能干活"档**；官方 GGUF、apache-2.0、8 个档位可现场演示"怎么选档位不踩坑" |
| **P2** | `mradermacher/Vyom-9b-GGUF` | 3.73G / gguf | 🟡 ok_slow，余量 3.92G | 「小模型值不值」 | 同基座家族，成本最低、下载最快；名字毫无信息（"Vyom 是什么"）天然钩子 |
| **P3** | `Qwen/Qwen3-8B-GGUF` | 4.68G / gguf（Q4_K_M） | 🟡 ok_slow，余量 2.2G，**144 KiB/tok**，舒服档仅 8K（16K 降到 🟠 demo、32K 直接 🔴） | **「上下文才是杀手」正片** | 对照组教材：同是 8B，全注意力在 32K 就要 4.5G KV。配 P1 一起讲清 hybrid vs dense，是全专题方法论核心 |
| **P4** | `unsloth/Qwen3.8-27B-GGUF` | 5.77G / gguf（最小档） | 🟠 demo，余量 1.63G，KV 64 KiB/tok | 「27B 塞进 16GB」极限集 | 热度 872 万下载/6112 赞，观众最爱看极限；实测它到底崩在哪里、4K 上下文能撑几轮 |
| **P5** | `prism-ml/Ternary-Bonsai-2.5-27B-GGUF` | 5.58G / gguf（三值量化） | 🟠 demo，余量 1.82G，峰值 7.78G，KV 64 KiB/tok / 舒服档 16K | 「三值量化是真香还是降智」 | 96 万下载，量化路线的新鲜点；质量损失必须实测对比，不能信宣传 |
| **P6** | `unsloth/Inkling-2-Mini-GGUF` | 7.23G / gguf | 🔴 no（余量 0.02G，**无低档位可退**） | 「只差 20MB 也跑不了」 | 515 万下载的爆款，正好示范 `demo2` 判据：**内存够看一眼、但没有降档逃生路线就是不行** |
| **P7** | `openbmb/MiniCPM5-15B-A2.5B-GGUF` | 8.49G / gguf | 🔴 no（**最接近能跑的一条**：只超 0.49G） | 「再省 0.5G 就能跑」极限调优集 | 教学价值最高：0.49G 的差距怎么抠回来（关 Chrome / 换 llama.cpp / `-c 2048` / KV 8bit）——成了就是"奇迹"，没成也讲清了余量的意义 |
| **P8** | `mlx-community/Inkling-2-Mini-MLX-Affine` | 22.6G / **mlx** | 🔴 no（超 15.3G） | 「运行路径选择题」 | 平衡 Mac 侧内容：同一模型 GGUF 7.23G vs MLX 22.6G，**差 3 倍**。讲清"MLX 不是万灵药，没有多档位就是硬伤" |

**淘汰不做的（附理由，防止回头又被问）**：
- `deepseek-ai/DeepSeek-V4.1-Flash-1017`（475G）、`MiniMaxAI/MiniMax-H3`（464G）、`nvidia/Nemotron-Labs-Image-30B-A3B`（124G）、`bartowski/Kolibri-1-GGUF`（14.96G 最小档）→ 差 1 个数量级以上，16GB 上连"演示"都做不到，做进来只会稀释栏目。
- 图像类（`Qwen-Image-2.1-Turbo` 2.3G、`MOSS-Image` 2.64G）：内存账 🟢 smooth，但**画图不是 16GB Mac mini 用户的主诉求**，且 ComfyUI 运行时本身就 2-4G，会把本来够的内存吃到贴边 → 放到第二季"16GB 能不能画图"单独做，不混在语言模型里。

**排期建议（4 周，每周 1 横 + 1 竖切）**：
W1 = P3（讲透上下文账，方法论地基）+ P2 竖切；
W2 = P1（开篇正面案例）+ P1/P2 双机对照竖切；
W3 = P4（27B 极限）+ P6（差 20MB 反面教材）；
W4 = P7（省 0.5G 调优）+ P5（三值量化质量）。
P8 放 W5 与 Mac 专属季合并。

---

## 五、筛选逻辑的落地改动（已跑通，非纸面）

### 5.1 新增文件

**`model_lib/mac16.py`**（新，~420 行）— 16GB 预算引擎：
- `budget(ram, backend)` → 逐项扣减，返回"权重+KV 可用额度"区间 + Metal 建议上限
- `kv_per_tok_bytes(cfg)` / `kv_gib(cfg, ctx, kv_bits)` → **按 config 实算**，含 hybrid `layer_types` 识别
- `grade(...)` → 四档分级 + 余量 + 峰值 + **按真 KV 表逐档给出"最高能跑/最舒服"上下文**
- `routes(rec)` → GGUF / MLX / CoreML / safetensors 四路径体积 + 最优路径
- `score_mac16(rec)` → 0-100 专项分（体积落在甜点区 / 路径丰富度 / 可信 org+许可 / 内存压力 / 教学密度 / 热度）
- `fetch_config(mid, base_id)` → 本仓取不到就回退 base_model（量化仓没 config 的坑）

**`video/16gb_pipeline.json`**（新）— 内存账 × 速度的合并视图数据源。**速度字段留 null，只允许 bench.json 实测或带 URL 的社区一手数据填入**，红线写在文件头的 `_红线` 段。

### 5.2 `scripts/screen.py` 改动

| 改动 | 说明 |
|---|---|
| `fit_mac16` 等 15 个新扁平列 | `fit_mac16 / mac16_peak_gib / mac16_margin_gib / mac16_reason / mac16_ctx_assumed / mac16_ctx_recommended / mac16_hybrid / mac16_kv_kib_per_tok / mac16_kv_source / mac16_route / mac16_weight_gib / mac16_score / mac16_needs_verify / mac16_kv_table / routes_json`；`db_init()` 用 `PRAGMA table_info` 幂等迁移，老库直接升级 |
| `mac16_score` 独立评分 | 原 `score` 答"值不值得做视频"，`mac16_score` 答"16GB 用户能不能用"，两套并存不互相污染 |
| `--mac16` 报告 | 按分级排序输出卡片，每张带预算账/峰值/余量/KV 来源/建议上下文/声明台账 |
| `--ram / --ctx / --backend` | 同一套逻辑换口径重算（`--backend ollama` 立刻看到"换软件就装不下"） |
| `--pipeline` | 内存账 × 速度合并视图，**速度缺失就明确打"尚无实测"** |
| 新表 `envs`、`claims` | 环境台账（16GB 真机 vs 24GB 限制模拟）+ 逐条声明台账（哪个数字、什么来源、有无实测） |
| `kv_budget()` 加警告注释 | 明写它只配 24GB 旧口径，16GB 一律走 `mac16.analyze()` |

### 5.3 已跑通的输出（真实执行结果）

```
$ python3 scripts/screen.py --mac16
16GB 预算(llama.cpp)：系统 4.0 + 杂项 1.2 + 运行时 0.8-1.6 + 安全 1.2
  → 权重+KV 可用 8.0-8.8G (Metal 建议上限 ≈12.0G)

👀 unsloth/MOSS-Image-SFT-GGUF        52 | 🟢 流畅干活  权重 2.64G 峰值 4.24G 余量 5.36G（无 config，KV 未实算）
· mradermacher/RAVO-VAD-9B-GGUF       41 | 🟢 流畅干活  权重 3.65G 峰值 5.6G  余量 4.0G  hybrid 32 KiB/tok 舒服档 32K
· Qwen/Qwen3-8B-GGUF                  49 | 🟡 能跑但慢  权重 4.68G 峰值 7.4G  余量 2.2G  全注意力 144 KiB/tok 舒服档 8K
· mradermacher/Vyom-9b-GGUF           36 | 🟡 能跑但慢  权重 3.73G 峰值 5.68G 余量 3.92G hybrid 32 KiB/tok 舒服档 8K
· unsloth/Qwen3.8-27B-GGUF            49 | 🟠 只能演示  权重 5.77G 峰值 7.97G 余量 1.63G hybrid 64 KiB/tok
· prism-ml/Ternary-Bonsai-2.5-27B     42 | 🟠 只能演示  权重 5.58G 峰值 7.78G 余量 1.82G hybrid 64 KiB/tok 舒服档 16K
· openbmb/MiniCPM5-15B-A2.5B-GGUF     32 | 🔴 跑不动    权重 8.49G 峰值 10.09G 余量 -0.49G（最接近能跑）
· unsloth/Inkling-2-Mini-GGUF         42 | 🔴 跑不动    权重 7.23G 峰值 9.58G 余量 0.02G（无低档位→demo2 升 no）
· mradermacher/TMin-27B-GGUF          29 | 🔴 跑不动    权重 10.31G 余量 -2.91G
· mlx-community/Inkling-2-Mini-MLX    29 | 🔴 跑不动    权重 22.6G 峰值 24.95G 余量 -15.35G（MLX 无多档位）
...
共 12 条（口径：16GB / llama.cpp / 8192）。**全部 needs_verify=True，未实测前不得写「实测」**

$ python3 scripts/screen.py --pipeline          # 内存账 × 速度（速度字段目前全 null = 尚无实测）
mradermacher/Vyom-9b-GGUF [IQ4_XS] 权重 3.73G → ok_slow（峰值 5.68G / 余量 3.92G）
   KV 表 4096:0.12G / 8192:0.25G / 16384:0.5G / 32768:1.0G  → 舒服档 8192
   16GB 上下文建议：舒服 8192 / 最高能跑 32768（按预算算，实测可能更低）
```

> ⚠️ 一个必须诚实说明的口径差：**同一模型在 `--mac16`（数据库预存）与 `--pipeline`（现算）里，
> "舒服档"可能差一档**（例：Qwen3-8B 在 DB 里是 8192、现算是 16384）。
> 原因是 `--ctx` 假定值不同（DB 默认按 8192 判余量，pipeline 条目自带 `ctx=8192/4096`），
> 跨过了"余量 ≥4G"的判定边界。**规则：以 `--pipeline` 现算为准**（它用真 KV 表逐档判 + 显式上下文），
> DB 里那列只用于同口径排序，不单独对外引用。
> 这条差异本身也要在视频里讲——"预算结论依赖你假定的上下文长度"，观众最容易在这里被误导。

---

## 六、防伪实测 SOP（**这一节是全专题能不能立住的关键**）

**事实前提**：我们手上只有 **24GB M4 Mac mini**，**没有 16GB 机器**。
所以任何"16GB 实测"字样，在拿到真机或社区一手数据之前，**一个字都不能出口**。

### 6.1 三级证据，逐级标注

| 级别 | 来源 | 画面必须怎么写 | 能不能叫"实测" |
|---|---|---|---|
| **A 级** | 16GB 真机（借/用户提供） | 「16GB Mac mini 真机实测」 | ✅ 可以 |
| **B 级** | 24GB 机限制到 16GB 等效 + 内存压力验证 | 「24GB 机限制到 16GB 等效环境（非真机）」+ 屏幕上有 `iogpu.wired_limit_mb` / 占位进程输出 | ✅ 可以，但**必须写出限制方法** |
| **C 级** | 社区一手数据（r/LocalLLaMA、GitHub issue 带 `system_profiler`、博主原始日志） | 「社区 16GB M4 实测，来源 <URL>，时间 <日期>」 | ⚠️ 只能说「社区数据交叉验证」，不能说「我实测」 |
| **D 级**（禁止） | 我们按文件大小推算、按 24GB 余量线性外推 | 「按文件大小与 config 估算」 | ❌ 一律不能说实测/能跑多少 tok/s |

### 6.2 B 级（等效机）构造：必须同时做两件事

**(A) 压 Metal 建议工作集**
```bash
# 先记录基线，改完必须核对真的生效了
memory_pressure | head -5 ; vm_stat | grep -E "free|swapouts"
sudo sysctl iogpu.wired_limit_mb=12288          # 24GB×0.51；等效 ~16GB×0.75
# 恢复：sudo sysctl iogpu.wired_limit_mb=0
```

**(B) 占位内存进程**（把 OS+杂项吃回 16GB 该有的比例，比只压 GPU 上限更接近真实）
```bash
# 24GB 机身，16GB 机要少 8G 可用 → 用 3 个 2.5G 的 python 进程吃掉 7.5G
for i in 1 2 3; do
  python3 -c "import time;b=bytearray(2_500_000_000);time.sleep(99999)" &
done
# 结束后必须 pkill -f "bytearray(2_500"
```

**然后必须留三项存证**（缺一项这次数据就作废）：
1. `system_profiler SPHardwareDataType | grep Memory`（证明物理 24GB，不是骗人）
2. `vm_stat` + `memory_pressure` 前后对照（证明压力真的接近 16GB 状态）
3. 期间 swap 增长曲线（`vm_stat` 每 10s 采一次，看 swapouts 增量 —— 这是"贴边"的客观证据）

### 6.3 C 级（社区数据）的准入清单

引用社区数据必须同时满足，缺一条不进片：
- [ ] 贴出**原始 URL**（不是二手转述、不是截图拼接）
- [ ] 环境写明：机型号（M1/M2/M4）/ 内存 / macOS 版本 / 后端与版本 / 量化文件名
- [ ] 有**具体数字**（tok/s、ttft、峰值内存），不是"很流畅"
- [ ] 有**时间**（同一模型不同版本速度差很多）
- [ ] 至少**两条独立来源互证**，否则只做"单一用户报告"标注

### 6.4 每条声明的记账规则（`claims` 表）

发布前把口播稿里**每一个数字**逐条落到 `claims` 表：

| claim | value | source | evidence_file | is_measured | needs_label |
|---|---|---|---|---|---|
| 16GB 上 Qwen3-8B 建议上下文 | 16384 | mac16 预算算 | video/16gb_pipeline.json | 0 | 1 |
| 实测解码速度 | 12.3 tok/s | bench.json | evidence/ep004/bench.json | 1 | 1（B级标注） |

闸门规则（沿原方案 P8 四问，加两条）：
1. 每个数字都有 JSON/日志出处？
2. 每个"成功"都真跑过？
3. license 说清楚？
4. 无违规内容？
5. **【新增】每条速度/内存数字的 `is_measured=0` 时，画面上必须出现"估算/估算自文件大小"字样？**
6. **【新增】`is_measured=1` 但 `source` 是 C 级社区数据时，画面必须出现来源 URL 与"非本机实测"？**

**任一条答不上来 → 不发布**。这是本专题唯一的硬红线。

### 6.5 每集必须出现的六项（缺一项这集不算完成）

1. **真实安装**：完整命令逐行出现在画面上（`hf download` / `brew install` / `pip install -r`）
2. **真实报错**：本集实际撞到的错误原文（不剪、不改写），配「错误 → 原因 → 修法」
3. **真实修复**：同一条命令重跑成功的日志
4. **资源占用**：峰值内存（`vm_stat`/`Activity Monitor` 截图）+ 峰值时可用余量
5. **速度**：prefill tok/s + decode tok/s（服务端 `usage.generation_tokens_per_second`，不要用墙钟掐表）
6. **上下文长度**：4K/8K/16K/32K 逐档能否跑通 + 每档 KV 实测增量；崩了就写崩在第几档

### 6.6 分镜必须有的两张"账"卡（沿用现有产线，新增两类证据图）

- **预算账卡**：`16 − 4.0 − 1.2 − 1.6 − 1.2 = 8.0G` 逐行出现（`mac16.fmt_budget_line()` 直接产出这一行）
- **证据标签卡**：右上角固定一个角标，三选一 —— `16GB 真机实测` / `24GB 限制模拟(方法见画)` / `社区数据(来源见画)`。**不允许无角标**。

---

## 七、执行 SOP（每集半天，含环境构造）

**每周日（20 分钟）**
1. `python3 scripts/screen.py --enrich --limit 30` → `--mac16` → 从 🟢/🟡 里挑 1 个正面 + 1 个 🔴 反面。
2. 填 `episodes` 一行（`status=选题`），`machine=mac16-sim`（除非拿到真机 → `mac16-real`）。
3. 选定后端（默认 llama.cpp），`--backend` 重算一遍，记下"换 Ollama 会怎样"（很多集的白送素材）。

**拍摄前（15 分钟）**
4. 构造 B 级等效环境（6.2 的 A+B），**存三项存证**。
5. `df -h` 确认磁盘 ≥ 模型×2.2；Mac 内盘余量 <6G 先清旧模型（技能实测坑）。
6. 记录基线：`vm_stat`、`memory_pressure`、`system_profiler SPHardwareDataType`。

**装机 → 实测（2-3 小时）**
7. `hf download <repo> --local-dir ~/models/...`，**记宣称大小 vs 实际落盘**（内容素材）。
8. 逐档 `-c` 起服务：4K → 8K → 16K → 32K，每档发一条真实长输出请求（**不要用短题测速度**，技能实测：短题被首 token 延迟淹没，10 tok/s vs 长输出 17 tok/s）。
9. 每档采：`usage.generation_tokens_per_second`、ttft、峰值内存、swap 增量。崩了记崩点。
10. 每条报错进 `errors` 表（signature/cause/fix），这是栏目唯一能累积的资产。
11. 恢复环境：`sudo sysctl iogpu.wired_limit_mb=0` + `pkill -f "bytearray(2_500"` + 确认 `vm_stat` 回来。

**出片（半天）**
12. 先把 S8 结论卡和「两张账卡」做出来（1 张图），确认每个数字都有出处，再展开分镜。
13. `storyboard_ep<N>.json` → `make_landscape.py`（横）+ `make_video.py`（竖切）。
14. 发布前六问（6.4），通过才发。

**每周上限**：1 横 + 1 竖切。别贪多 —— 每多一集多一次"内存账判错"的翻车风险，而本专题的立身之本就是账算得准。

---

## 八、已知未解决 / 下一步

| 项 | 状态 | 怎么解 |
|---|---|---|
| **没有 16GB 真机** | ⚠️ 全专题靠 B/C 级撑 | 优先借/租一台 M4 16GB 做首批 2 集真机；否则所有片头都挂"限制模拟"角标 |
| 速度数据全空 | ⚠️ `16gb_pipeline.json` 的 tok_s 全是 null | 只能等实跑或社区数据填；**不允许估算** |
| 无 config 的候选（图像类/部分镜像） | 5 条 `mac16_kv_source=missing` | 图像模型不适用 KV 表（CLIP/DiT 无 KV cache 概念）→ 单独一套判据，第二季再做 |
| `risky_16` 的 red/amber/green 阈值未定 | 待实测标定 | 先用 `swapouts` 每 10s 增量 >0 且持续 30s 判 amber；`memory_pressure` 报 critical 判 red |
| CoreML/ANE 路径未打通 | 只是列了路径 = None | 需要找 `anemll` 类仓库实测一次，否则这一格不开口 |
| 24GB→16GB 线性外推的风险 | 部分结论仍是外推（如 prefill 峰值） | 只在 B 级验证过的项上口播；外推项一律走 D 级话术 |

**最后一条，写在这里是为了将来有人接手时别再犯**：
`fit_mac16` 是**估算字段**，不是实测字段。任何报告、网页、视频引用它时，
只要 `mac16_needs_verify=1`，就必须带"按文件大小与 config 估算"字样。
把估算说成实测，是这个专题唯一会一次性赔掉全部信任的错。

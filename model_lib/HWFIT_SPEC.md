# Mac 硬件适配判定规范（hwfit 口径）

> 唯一权威实现：`model_lib/hwfit.py`。回归测试：`tests/test_hwfit.py`（35 项）。
> 本文是给人看的口径说明；代码与本文冲突时以代码+测试为准。

## 0. 为什么推翻旧口径

2026-12 之前监控推送用 `hf_watch_tg.py:size_hint()`：

```python
if is_moe and param <= 35:  verdict = "✅24GB可跑(推荐)"
```

这条把一个 35B-A3B MoE 全系判成"24GB 可跑"，包括
`mlx-community/Qwen4-35B-A3B-{3bit,4bit,6bit,oQ3e,oQ4e,oQ6e,*-text}` 共 9 个仓。
真实数据（HF tree API 累加）：

| 仓 | 真实权重 | 24GB 可用预算 | 结论 |
|---|---|---|---|
| 3bit-text | 22.65 GiB | 13.7 GiB | 🔴 跑不动 |
| 3bit | 23.49 GiB | 13.7 GiB | 🔴 跑不动 |
| 4bit-text | 29.11 GiB | 13.7 GiB | 🔴 跑不动 |
| oQ3e-mtp | 28.74 GiB | 13.7 GiB | 🔴 跑不动 |
| oQ6e-mtp | 45.37 GiB | 13.7 GiB | 🔴 跑不动 |

三条独立错因：
1. **参数量 ≠ 内存**。35B 就是 35B，稀疏激活只省算力，不省存储（全专家都要常驻）。
2. **只看"最小量化"**。24GB 机器真正该问的是"这套权重多少字节"，不是"能压到几位"。
3. **忽略隐形体量**。Qwen4 有 n-gram 预测嵌入（10M×2048，3bit 就占 ~8.3GiB）、
   fp32 的 SSM 状态、MTP 头、bf16 视觉塔。

## 1. 内存账（每档 × 每后端）

```
可用预算 = 总内存 − macOS − 会话杂项 − 运行时(取高值) − 安全余量
硬闸门   = 0.75 × 总内存（Metal wired 上限）−（权重 + KV + 状态）
```

| 档位 | macOS | 杂项 | 安全余量 | llama.cpp 可用 | LM Studio 可用 | MLX 可用 | wired |
|---|---|---|---|---|---|---|---|
| 16GB | 4.0 | 1.2 | 1.2 | **8.2** | **6.6** | **7.8** | 12.0 |
| 24GB | 5.5 | 1.5 | 1.5 | **14.1** | **12.5** | **13.7** | 18.0 |
| 32GB | 6.0 | 1.5 | 2.0 | **21.1** | **19.5** | **20.7** | 24.0 |
| 48GB | 6.5 | 1.5 | 2.5 | **36.1** | **34.5** | **35.7** | 36.0 |

16GB 两档与技能口径（llama.cpp 8.0–8.8 / LM Studio 6.6–7.8）一致，测试里锁死了这个区间。

## 2. 权重字节

- 来源：`GET /api/models/{id}?blobs=true` 的 `siblings[].size` 求和。
- **GGUF 必须按"一套完整分片"求和**。两种命名都要处理：
  - `X-UD-Q4_K_M-00001-of-00002.gguf`
  - `UD-Q4_K_M/X-UD-Q4_K_M-00002-of-00002.gguf`
  只按文件名分组会把第二片丢到别的组，最小档会算成一半（实测 10.73 vs 真实 20.81GiB）。
- 下列文件**不计入主权重**，但作为 `extra` 计入峰值：
  `mmproj-*.gguf`（视觉投影）、`MTP/` 下的 MTP 头、`engram/*`（n-gram 表）、
  `imatrix*`、`*.layout.json`、`tensor-types`。
- 相对最大档位 <12% 的单档视为残缺/校准文件丢弃；缺分片的档位标 `complete=false`。

## 3. 结构超参（base_model 原仓优先）

量化仓的 `config.json` 不可信，实测两个反例：
- `mlx-community/Qwen4-35B-A3B-oQ3e-mtp`：**删掉了** `mtp` / `mtp_num_hidden_layers`，也没写 `quantization`；
- `mlx-community/Qwen4-35B-A3B-3bit-text`：**声称**有 `image_token_id` 和 `vision_config`，
  实际是纯文本包（权重里没有 `vision_tower.*`）。

所以结构超参一律取 `cardData.base_model` → tags 里的 `base_model:*` 指向的原仓 config。
取不到原仓 → 降级 `E3_partial`，不给 ✅。

## 4. KV / 状态 / 隐形体量

**KV per token**（参数不全就返回 None，绝不拿 `params×0.06` 兜底）：

```
full_attention 层数（优先级从高到低）:
  1. layer_types 里数 "full_attention"
  2. full_attention_interval = N  → ceil(L/N)      # 实测 Qwen4: 40层/4 = 10 层
  3. local_layer_ids 非空        → L - len(local)  # 实测 Inkling-2: 24-20 = 4 层
  4. 都没有 → 全部按 full 算（保守）

普通 GQA/MHA: 2 × nfull × kv_heads × head_dim × 2B
MLA:          (kv_lora_rank + qk_rope_head_dim) × 2B × nfull
```

**必须单列的四项隐形体量**：

| 项 | 计算 | Qwen4-35B-A3B 实测值 |
|---|---|---|
| n-gram 预测嵌入 | `ngram_vocab_size_base × ple_embed_dim × bits` | 38.15GiB@bf16 / 10.73@4bit / 8.34@3bit / 6.0@2bit |
| SSM 状态 | conv + recurrent，**按 `mamba_ssm_dtype` 算字节** | 0.03GiB（float32，按 bf16 算会低估一半） |
| MTP 头 | 独立层数 × KV per token + 权重 | 1 层，+2.0 KiB/tok |
| vision tower | `depth × (4h² + 2h·inter) × 2B`，一般保持 bf16 | ~0.77GiB（不在 `-text` 包里加载） |

## 5. 结论与证据等级

| 结论 | 条件 |
|---|---|
| 🟢 smooth | 余量 ≥4GiB 且 wired 够 |
| 🟡 ok_slow | 余量 2–4GiB |
| 🟠 demo | 余量 <2GiB（含"只能单轮短上下文"） |
| 🟤 offload_only | 权重进得了 wired，但总预算不够 → SSD 专家 offload，速度掉 2–5 倍 |
| 🔴 no | 余量 <0 且权重超 wired（offload 也救不了），或权重本身超 wired |
| ❔ unknown | 拿不到权重字节 |

`not_applicable`：该模型没有对应后端的权重路径（MLX 仓不给 llama.cpp 结论，反之亦然）。

| 证据等级 | 含义 | needs_verify |
|---|---|---|
| `E1_measured` | 本机 bench 实测（peak RSS / tok/s） | False |
| `E2_config_file` | 真实字节 + 原仓 config（**估算上限**） | True |
| `E3_partial` | 缺量化档位 / KV 参数 / 原仓 config；结论封顶「只能演示」 | True |
| `E4_unknown` | 拿不到权重字节，不给任何 ✅ | True |

**任何 E2/E3/E4 结论都不得写成"实测"。** 推送文案必须同时给三档结论 + 证据等级 + 关键瓶颈，
禁止出现"24GB可跑"这类无明细表述（测试里有断言锁死）。

## 6. Qwen4-35B-A3B 系列结论（当前数据）

| 仓 | 权重 | 16GB | 24GB | 32GB | 48GB |
|---|---|---|---|---|---|
| `mlx-community/...-3bit-text` | 22.65 | 🔴 | 🔴 | 🟤 offload | 🟢 |
| `mlx-community/...-3bit` | 23.49 | 🔴 | 🔴 | 🟤 offload | 🟢 |
| `mradermacher/...-GGUF`（最小档） | 23.27 | 🔴 | 🔴 | 🟤 offload | 🟢 |
| `unsloth/...-GGUF`（UD-IQ1_M） | 19.81 | 🔴 | 🔴 | 🟤 offload | 🟢 |
| `mlx-community/...-4bit-text` | 29.11 | 🔴 | 🔴 | 🔴 | 🟢 |
| `mlx-community/...-oQ4e-mtp` | 32.80 | 🔴 | 🔴 | 🔴 | 🟡 |
| `unsloth/...-MLX-4bit` | 31.67 | 🔴 | 🔴 | 🔴 | 🟡 |
| `mlx-community/...-oQ3e-mtp` | 28.74 | 🔴 | 🔴 | 🔴 | 🟢 |
| `mlx-community/...-6bit-text` | 42.04 | 🔴 | 🔴 | 🔴 | 🔴 |
| `mlx-community/...-oQ6e-mtp` | 45.37 | 🔴 | 🔴 | 🔴 | 🔴 |
| `Qwen/...`（本体 bf16） | 105.84 | 🔴 | 🔴 | 🔴 | 🔴 |

**一句话**：Qwen4-35B-A3B 在 24GB Mac 上不存在可行档位；最省的 3bit-text 也要 22.65GiB，
32GB 只能靠 SSD offload 做体验级，48GB 才是全驻留的最低调。
（证据等级一律 `E2_config_file`，未做真机实测。）

## 7. 已知不能保证的事

- **全部是估算，没有真机实测**。没有 `bench.json`（peak RSS / tok/s）之前不得写"实测"。
- wired 上限用的是 `0.75 × RAM` 这个 Apple 建议工作集口径；不同 macOS 版本/机型
  实际 wired limit 会有偏差，mmap 页面计入 RSS 的方式也随框架而异。
- `full_attention_interval` / `local_layer_ids` / `layer_types` 三种写法都按语义推断，
  碰到从未见过的混合注意力变体（例如同时存在 sliding_window 且 KV 只存窗口）会偏保守（高估 KV）。
- MTP 头的权重按"每层 ~0.35GiB"估（同尺寸 1 层），实际随专家数变化；
  MTP 接受率只影响速度，不影响这个内存账。
- n-gram 嵌入按位宽标称值算；实际 GGUF 里这些张量的量化类型可能混合，误差在 ±15% 量级。
- SSD offload 的"掉 2–5 倍速度"是社区量级，没有在本机复现。
- HF API 429 限流时返回 `error=rate_limited` 并留空结论（不是判成"跑不动"），
  需要稍后重跑 `scripts/backfill_hwfit.py --only-missing`。

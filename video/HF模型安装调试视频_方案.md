# HF 新模型「安装·调试·排错」视频系列 — 可执行方案 v1.0

> 事实基线（2026-12-03 实测核验）：
> - 监控 cron `7840777bbfdb`（`hf_watch_tg.py`，no_agent，每 60m，已跑 584 轮，最近状态 ok）→ 输出样例见 `~/.hermes/cron/output/7840777bbfdb/`
> - 选题库 `/home/ubuntu/free-api-hub/video/topic_bank.json`（132 条，11-18 建，模板生成，重复率高）
> - 视频产线 `ai-faceless-video`：`video/storyboard_*.json` → `scripts/shoot_sources.py` → `scripts/make_proof.py` → `scripts/make_video.py|make_landscape.py`（`.venv-video` 已就绪，ffmpeg 可用）
> - **本机是 US 云服务器：无 nvidia-smi、无 GPU、磁盘剩余 98G** → 只能做元数据/证据/剪辑，所有安装与实测必须跑 T2 / Mac mini
> - 硬件分工依据 `ai-intel-watching` 铁律 11：T2 = RTX 5060 Ti 16GB + 32GB RAM（CUDA，图像/视频重活）；Mac mini = M4 24GB 统一内存（MLX/GGUF，语言模型与常驻服务）

---

## 一、栏目定位

**栏目名（暂定）**：`本地模型安装实录` / 英文 tag `#LocalModelInstall`

**一句话定位**：HF 每小时冒出的新模型里，我只挑能装上的，把「从 git clone 到跑出第一条输出」的全过程录下来——**成功和失败都录，报错原文不剪**。

**与已有内容的差异（不做第二个「模型测评/榜单」）**：
| 竞品套路 | 我们的差异 |
|---|---|
| 念 README 参数、"吊打 GPT" | 全程真实终端，报错原样出现在画面里 |
| 只做能跑通的（成功者偏差） | 「装不上」单集同样是正片（浪费 3 小时的人最需要这集） |
| 官网页面截图 + 口播结论 | 官方证据页 → 真实下载日志 → 真实推理输出 → 我自己的耗时/显存曲线 |
| 泛泛而谈"24GB 可以跑" | 以**实测峰值 RSS/显存 + 首 token 延迟 + tok/s** 给结论，跑不动就明确写跑不动 |

**三条内容支柱**（每集必须至少占两条）：
1. **可复现**：画面里出现完整命令、模型仓库 URL、量化文件名、精确大小。
2. **排错价值**：本集踩到的坑写进「本集报错清单」，观众可对号入座。
3. **适配结论**：明确回答「16GB T2 / 24GB Mac 能不能跑，多少 tok/s，值不值得下这 N GB」。

---

## 二、选题筛选规则（硬门槛 + 评分）

### 2.1 一票否决（任一命中直接淘汰，不进池）

| # | 淘汰条件 | 判定方式 | 真实反例（今日监控） |
|---|---|---|---|
| K1 | **gated / 需要申请授权** | `api/models/<id>` → `gated != False` | — |
| K2 | **无权重文件**（只有 README/config/tokenizer）或 safetensors < 2 个分片 | `siblings` 过滤 `.safetensors/.gguf` 计数 | `mradermacher/granite-4.2-3b-abliterated-v7-i1-GGUF`（3 个文件，无量化产物）→ 半成品 |
| K3 | **许可证缺失或 non-commercial 且要进商业内容** | `cardData.license` 为空 → 降级为「仅评测不作商用推荐」；`cc-by-nc`/自定义禁止 → 不进商业向选题 | `RAVO-VAD-9B-GGUF`、`TMin-27B-GGUF` license 为 None |
| K4 | **最小可用量化 > 24GB** | 见 2.3 公式；无量化版则按 bf16 分片总和 | `Huihui-gpt-oss-120b-*-i1-GGUF`：最小 IQ2_K_S 也 ≥64G（每分片 32G × 2）→ T2/Mac 都装不下 |
| K5 | **基座重复**（同一 base 已有集数，或本次监控里已有更高下载的换皮） | 基座指纹 = 名称去掉 `-gguf/-i1/-abliterated/-q*_*` 后缀 | `bartowski/flint-v1.1-GGUF` 与 `unsloth/flint-v1.1-GGUF` 只留一个 |
| K6 | **纯 merge/LoRA/slerp 的同质小改**（判据：名字含 slerp/merge/LoRA 且无新增能力描述） | 名称+README 首段 | `BillyTheKid1903_SLERP-GGUF`、`MeliodasM7-7B-GGUF` |
| K7 | **小语种专属**（hindi/korean/turkish… 且无中英能力） | 现成 `NOISE` 列表直接复用 | `kayrab_Turkish-Llama-8b-Doktor-GGUF`、`fabriciocarraro_LFM3-1.7B-BR-GGUF` |
| K8 | **无法复现的私有依赖**（README 指向已下线的自研服务/需要特定云 API） | 手动看 README | — |
| K9 | **NSFW 硬色情输出为卖点** | 人工 | 无审查类**只做"文本边界/收敛性"讨论，不出内容**，见第五节 |

> 经验值：今日一轮 16 条相关推送，过 K1–K9 后通常剩 **2–4 条**，正好够一周选题。

### 2.2 评分模型（0–100，进池排序用）

| 维度 | 权重 | 打分要点 |
|---|---|---|
| A. 可装性（能不能跑出东西） | 30 | 有官方 GGUF/MLX 量化 +15；文件清单完整（含 mmproj/多档位）+10；`gated=False`+5 |
| B. 硬件贴合度（我的两台机） | 25 | Q4 后 ≤16GB → T2 直跑 +25；≤24GB → Mac 跑 +20；贴边（需 Q3/offload）+10；超 24G 0 |
| C. 排错密度（坑多不多） | 20 | 自定义 architecture/`trust_remote_code` +8；多分片/需 imatrix +4；新 pipeline_tag +4；README 命令有错 +4 |
| D. 话题热度 | 15 | 24h likes ≥100 +8 / ≥30 +4；downloads 增长；官方 org（openbmb/nvidia/inclusionAI）+7 |
| E. 差异度（对照库） | 10 | 与已有 132 条选题库 embedding 余弦 ≥0.85 → 直接 0 分（沿用 `ai-intel-watching` 已知坑） |

**入库阈值**：总分 ≥55 进「待核验」；≥70 直接进拍摄队列。

### 2.3 硬件判定口径（2026-12-04 起：`model_lib/hwfit.py` 为唯一权威实现）

⚠️ **本节旧公式（`Q4 权重 ≤17G → Mac 24G 可跑`、`KV ≈ params×0.06`）已废弃**，只在
`screen.py` 的 `fit_t2` / `fit_mac24` 两列作为历史兼容保留，**不得再用于任何结论**。
缘由：这套口径把 `mlx-community/Qwen4-35B-A3B-*` 全系推成"✅24GB可跑(推荐)"，
实测真实字节 22.65–29.11GiB、加运行时后超 24GB 机型可用预算（wired 上限 18GiB）。

现口径（全部可回归测试验证，见 `tests/test_hwfit.py`）：

```
判定输入（缺一不可，全部来自真实文件/配置，不猜）
  权重字节   = HF /api/models/{id}?blobs=true 里每套完整分片的字节求和
              （GGUF 必须按分片求和；mmproj/imatrix/MTP 头/engram 单列为 extra）
  结构超参   = **base_model 原仓** config.json（量化仓的 config 常被删字段/写错，
              实测 Qwen4 的 oQ3e-mtp 仓删了 mtp 段、3bit-text 仓却声明了 vision_config）
  KV/token   = 2 × full_attention层数 × kv_heads × head_dim × 2B
              full 层数来源优先级：layer_types → full_attention_interval → local_layer_ids
              MLA 模型（有 kv_lora_rank）按 (kv_lora_rank+qk_rope_head_dim) 算
  隐形体量   = n-gram 预测嵌入（ngram_vocab_size_base × ple_embed_dim，按真实位宽）
              + SSM 状态（mamba_ssm_dtype 是 float32 就按 4 字节，不是 2）
              + MTP 头（独立层，另一份 KV）+ vision tower（一般保持 bf16）
  运行时固定 = 后端各自的真实开销：llama.cpp 0.7-1.4 / LM Studio 1.8-3.0 / MLX 0.9-1.8
安全余量     = 16GB:1.2 / 24GB:1.5 / 32GB:2.0 / 48GB:2.5 GiB

判定（每档 × 每后端各判一次，不许跨后端复用结论）
  可用预算  = 总内存 − macOS − 会话杂项 − 运行时(取高值) − 安全余量
  硬闸门    = Metal wired 上限(0.75×RAM) − (权重+KV+状态)   ← <0 直接 no
  余量 <1G → demo / 1-2G → demo / 2-4G → ok_slow / ≥4G → smooth
  SSD offload 单列：权重进得了 wired 但总预算不够 → offload_only（体验级）
                    权重本身就超 wired → no（offload 救不了）

证据等级（必须随结论一起输出，禁止把估算写成实测）
  E1_measured   本机 bench 实测（peak RSS / tok/s）
  E2_config_file  真实字节 + 原仓 config（默认上限）
  E3_partial    缺量化档位或 KV 参数不全（结论封顶「只能演示」）
  E4_unknown    拿不到权重字节 → 不给任何 ✅
```

常用命令：
```bash
python3 model_lib/hwfit.py mlx-community/Qwen4-35B-A3B-3bit-text   # 单模型全明细
python3 scripts/screen.py --fit                                    # 全库多档报告
python3 scripts/screen.py --fit --evidence E2_config_file          # 只看可信度高的
python3 scripts/screen.py --db                                     # 各档/证据分布统计
python3 tests/test_hwfit.py                                        # 35 项回归测试
```

### 2.4 现有监控数据的已知盲区（脚本层需补字段）

| 盲区 | 现状证据 | 修法（第 3 节字段设计里已含） |
|---|---|---|
| 参数解析靠正则猜名字 | `MFANNv0.21-GGUF`/`QUAKE-CD-GGUF`/`flint-v1.1-GGUF` 全落「参数:未标注｜规格待确认」 | 从量化文件名反推：`Q4_K_M` 文件字节 / 0.55 ≈ 参数量(B) |
| 不管许可证 | `TMin-27B`/`RAVO-VAD-9B` license=None 也推 | 加 `license` 字段 + K3 过滤 |
| 不管是否 gated | 未取 | 加 `gated` 字段 |
| 不管有无实际权重 | granite-v7 只有 3 个文件也推 | 加 `weights_ok` |
| 半成品/垃圾量化作者 | mradermacher 每小时几十个自动量化 | 只有 `downloads≥X` 或 `likes≥Y` 或官方 GGUF 才进拍摄池 |

---

## 三、单集结构（时长与镜头表）

**规格**：横屏主版 8–15 分钟（B站/YouTube），竖版 60–90s 切片（抖音/视频号/小红书）。沿用现有双版本产出（`make_landscape.py` / `make_video.py`）。

| 段 | 内容 | 时长 | 画面来源（可自动化等级） | 必须出现的实证 |
|---|---|---|---|---|
| S0 冷开场 | 结果先行：「这个 XX GB 模型在我的 16G 卡上跑出 N tok/s / 直接 OOM 了」 | 5–10s | 竖版复用 S8 结论卡 | 结论数字 |
| S1 安装前核验 | 模型页 URL、许可证、参数量、文件清单、量化档位、是否 gated、README 官方加载方式 | 60–90s | `shoot_sources.py` 截 HF 模型页 files 标签 + README 区块（公开页，无需登录） | 模型页 URL、license 原文、量化文件名 |
| S2 硬件适配 | 我这台机的显存/内存实况 + 按 2.3 公式算预算（口播给算式） | 45–60s | `nvidia-smi` / `system_profiler` + `vm_stat` 终端截图 | 机器实况数字 |
| S3 下载 | 真实 `hf download` 命令 + 进度 + 磁盘占用对照（宣称大小 vs 实际） | 60–90s | 终端录制 → 帧截图；`du -sh` | 实际落盘字节 |
| S4 部署 | 启动命令（llama.cpp / Ollama / MLX / ComfyUI / vLLM）逐条出现 | 90–120s | 终端 | 完整可复制命令 |
| S5 报错现场 | **本集真实报错原文**（不剪辑、不"美化"），逐条给出错误信息 → 原因 → 修法 | 90–180s | 终端 + 错误信息放大卡 | 报错原文、修复前后对比 |
| S6 修复验证 | 同一条命令重跑成功，落盘输出文件/首 token | 45–60s | 终端 | 成功日志、耗时 |
| S7 性能实测 | ttft、tok/s、峰值显存、峰值 RSS、上下文长度、连续 5 次稳定性 | 90–120s | 脚本输出 JSON → 自动生成数据卡 | **表格 + 机器读数**（不许口算） |
| S8 结论 | 三句话：能不能跑 / 值不值得下 / 谁该忽视它。＋「本集报错清单」备忘卡 | 45–60s | 结论卡（模板生成） | 数字回顾 + 淘汰条件 |
| S9 片尾 | 下一集预告（下一个候选）、榜单导流（free-api-hub 榜 / 模型库） | 20s | 现有片尾卡 | — |

**口播风格约束**：语速 +8%（沿用 `rate: "+8%"`，`zh-CN-YunxiNeural`）；不喊"吊打/最强/免费永久"；每段口播不超过 2 句（配 430px 竖屏单列可读）。

---

## 四、数据收集字段 + 模型库表设计

### 4.1 落库位置

`/home/ubuntu/free-api-hub/model_lib/`（与现有 `video/`、`scripts/` 同仓，随每日 git 走）
- `modellib.db`（SQLite，主库，便于查询与网页生成）
- `models.jsonl`（每模型一行，append-only，便于 diff / git 审查）
- `episodes/<ep_id>/evidence/`（终端原文日志 + 截图 + JSON 实测）
- `schema.sql`（版本化）

### 4.2 字段（三张表）

**表 `models`（候选 + 正文级元数据，脚本自动填）**

| 字段 | 来源 | 说明 |
|---|---|---|
| `model_id` | HF API | 主键，`owner/name` |
| `url` / `base_model` / `author` | HF API | |
| `pipeline_tag` / `tags` | HF API | 类型判定 |
| `license` / `license_risk` | `cardData.license` | 空 → `UNKNOWN`（禁进商业向） |
| `gated` | API | 必须 False 才入库 |
| `params_b` / `params_source` | 文件名反推 / tags / README | 记录来源，`name_inferred` 标记不可信 |
| `arch_class` / `needs_remote_code` | config.json 的 `architectures` | 是否自定义架构（=排错密度高） |
| `quant_files` | siblings（含 size） | `[{file,q,bits,gib}]` |
| `min_quant_gib` / `recommended_quant_gib` | 计算 | K4 判定依据 |
| `est_vram_gib`（含 KV） | 公式 2.3 | |
| `fit_t2` / `fit_mac24` | 公式 2.3 | `ok` / `edge` / `no` |
| `first_seen` / `last_modified` | 监控状态文件 | 抢首发用 |
| `downloads` / `likes` | API（注意 downloads 是近30天） | 热度，需 Wayback 校正（铁律 6） |
| `screen_verdict` | `screen.py` 输出 | `REJECT:K4` / `WATCH` / `SHOOT` |
| `score` / `score_breakdown` | 评分模型 2.2 | JSON |
| `needs_verify` | 人工/脚本 | 任何自动结论默认 true，实跑后置 false |

**表 `episodes`（单集生产台账）**

| 字段 | 说明 |
|---|---|
| `ep_id` | `ep003-minicpm5-15b-a2-5b` |
| `model_id` / `machine`（`t2`/`mac`） | 一模型可多机多集 |
| `status` | `选题→核验→装机→实测→录制→剪辑→自检→发布` 状态机 |
| `install_cmd` / `run_cmd` | 完整命令（可复现） |
| `dl_gib_actual` / `disk_after_gib` | 实际占用 |
| `ttft_ms` / `tok_s` / `peak_vram_gib` / `peak_rss_gib` / `ctx_len` / `quant` / `backend`(`llama.cpp`/`ollama`/`mlx`/`comfyui`/`vllm`) | 实测指标，全部来自 `bench.json`，禁止手填 |
| `errors_json` | `[{stage, raw_error, cause, fix, verified}]` ← **这是栏目的核心资产** |
| `verdict` | `runs` / `runs_with_caveat` / `fails` |
| `evidence_dir` / `storyboard` / `video_files` | 产物路径 |
| `published`（平台+URL+日期） | 反查 |
| `claim_check` | 发布前逐条声明 → 证据文件映射（第五节） |

**表 `errors`（跨集复用的报错知识库）** — 每集唯一「能积累」的东西：
`error_id, signature(正则/报错首行), stage, models_affected[], cause, fix_cmd, refs`

> 建库目的：第 30 集时，「这个错我在第 4、第 11 集见过」本身就是内容钩子（"HF 上 80% 新模型的坑就这 7 类"）。

---

## 五、合规与真实性红线

**真实性（不可协商）**
1. 所有性能数字必须来自 `bench.json` 落盘结果；画面数字与 JSON 不一致 = 不发布。
2. 只展示**当集实跑成功**的产物；失败的调用/路径**不放进"成功"画面**（沿用 `make_proof.py` 的过滤逻辑，扩展到模型库）。
3. 「下载量/一上线就 X 万」类话术必须 Wayback 核（铁律 6），否则不口播。
4. 报错原文不许改写润色；修法必须当集复现成功才能算"已修复"。
5. 自动生成的 `fit_t2/fit_mac24` 结论标注 `needs_verify=true`，实测后覆盖；**没实跑过的模型不得出"实测"字样**，只能说"按文件大小估算"。
6. 不引用监控推送的 ✅/⚠️/❌ 原样（2.3 已说明其对 MoE 有系统性误判）。

**版权/许可**
7. 许可证为空/非商用/自定义 → 不在"推荐商用/生产落地"语境出现；画面须显示 license 原文页。
8. 不进片：订阅制/闭源模型的破解、权重转卖、"百度网盘白嫖包"。模型一律走 HF 官方 URL 下载。

**画面上限**
9. **不露 key/token/内网 IP**：`Bearer ***` 打码规则沿用（`make_proof.py`）；新加 `HF_TOKEN` 打码检查。
10. 不出镜；不出现真人肖像；不出现他人视频素材（引用他模型输出需标模型名+版本）。

**无审查 / NSFW 类（监控里占比高，必须给死规则）**
11. 做**技术分析**：abliterated 与 base 在拒答率上的差异、收敛性/幻觉率变化、安全提示注入后的表现。**不做诱导演示、不出违规内容、不在画面放可复制的越狱 prompt**。
12. B站/抖音/视频号对 NSFW 关键词敏感 → 这类模型只做 YouTube/博客图文稿，或在标题里改用"去审查模型的真实代价：我测了 3 个 abliterated，最差的会乱说"这种安全框架。

**平台合规**
13. 不承诺"永久免费/永久可用"（已有红线）。
14. 量化和第三方作者产物必须注明"非官方量化，质量有差异"，避免替坏量化背书。

---

## 六、T2 16GB / Mac 24GB 分工

| 任务类型 | T2（RTX 5060 Ti 16G / 32G RAM） | Mac mini（M4 24G 统一内存） | US 服务器（本机，无 GPU，98G 盘） |
|---|---|---|---|
| HF API 元数据/文件清单/许可证核验 | — | — | ✅ 全部 |
| 官方证据页截图 | — | — | ✅ `shoot_sources.py` |
| 权重下载（≤12G Q4、≤17G Q4） | ✅ 落盘 `~/models/`（硬盘余量先查，见铁律 13 的显存前置检查） | ✅ 落盘 `~/models/`（APFS 空间先查 60G+） | ❌ 只下 <2G 的配置/README 做核验 |
| llama.cpp / Ollama | ✅ CUDA 后端（统一 `mac-mini-llama-cpp-unified` 思路，T2 侧走 CUDA） | ✅ Metal | ❌ |
| MLX / mlx-lm | ❌ | ✅ | ❌ |
| 图像/视频/ComfyUI 类 | ✅ 主战场（v0.39 生产实例，**不升级**，新模型走独立实例+新端口+软链模型目录） | ⚠️ 仅轻量 | ❌ |
| vLLM / 大吞吐 | ⚠️ 16G 只够 <9B | ❌ | ❌ |
| benchmark 脚本 | ✅ `bench_t2.sh` | ✅ `bench_mac.sh` | 汇总解析 |
| TTS / 字幕 / 合成 / 自检 | — | — | ✅（`make_video.py` + ffprobe + vision_analyze 抽帧） |

**分工细则**
- 小模型（Q4 ≤12G）优先 T2：速度数字更好看、生态更成熟，且 Mac 留给常驻 Agent 不打断服务。
- 语言类 12–17G 优先 Mac（Metal + 24G 统一内存比 16G 显存更能装下 KV）。
- 同一模型双机对比 = 高价值特别集（"同一个模型，16G 显卡 vs 24G Mac，差多少"），但每季最多 2 集，避免成本失控。
- **资源门禁**（写进脚本，不靠人记）：T2 起任何 GPU 任务前 `nvidia-smi` 剩余 <2G 直接拒跑；Mac 起装前 `vm_stat` 可用 <6G 拒跑。理由见铁律 13。

---

## 七、首批 10 个选题（今日监控样例，全部标注需二次核验）

> 排序逻辑：先"能装上且能跑出东西"的做开篇立信任，再上"坑多"的做排错正片。所有参数、gated、license 已用 HF API 实时核过（2026-12-03 17:47–18:00）。**硬件结论仍需 T2/Mac 实跑确认，标 ⏳。**

| 优先级 | 模型（HF id） | 实测元数据 | 合适机器 | 集型 | 为什么做 | 二次核验待办 |
|---|---|---|---|---|---|---|
| **1** | `openbmb/MiniCPM5-15B-A2.5B-GGUF` | apache-2.0，gated=F，`Q4_K_M=9.1G`，`BF16=30G`，12-03 更新，likes 175 | T2 ✅（Q4 9.1G+KV 应 <15G）⏳ | 开篇「能装」 | 官方出 GGUF、尺寸正好卡 16G 卡、官方 org 有口碑——最适合立"我真的装上了"信任；且 MoE 稀疏结构对 2.3 公式的 KV 部分是好教学点 | 下载 9.1G 实跑；确认 MoE 激活参数与 llama.cpp 支持版本 |
| 2 | `mradermacher/Vyom-9b-GGUF` | apache-2.0，gated=F，8 档位 3.73–6.03 GiB（`IQ4_XS≈5.4G`），反推 9.2B，估算总占用 5.8G；base `AaravAggarwal/Vyom-9b` 221 dl，无 mmproj | T2 ✅ 轻松 / Mac ✅ | 「小模型值不值」 | 轻量、下载快、素材成本最低，适合竖屏切片测流量；名字无信息（"Vyom"是什么？）天然钩子 | 读卡板确认语言/训练语料；确认 9.2B 反推值 vs 名字宣称 |
| **3** | `nvidia/Nemotron-Labs-Image-30B-A3B` | license=`other`（需读原文），gated=F，32 分片 safetensors（≈128G bf16），无官方 GGUF，likes 477、dl 3877 | T2 ❌ / Mac ❌（bf16 128G）⏳ | 「装不上」正片 | 高热度 + 官方大厂 + **默认根本装不动**，正好示范"先算账再下载"这一集的核心方法论：教观众用文件清单否掉一个爆款模型 | 必须核实是否存在第 3 方 GGUF/FP8/量化；若 `other` 许可含限制须在画面明文 |
| 4 | `mradermacher/Huihui-gpt-oss-120b-BF16-abliterated-i1-GGUF` | apache-2.0，gated=F，**全档位 61.5–62.2 GiB**（IQ1_M→IQ7 都 ≥61.5G，因 120B 权重压缩极限）+ 估算总占用 67.2G，dl 82 | ❌ 双机均不可 | 「淘汰教学」+ 无审查技术向 | 用真实文件大小钉死"120B 不可能在 16/24G 上跑"这条谣言（连 IQ1 都不行），同时讲清 abliterated 的真实代价（技术分析框架，不演示内容） | 核实 `mxfp4` 仓（`Huihui-gpt-oss-120b-mxfp4-abliterated-GGUF`）档位是否更小；确认合规框架 |
| **5** | `bartowski/Kolibri-1-GGUF` | apache-2.0，gated=F，87 个文件（多档位齐全 + layouts/），dl 16534、likes 7；按 Q4 反推约 80B，最小档 14.96 GiB → 估算总占用 21.2G | Mac ⚠️贴边（llama.cpp Metal，需 -ngl 全 offload 试）/ T2 ⚠️需 offload | 「量化作者差异 + 大模型贴边」 | 高下载低点赞=典型"被批量下载但没人讨论"，反差就是钩子；87 文件可现场演示"怎么选档位不踩坑"，并实测 80B 在 16G 卡上到底崩在哪一步 | **必核**真实参数量（名字不含 B 数）；确认是否有 ≤12G 档位；对比 unsloth 同基座防重复 |
| **6** | `unsloth/Qwen-Image-2.1-Turbo-GGUF` | license=`other`，gated=F，`Q4_K_M=4.2G`、`Q3_K_S=2.7G`，dl 234 万、likes 112 | T2 ✅（ComfyUI 独立实例，**禁止动生产实例**） | 「ComfyUI 新模型接入」 | 图像线最高需求；且**必须核 ComfyUI 版本门槛**——按铁律 13，先在独立目录+新端口装新版本，别动生产 v0.39 | 落实许可原文；确认所需 ComfyUI 版本与节点名；显存门禁检查 |
| 7 | `mradermacher/TMin-27B-GGUF` | **license=None**，gated=F，仅 9 文件；档位 10.31 / 11.24 / 14.53 / 20.57 / 26.63 GiB（最小档 10.31G，估算总占用 13.3G） | T2 ✅（10.31G 档）/ Mac ✅ | 「贴边调优」+ 许可风险 | 27B 塞 16G 是观众最爱看的极限题材；同时示范 K3（license=None 时不推荐商用），把合规讲在内容里 | 核实基座来源与许可证；Q3_K_S 质量损失要实测对比（10.31G 档大概率是 Q3_K_S） |
| **8** | `inclusionAI/Ling-3.2-air` | **mit**，gated=F，13 分片 safetensors（≈130G? 需核总和），likes 282、dl 4721，无 GGUF | 待核：若无量化则 ❌ | 「热度很高但我装不上」对照集 | 与 #3 组成"两个爆款，一个能一个不能"，方法论重复加深；mit 许可干净，画面好讲 | **必查**全量分片总和与是否存在第 3 方 GGUF/MLX；若有 Q4 ≤17G 则改为 Mac 实跑 |
| **9** | `mlx-community/Inkling-2-Mini-MLX-Affine` | apache-2.0，gated=F，32 文件，含 `mtp.safetensors`（多 token 预测），dl 173 | Mac ✅（MLX 原生） | 「Mac 专属工作流」 | 平衡 Mac 侧产能，避免栏目变成"显卡频道"；`mtp` 是 MLX 生态新点，排错点多 | 核实基座 `thinkingmachines/Inkling-2-Mini` 的许可与能力；mlx-lm 版本要求 |
| **10** | `mradermacher/granite-4.2-3b-abliterated-v7-i1-GGUF` | license=None，gated=F，**仅 3 个文件（无量化产物）** | — | 「反面教材：半成品仓库」 | 用 1 分钟讲清"下载前看文件清单"，直接救观众带宽；同时暴露监控脚本 K2 缺失（诚实展示自己的筛选漏洞，反而是信任资产） | 复核 24h 后是否补齐量化文件；确认 license |

**备用/观察**：`openbmb/MiniCPM5-15B-A2.5B`（原版权重，做 #1 的对照）、`mradermacher/RAVO-VAD-9B-GGUF`（名字语义不明+license None，适合做"这名字到底干啥的"探针集）、`unsloth/MiniMax-H3-Image-GGUF`（图像线备选，但 H3 视频线已在别的 skill 里跑，避免冲突）。

**排期建议（4 周）**：W1 = #1（立信任）+ #2 竖版；W2 = #3 与 #8 合并成「爆款模型的两个结局」；W3 = #6 图像线 + 竖切片；W4 = #7 极限调优 + #10 反面教材（短）。#4/#5/#9 放 W5–W6。

---

## 八、自动化流水线（8 阶段 + 人工验收点）

```
[P1 抓取]  hf_watch_tg.py 现有 cron（2026-12-04 起硬件判定已改为委托 model_lib/hwfit.py）
             └→ 每日 03:00 额外落一份 raw 快照 → model_lib/raw/YYYY-MM-DD.json
[P2 富化]  screen.py --enrich             ← 本方案已实现（free-api-hub/scripts/screen.py）
             HF API: gated/license/siblings+size/arch → 补 params/min_quant/fit_t2/fit_mac24/K1-K9
[P3 评分]  screen.py --rank               ← 已实现
             评分模型 2.2 + 选题库 embedding 去重（余弦 ≥0.85 丢弃）→ 输出 SHOOT/WATCH/REJECT
      🚦 人工验收点 ①（每周一，15 分钟）
          在 TG 收到 top5 卡片：逐条确认「这周做哪 3 个」+ 是否已做/是否敏感
[P4 装机]  安装代理（T2/Mac 上的 Hermes/OpenClaw）执行 ep 脚本
             - nohup 后台跑，日志落盘（铁律 14：不要用 delegate，600s 必超时）
             - 脚本固定输出 bench.json + install.log + error.log
      🚦 人工验收点 ②：安装结束读 install.log / bench.json，确认"真跑出东西"才进下一步；
          纯失败也留档（失败单集照样能出片）
[P5 证据]  evidence_pack.py
             - 终端日志 → 帧截图（不再靠录屏，直接渲染终端输出为图）
             - 官方页截图 shoot_sources.py（HF 模型页 files 标签 + license 卡）
             - 数据卡：bench.json → 表格图（ttft/tok_s/峰值显存/峰值 RSS）
[P6 分镜]  storyboard_gen.py：模板 + 实测数值填空 → storyboard_ep<N>.json
             （S1–S8 逐段：narration/shot/caption），语速语气沿用现有配置
      🚦 人工验收点 ③：读分镜文字稿（不看成片），删掉任何未实证的形容词/结论
[P7 合成]  make_video.py（竖） / make_landscape.py（横）→ 双版本 + BGM + 字幕（ASS 写死位置）
[P8 自检]  qc.py：ffprobe 时长/流 + 抽 3 帧 → vision_analyze 自查 + 数字回查
             - 成片数字 vs bench.json 一致性检查（不一致直接 fail）
             - key/token 打码扫描（`sk-`、`hf_`、`Bearer` 后真实串）
      🚦 人工验收点 ④（发布闸门，不可跳过）
          四问：① 每个数字都有 JSON 出处？ ② 每个"成功"都真跑过？
                ③ license 说过清楚？ ④ 有没有违规内容/prompt？
[P9 发布]  发布素材包（标题 A/B、简介、标签、红线清单）→ 人工手动发布
             - 发布后回写 episodes.published + 模型库页导流
```

**人类闸门的原则**：自动只做"减少重复劳动"（截图、填数、剪辑、编码检查），**结论、敏感性判断、发布**三处永不给自动化。这样即使脚本出错，错误也停在"素材"层，不会变成公开发表的假话。

---

## 九、落地状态（已跑通，非纸面方案）

**已实现并实测**：`free-api-hub/scripts/screen.py`（P2 富化 + P3 评分），SQLite 库 `free-api-hub/model_lib/modellib.db`（表 `models`/`episodes`/`errors`），逐条 append 到 `model_lib/models.jsonl`。

```bash
cd ~/free-api-hub
python3 scripts/screen.py --enrich                     # 取监控状态文件里的候选，默认前 25 个
python3 scripts/screen.py --enrich --ids a/b,c/d       # 指定模型
python3 scripts/screen.py --rank                       # 🎬/👀/🗑 卡片排序
python3 scripts/screen.py --db                         # 判定分布统计
# --- 16GB Mac mini 专题（详见 video/16GB_Mac_mini可跑模型专题.md）---
python3 scripts/screen.py --mac16                      # 16GB 适配报告（四档分级）
python3 scripts/screen.py --mac16 --backend ollama     # 换后端重算预算（llama.cpp/mlx-lm/omlx/lmstudio）
python3 scripts/screen.py --mac16 --ram 24 --ctx 32768 # 换机/换上下文口径
python3 scripts/screen.py --pipeline                   # 内存账 × 速度体感（读 video/16gb_pipeline.json）
```

> **16GB 口径由 `model_lib/mac16.py` 实现**，与原 2.3 的粗公式并行存在、互不覆盖：
> `fit_t2/fit_mac24` 沿用经验值（只配 24GB 判），`fit_mac16` 一律**读 config.json 实算 KV**
> （含 hybrid `layer_types` 只有部分层吃 KV 这一关键事实，以及量化仓无 config 需回退 `base_model` 的坑）。
> `fit_mac16` 永远是估算，`mac16_needs_verify=1` 期间对外只能说「按文件大小与 config 估算」。

**首跑实测（12 个真实候选，2026-12-03）**：

```
PASS(4)                          WATCH(3)                        REJECT(5)
unsloth/Qwen-Image-2.1-Turbo     TMin-27B (K3 license)           Huihui-gpt-oss-120b (K4: 61.5G 最小档)
openbmb/MiniCPM5-15B-A2.5B-GGUF  RAVO-VAD-9B (K3 license)        Nemotron-Labs-Image-30B-A3B (K4: 124G)
mradermacher/Vyom-9b            granite-4.2-3b-v7 (K3+K2 半成品)  Ling-3.2-air (K4: 120G)
Kolibri-1 (K4/贴边)                                               MiniCPM5-15B-A2.5B 原版 (K4: 27.9G bf16)
                                                                  mlx-community/Inkling-2-Mini (K4: 22.6G > 18G 可用)
```

**调试中踩到并已修的三个算法坑（都写进了脚本注释，改脚本的人别再踩）**：
1. **多分片求和**：`*.gguf.part1of2` 必须同档位相加，否则 120B 被算成 32G"可跑"。现按 `(量化档, 去 part 后缀路径)` 聚合并求和。
2. **辅助文件被当权重**：`*.imatrix.gguf`、`layouts/*.layout.json` 被误当量化档 → 算出 27B 只要 0.59G。现按 `imatrix/layout/tensor-types` 关键字排除。
3. **残缺档位拉低结论**：部分作者的 IQ1/IQ2 档只传了几个 GB（`RAVO-VAD-9B` 的 0.58G"IQ2_K_S"）→ 已按"相对最大档 <12% 视为残缺"丢弃，并让参数量反推只取与最大估计同量级的档位中位数（`Vyom` 由 9.9 → 9.2B、`TMin` 25.5B、`Kolibri` 79.7B 均自洽）。

**尚未自动化（保持人工，别急着加）**：
- `shoot_sources.py` 对 HF 模型页的截图适配（HF files 标签需点开，现有脚本没这个动作）——第一次手动截，截图模板稳定后再脚本化。
- `bench.json` 生产：需要在 T2/Mac 上跑 `llama-bench` / `mlx_lm` 计时，脚本侧只负责解析；写盘格式见 4.2 表 `episodes`。
- 选题库 embedding 去重（E 维度现在是常数 10），复用 `build_topic_bank.py` 已有的去重逻辑后接进来。

---

## 十、第一周就能照做的 SOP（30 分钟/集准备 + 半天拍摄）

1. **周一 10:00** 跑 `screen.py --enrich --limit 40` → `--rank`，从 🎬/👀 里挑 3 个（一个人一天能装的量）。
2. 对每个选中模型填 `episodes` 一行（`status=选题`），跑 K1–K4 人工复核：卡片右上角 license 是否有原文可截图。
3. **装机前**：T2 上 `nvidia-smi`（剩余 <2G 就等/停 ComfyUI），Mac 上 `vm_stat`（可用 <6G 停常驻服务）；`df -h` 确认磁盘 ≥ 模型×2.2。
4. 下载 → 立刻记 `dl_gib_actual`（宣称 vs 实际，本身就是内容素材）。
5. 第一次启动**必然报错**，把完整 stderr 存 `evidence/install.log`；每条报错填 `errors` 表（signature/cause/fix）。
6. 修好后跑 `bench`：ttft、tok/s、峰值显存/RSS、8K 上下文稳定性 5 连。
7. 出片：先用 S8 结论卡（1 张图）确认"结论有数字支撑"，再展开 S1–S7 分镜。
8. 发布前四问（第八节 P8 人工闸门），通过才发。

**每周产出上限建议**：2 个横屏正片 + 4 条竖切，别贪多——每多一集就多一次"文件清单判断错误"的翻车风险。

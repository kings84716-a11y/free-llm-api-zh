# EP01 第二轮：竞品「怎么拍怎么剪」深度拆解（视频形态层）

> 拆解日期 2026-12-04 ｜ 15 个样本（YouTube 7 / B站 4 / 中文与英文长文 4）
> **本文只回答一件事：同样的题材，别人把镜头、节奏、图形做成了什么样，我们照哪个抄、躲哪个。**
> 上一轮 `competitor_breakdown.md` 回答的是「选什么题、说什么话」，已覆盖标题公式与结论口径；本文不重复，只补**视频形态**。

---

## 〇、证据等级与限制（先说清楚，后面所有判断都受此约束）

| 等级 | 拿到了什么 | 本样本里有多少 |
|---|---|---|
| **A** | 页面原文：完整章节时间码 / 简介原句 / 机读数据表 / 播放量 | 7 |
| **B** | 完整章节时间码（镜像页），播放量或时长缺一项 | 4 |
| **D** | 只有标题、up 主、少量标签（B站风控） | 4 |

### 实际能拿到 / 拿不到（2026-12-04 实测）

| 手段 | 结果 |
|---|---|
| YouTube `yt-dlp`（本机 + US 服务器双出口） | ❌ `Sign in to confirm you're not a bot`——**不能下载视频，也就不能逐帧看构图** |
| YouTube 镜像页（clipzag） | ✅ 拿到**完整章节时间码 + 简介原句 + 播放量**；视频流时长可从播放地址参数 `dur=` 读出（Y1 1194s / Y2 480.56s 已交叉验证） |
| Bilibili API / 页面 | ❌ HTTP 412 风控（本机 + US + 无头浏览器三种方式都 412），只渲染出标题与 up 主 |
| Bilibili 英文版页面 | ✅ 偶发可取到简介原句（B3 的「M4 Max 128G」即由此拿到） |
| 长文博客（picklog / ZavCloud / Coocon / thinking.vip） | ✅ 全文可读，**含表格与复现命令**——比视频更能看清「数据是怎么上屏的」 |

> **因此：本文所有「镜头顺序/画面结构」结论分为两类——**
> ① **有原文支撑（A/B）**：章节标题与顺序、章时长、简介里对画面的文字承诺；
> ② **推断（明确标注「推断」）**：真人是否出镜、录屏占比、放大手法——**没有一帧画面被看到，不做像素级断言**。
> 不编造任何「视频里第 12 秒出现了什么」。

---

## 一、样本清单与关键数据

### 1.1 章节结构总表（A/B 级，可核对）

| # | 视频 | 时长 | 章数 | 章节节奏特征 |
|---|---|---|---|---|
| **Y2** | Best Local LLM for a 16 GB Mac (2026) · TechLTalks | **8:00**（480.56s） | 11 | **短章爆发**：前 3 章各 18–21 秒（Hook→Shelf→Trick），7 章 ≤90 秒，结论章只 54 秒 |
| **Y1** | Don't Buy a Mac Mini For Local AI · Kai | **19:54**（1194s） | 7 | 平均 2.8 分钟/章；最后 4:35 才给「我会买哪台」 |
| **Y4** | Mac mini M6 Stress Test — 5 Models, 3 Engines · Execute Automation | ≥15:00 | 9 | **每模型一章 ≈ 2 分钟**（2:50/4:52/6:55/9:14/11:12/12:14/13:17），最后 2 分钟总结 |
| **Y5** | Every VRAM Tier (4GB→32GB+) · Cloud Codes | ≥18:52 | 11 | 先 1:07–3:21 讲**量化数学**，再按档位每档 2 分钟 |
| **Y3** | 16/32/64GB：each actually runs · KernelBrief | ≥13:24 | 8 | 1:45–3:37 专章讲「AI 真正能用多少内存」，8:42 才轮到速度 |
| **Y6** | M4→M6 Benchmark 全家桶 · Craig Neidel | ≥14:11 | 7+ | 跑分流水线；AI 只占最后两章（12:17 prefill / 13:26 decode） |
| **Y7** | What LLMs on $599 M4 mini · BlueSpork | — | 无 | 无章节（2025 老片） |
| **B1** | 899元 Mac Mini 能替代 $200 订阅吗 | — | — | 标题即钩子，章节不可得 |
| **B2** | m4 mac mini 性能测试…不如买块N卡 | — | — | 结论进标题（18.8 万播放） |
| **B3** | Qwen3.8-27B MAC-M4 本地实测 | — | — | **AI 自动生成播客式视频**（video-podcast-maker） |
| **B4** | 3500块的 Mac mini 跑了这些大模型 · 量子位 | — | — | 媒体号清单式（22.4 万播放） |

### 1.2 原文引用（这些句子决定了我们的开场与结尾）

- **Y2 简介**：「why 16 GB is really a **~12 GB shelf** … the free terminal trick that buys back about 1 GB … **plus the honest part: what 16 GB is NOT**」
- **Y3 简介**：「macOS gives the AI **only about 12 of the base model's 16GB** … how much memory the GPU really gets on each（read from people's llama.cpp logs）」
- **Y1 章节**：`04:41 Why Memory Bandwidth Matters` → `10:59 The Free Fix: Change Your Inference Server`（**换后端一章占了 4:20**，整片最长的一章）
- **Y4 简介**：「Instead of testing just one model and looking at tokens per second … memory requirements and **real-world local inference workloads**」
- **Y5 简介**：「the memory arithmetic, **quantization math (Q4_K_M at 4.8 bits/weight)**, and benchmark rankings」
- **Y6 简介**：「Is 16 GB enough memory on the M6 Mac mini and how well does it perform with **everyday tasks**?」
- **Z2（16 vs 24GB 一周实测）**：「Activity Monitor 里的**内存压力就变黄**，Swap 常年在 1GB 上下漂。同事那台 24GB 同模型、同脚本，**压力条却是绿的**」
- **Z3（picklog，16GB 上下文扫描）**：表头即画面——`n_ctx / Process RSS / RAM in use / Swap after / Decode`；4K→64K 五档；`recommendedMaxWorkingSetSize = 12713.12 MB`
- **Z3 同一篇**：「When the benchmark started, **10.29 GiB of RAM was already in use** … I give both because **they change what 'fits' means**」
- **Z4（Coocon）**：「**Ollama 不会拦你**，直接开始疯狂换页」
- **Z1（thinking.vip 18 模型）**：每模型固定「模型名 / tok·s⁻¹ / 一句点评」

---

## 二、高播放同类视频的**具体视频形态**（第 2 点答案）

> 下表左列是结论，右列是证据。**「是否有真人出镜」这类结论标注为推断**——没有画面证据。

| 维度 | 同类高播放视频怎么做 | 证据/等级 | 我们怎么办 |
|---|---|---|---|
| **开头画面** | **不从机器外观开始，从「问题现象」开始**。Y1 首章标题就是 *Why I Almost Bought a $2,700 Mac Mini*（自我暴露的钱的痛感）；Y2 首章 *Why your Mac freezes*（症状）；Y4 首章 *Introduction* + 10 秒内进模型 | A（章节原文） | 我们 r01 直接放**内存压力变黄的真实录屏**，不出现包装盒、不出现桌面壁纸 |
| **真人出镜** | YouTube 侧头部频道（Kai 85.2K / Execute Automation 121K 订阅）几乎必然出镜；B站 B4 为媒体号剪辑。**但本章完整样本里唯一明确「不出镜」的是 B3（AI 生成播客视频）** | **推断**（无帧证据；依据频道体量 + B3 简介自述自动生成） | **我们不出镜**——那就必须用「证据密度」补：平均每 22.7 秒一个可暂停核对的数字（本蓝图 15 镜 / 340 秒） |
| **录屏/画面比例** | Y3 简介自述数据「read from people's llama.cpp logs」→ 至少一部分是终端；Y4 自称测了 3 个引擎 → 必须有 GUI 录屏。**比例无法测** | 推断 | 竖屏安全做法：**录屏主体占 60–70% 屏高**（1080×1100 区），下方 360px 字幕带，顶部 72px 信息条 |
| **屏幕元素放大** | 无人给出放大手法。但所有清单类视频（Y2/Y5/Z1）都用「**卡片/表格**」承载关键数字，而不是让观众读录屏小字 | A（结构）+ 推断（手法） | **两段式**：先全景录屏 1.5 秒（证明是真的），再推近到局部（放大 1.8×，只保留一处数字），字幕同步说这个数字 |
| **模型切换怎么呈现** | Y4 **一模型一章**；Y5 **一档位一章**；Z1 **一模型三行** | A（章节 + 原文） | 我们按「**闸门卡 → 通过/拒绝 → 一行读数**」三段式，每模型 20–30 秒，横评时只留余量一列 |
| **内存压力 / swap 可视化** | Z2 用「**压力条颜色**」当主符号（绿/黄）；Z3 用「**五档上下文 × RSS × swap × decode** 表」；Z4 用「报错原文」当证据 | A（原文） | **两个符号都用**：①压力条颜色（观众秒懂）②五项扫描柱状图（可核对）；再加**闸门拒绝原文**（z4 式） |
| **推荐结论怎么重复** | Y2：章节名就叫 *The sweet spot*，结尾 *The final ranking, winner first*（**2 次显式重复**）；Y1：15:19 才说「我会买哪台」（**1 次，压到最后**）；Y5：18:52 *Final Summary* | A（章节名） | **三次重复**：r03（结论先行）→ r09（表格重述）→ r14（片尾一句话）；不靠口播多说，靠**同一张卡第三次出现** |
| **CTA 位置** | Y2 最后 22 秒（07:33 *Black Friday & out*）= **CTA 只占 4.5%**；Y1 干脆把 CTA 融进最后结论章 | A（章节时长） | CTA 限 18 秒（当前 r14），且**先给声明再给 CTA**（诚实声明放在 CTA 之前，让它成为最后一句话） |
| **失败镜头** | Y2 有 *One warning + the rule*（专门一章）；Y6 简介承诺 "how it performs with everyday tasks"；Z2/Z3 全程给失败 | A | 我们专设 **r08b 失败演示**（23.5 秒，不剪辑） |
| **单位换算命名** | Y2 的 "**~12 GB shelf**"、Y5 的 "**4.8 bits/weight**"、Y3 的 "**usable GB**" | A（简介原句） | 我们统一叫「**12GiB 货架 / 6.7GiB 权重上限**」，全场只用这两个词，不混用「可用内存」 |

### 2.1 三条可直接执行的形态定律

1. **前 60 秒不进菜单、不自我介绍、不做开场动画**（Y2 前三章合计 60 秒讲完 Hook+Shelf+Trick）。
2. **每个数字都要有一个「形状」**——颜色（压力条）、高度（余量柱）、或原文（错误信息）。纯文字数字在竖屏上等于没有。
3. **结论说三遍，但只画一张卡**：观众记住的是那张卡，不是你的第三遍口播。

---

## 三、我们没得抄、必须自己发明的东西

| 问题 | 竞品做了什么 | 为什么帮不到我们 |
|---|---|---|
| 拍摄机 ≠ 观众机 | **没人做**。Y3 讲 6 个配置是全买来测；Y2/Y5 默认测的就是目标机 | **我们只有一台 24GB**，所以「预算闸门」是原创设计，也就最容易让观众误以为是 16GB 机器 → 必须做视觉防混淆（见第四节） |
| 数据可信度 | 多数给 tok/s 不给上下文/量化（la llamaperf 类吐槽） | 我们用「信息条常驻六项」解决 |
| 不出镜的节奏 | Y2 是真人 + 录屏；B3 不出镜但**是 AI 播客，播放 2.2 万属于反面参照** | 我们要证明：**不出镜 ≠ 低信息量**，靠 22 秒/镜的密度 |

---

## 四、证据文件

- 结构化样本：`evidence/round2/samples.json`（15 条，含 evidence_level 与 duration_evidence）
- 预算数字（供画面使用）：`evidence/round2/budget_numbers.json`
- 逐镜头蓝图：`storyboard_vertical_round2.json` / `video_blueprint_round2.md`
- 拍摄清单：`shot_execution_checklist.md`

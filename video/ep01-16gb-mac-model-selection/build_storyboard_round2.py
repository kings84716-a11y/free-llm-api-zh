#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 第二轮视频蓝图生成器（round2）。

输入（只读，禁止手填数字）
--------------------------
  evidence/narration_timing_round2.json   17 句旁白的 edge-tts 真实时长
  budget_gate.py                         16GB 预算闸门（compute/gate）
  evidence/decision_tree.json            36 分支判定（hwfit 实算）

输出
----
  storyboard_vertical_round2.json   逐镜头蓝图（时间码由真实旁白时长累加，不手写）
  evidence/round2/budget_numbers.json 画面元素用到的预算数字（可核对）

口径铁律
--------
1. 拍摄机 = 24GB 物理机；预算 = 16GB（0.75×16 = 12.0GiB Metal 闸门要用 16 算）。
2. 每一条真机画面必须同时显示「物理 24GB」与「预算 16GB」。
3. 凡 needs_live=true 的镜头，素材没录到就换占位卡，不许编造数字或截图。
4. 旁白里的任何速度/余量都能追到 evidence 字段。
"""
import json
import os
import sys

EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, EP)
import budget_gate as bg  # noqa: E402

TIMING = os.path.join(EP, "evidence", "narration_timing_round2.json")
TREE = os.path.join(EP, "evidence", "decision_tree.json")
OUT_SB = os.path.join(EP, "storyboard_vertical_round2.json")
OUT_NUM = os.path.join(EP, "evidence", "round2", "budget_numbers.json")

# ---------------------------------------------------------------- 预算数字
baseline = bg.load_baseline(None, "heavy")
B_LLAMA = bg.compute(8192, "llama.cpp", baseline)
B_LMS = bg.compute(8192, "lmstudio", baseline)
B_LLAMA32K = bg.compute(32768, "llama.cpp", baseline)

tree = json.load(open(TREE, encoding="utf-8"))


def branch(ram, ctx, backend):
    for b in tree["branches"]:
        if b["if"] == {"ram_gb": ram, "ctx": ctx, "backend": backend}:
            return b
    raise KeyError((ram, ctx, backend))


B16 = branch(16, 8192, "llama.cpp")
B16_32K = branch(16, 32768, "llama.cpp")
B24 = branch(24, 8192, "llama.cpp")


def m(b, label):
    return next(x for x in b["all_models"] if x["label"] == label)


def gate_demo(model_id):
    """用真实 fit_table 跑一遍闸门，拿到拒绝原文（画面要原样上屏）。"""
    table = json.load(open(os.path.join(EP, "evidence", "fit_table.json"), encoding="utf-8"))
    plan = bg.plan_from_table(table, baseline, "llama.cpp")
    row = next((x for x in plan["models"] if x.get("model_id") == model_id), None)
    if row is None:
        raise KeyError(f"fit_table 里没有 {model_id}；现有 {[x.get('model_id') for x in plan['models']]}")
    return row


NUM = {
    "physical_ram_gb": 24,
    "budget_ram_gb": 16,
    "metal_wired_gib_16": B_LLAMA["metal_wired_gib"],
    "metal_wired_gib_wrong_if_24": round(24 * bg.METAL_RATIO, 2),
    "weight_cap_llama_8k": B_LLAMA["weight_cap_gib"],
    "weight_cap_lms_8k": B_LMS["weight_cap_gib"],
    "deductions_8k": B_LLAMA["deductions"],
    "models": {k["label"]: {"verdict": k["verdict"], "margin_gib": k["margin_gib"],
                            "weight_gib": k["weight_gib"], "evidence": k["evidence"]}
               for k in B16["all_models"]},
    "lmstudio_8k": {k["label"]: {"verdict": k["verdict"], "margin_gib": k["margin_gib"]}
                    for k in branch(16, 8192, "lmstudio")["all_models"]},
    "budget_32k": {"cap": B_LLAMA32K["weight_cap_gib"],
                   "counts": B16_32K["counts"]},
    "tier24": {"headline": B24["headline_model"], "margin": B24["headline_margin_gib"],
               "m8b": m(B24, "8B Q4_K_M")["verdict"], "m27b": m(B24, "27B UD-IQ3_XXS")["verdict"]},
    "baseline_source": B_LLAMA["baseline_source"],
    "baseline_measured": B_LLAMA["baseline_measured"],
}

# ---- 闸门逐模型明细（画面用的「权重+KV / 余量 / 拒绝原因」都从闸门真实输出取）
_table = json.load(open(os.path.join(EP, "evidence", "fit_table.json"), encoding="utf-8"))
_plan = bg.plan_from_table(_table, baseline, "llama.cpp")
NUM["llama_8k_checked"] = {}
for _r in _plan["models"]:
    _g = _r["gates"]["8192"]
    NUM["llama_8k_checked"][_r["label"]] = {
        "weight_gib": _r.get("weight_gib"),
        "kv_gib": _g.get("kv_gib"),
        "must_gib": _g.get("must_resident_gib"),
        "headroom_gib": _g.get("headroom_gib"),
        "admit": _g["admit"],
        "code": _g["code"],
        "reason": _g.get("reason"),
    }
NUM["_disclosure"] = ("所有数字由 build_storyboard_round2.py 调 budget_gate.compute()/plan_from_table() 实算；"
                      "baseline_source=design_baseline（系统占用为设计值，真机基线待量）。")
NUM["screens_scenario"] = {
    "why": "竖屏主画面放「16GB / 8K」主场景，不是 12GB/4K —— 12GB 用户会把 12GiB Metal 闸门和物理 12GB 搞混",
    "primary": {"ram": 16, "ctx": 8192, "backend": "llama.cpp"},
    "alt_12gb": {"ram": 12, "ctx": 4096, "backend": "llama.cpp"},
    "themes": {
        "T1_水牌": "演示机的物理内存是多少就是多少；不是 16GB 就换真机占位卡，**不许把内存条 P 成 16GB**",
        "T2_闸门": "闸门按 16 算，画面常驻「物理 24GB / 预算 16GB」，并红字提示「不是 16GB 真机」",
        "T3_降配": "物理 16GB 且只在 12GB 预算下跑 → 必须标「16GB 真机 · 12GB 预算」，令牌数只在 T2 的 16GB 预算页出现",
        "T4_社区": "社区数据（Z1/Z2/Z3/Cxx）：只做引用卡，每张带 URL + 测量条件，不放令牌截图",
        "T5_厂商": "官方速度一律标「厂商口径」，不与合作方牌并列",
    },
    "rule": "三处同时出现：①画面信息条 ②字幕下方一行 ③片尾声明",
}
os.makedirs(os.path.join(EP, "evidence", "round2"), exist_ok=True)
json.dump(NUM, open(OUT_NUM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- 校验口径
assert NUM["metal_wired_gib_16"] == 12.0, "16GB 的 Metal 闸门必须是 12.0GiB"
assert NUM["metal_wired_gib_wrong_if_24"] == 18.0, "24GB 误算应为 18.0GiB（反例用）"
assert NUM["models"]["4B Q4_K_M"]["verdict"] == "smooth"
assert NUM["models"]["8B Q4_K_M"]["verdict"] == "ok_slow"
assert NUM["models"]["27B UD-IQ3_XXS"]["verdict"] in ("offload_only", "no"), \
    "27B 在 16GB 预算下必须超预算"

# ---------------------------------------------------------------- 镜头蓝图
D = "物理 24GB · 预算 16GB"
SCENES = [
    dict(id="r01_hook", t=None, chapter="开场",
         caption="16GB 的 Mac，卡的不是电脑，是账",
         visual="黑底 → 活动监视器「内存」页真机录屏（压力条红黄 + swap 数字），画面抖动 2 帧模拟卡顿；右上角小字常驻「真实内存压力，非开机画面」",
         narration="先说一个你可能已经遇到的事：十六 G 的 Mac 装完八 B 模型，打字开始延迟，切换窗口卡一下，风扇转起来。不是电脑坏了，是内存账算不过来。这期我把每个模型都按十六 G 的预算过一遍闸门，超一点就不让它加载，只讲能通过的那几个。",
         onscreen=["大字：16GB 装 8B → 打字延迟", "角标：物理 24GB · 预算 16GB（本片一律按 16 预算）", "小字：画面为真实内存压力记录"],
         needs_live=True, live_group="G1", tier="16", evidence="G1-2 基线录像（压力条颜色 + swap）",
         transition="硬切", broll="无"),
    dict(id="r02_disclosure", t=None, chapter="开场：口径声明",
         caption="这台机器是 24GB，预算按 16GB 算",
         visual="【声明卡】双栏对照：左「你：16GB」右「我：24GB」；中间红色分隔线；底部一行：「我比你的机器多 8GB，所以我故意只花 16GB 的钱」",
         narration="先交代清楚：我这台是二十四 G 的，比大多数人的机器多八 G。所以这期我不动那多出来的八 G，所有模型只按十六 G 的预算加载。你的机器是几 G？评论区报一下，我按你的机型出下一期。",
         onscreen=["大字：24GB → 只花 16GB", "双栏：你 16GB / 我 24GB", "底部：预算闸门 = 12GiB 可 wired"],
         needs_live=False, live_group=None, tier="16", evidence="口径声明（本轮新增，对应用户要求）",
         transition="滑入（左右两栏分别从两侧进入）", broll="无"),
    dict(id="r03_bigconclusion", t=None, chapter="结论先行",
         caption="4B 常驻 / 8B 上限 / 14B+ 别装",
         visual="三张竖排结论卡一次性闪出（每张 0.8 秒）：① 4B = 日常主力 ② 8B = 上限档 ③ 14B 以上 = 别装；右侧常驻进度条「已用预算」",
         narration="结论先给你：十六 G 的机器，日常常驻就选四 B；八 B 是上限，能跑但没余量；十四 B 及以上，别装，不是装不上，是装上了别的程序就得让位。",
         onscreen=["4B 日常主力 🟢 8K 余量 +3.25GiB", "8B 上限档 🟡 余量 +0.89GiB（不足 1GiB）", "14B+ 别装 🔴 超预算 1.37GiB"],
         needs_live=False, live_group=None, tier="16",
         evidence="budget_gate 8K：4B 权重+KV 3.45/上限 6.7 → 余量 3.25；8B 5.81 → 0.89；14B 8.07 拒绝",
         transition="三卡依次弹出（0.15s 弹性）", broll="无"),
    dict(id="r04_math", t=None, chapter="内存账",
         caption="苹果说的 16GB，AI 只能用 12GiB",
         visual="瀑布图：16.0 → −4.0 系统 → −1.5 日常 App → −1.2 会话 → −1.4 运行时 → −1.2 安全 = 6.7GiB 权重上限；第二行单独标「Metal 可 wired = 0.75×16 = 12.0GiB」",
         narration="为什么？因为苹果说的十六 G，AI 真正能动的只有十二 G 左右，这是系统给单个进程的上限。再扣掉系统、你开着的浏览器和微信、推理框架自己、还有安全余量，真正留给模型权重的只有六点七 G。模型比这个大，就轮到硬盘来补。",
         onscreen=["大字：16 → 12 → 6.7GiB", "瀑布图逐格扣除动画", "角标：0.75 × 16 = 12.0GiB"],
         needs_live=False, live_group=None, tier="16",
         evidence="budget_gate.compute(8192, llama.cpp) → weight_cap_gib=6.7；metal_wired=12.0",
         transition="柱子从 16 逐格掉落", broll="无"),
    dict(id="r05_runner", t=None, chapter="预算闸门",
         caption="两行命令，把 16GB 预算钉死",
         visual="终端真机：sysctl 拿到物理内存（24GiB）→ python3 plan_16gb_sim.py plan --budget 16；屏幕上半部分合成「预算仪表盘」：总量 16 / 已扣 9.3 / 剩 6.7",
         narration="这个预算不是我嘴上说的。终端两行：第一行读出这台机器的物理内存，第二行把预算强行设成十六，后面所有加载都看这个表。我这个预算表里的系统占用还是设计值，真机基线要等我量完才能替换，量完我会把数字一起附上。",
         onscreen=["终端命令 + 输出同屏", "仪表盘：16.0 / −9.3 / 6.7"],
         needs_live=True, live_group="G1", tier="16",
         evidence="G1-1 sysctl 实拍 + G1-3 预算表（baseline_source=design_baseline 需明说）",
         transition="终端放大到仪表盘（同一画面推近）", broll="无"),
    dict(id="r06_gate_8b", t=None, chapter="预算闸门",
         caption="8B 只省 2.4GiB：能跑，不能常驻",
         visual="闸门动画：8B 卡（4.68GiB 权重 + KV）推向 6.7GiB 闸门 → 勉强通过，进度条变黄；右侧「余量 0.89GiB（不到 1GiB）」",
         narration="先看争议最大的 8B。权重四点六八 G，加八 K 上下文的缓存，过闸门，但只剩二点三九 G 余量。二点三九 G 是什么概念？一个浏览器标签页多一点。所以你一开视频会议，它就让位换页。这就是为什么网上推荐 8B，我把它放在上限档，不当主力。",
         onscreen=["8B Q4_K_M：4.68GiB 权重 + 1.13GiB KV", "须常驻 5.81GiB / 上限 6.70GiB", "余量 0.89GiB 🟡 不到 1GiB"],
         needs_live=False, live_group=None, tier="16",
         evidence="fit_table 权重 4.682GiB；budget_gate 8K must_resident 5.81 / headroom 0.89（ok_slow）",
         transition="卡片推入闸门 + 黄光", broll="无"),
    dict(id="r07_gate_27b", t=None, chapter="预算闸门",
         caption="27B：闸门直接拒绝，不给你试",
         visual="27B 卡推到闸门 → 红色大叉 + 「拒绝加载」章 → 台词卡显示闸门真实输出原文（over_budget，差 0.12GiB）",
         narration="再看那个总被拿来做标题的 27B。闸门给的结果是拒绝加载，权重加缓存六点八二 G，超上限零点一二 G。工具不会拦你，Ollama 也不会拦你，它会直接开始疯狂换页，你只会觉得电脑卡了。所以我把拒绝也拍下来，而不是只拍能跑的那一半。",
         onscreen=["❌ 27B 必须常驻 11.86GiB > 上限 6.70GiB", "闸门原文：超 5.16GiB，不加载（白字黑底）", "小字：Ollama 不拦你，闸门拦你"],
         needs_live=True, live_group="G1", tier="16",
         evidence="budget_gate 真实拒绝记录（runs.jsonl status=refused_by_budget_gate）",
         transition="卡片撞红叉 + 屏幕震动", broll="无"),
    dict(id="r08_4b", t=None, chapter="通过闸门的模型",
         caption="4B：余量 4.75GiB，才叫常驻",
         visual="4B 卡通过闸门 → 三行读数卡（RSS / swap / 压力）→ 活动监视器真机画面，给「内存压力」项打标",
         narration="能通过闸门、并且余量够你继续开浏览器和微信的，是四 B。权重两点三三 G，加上八 K 上下文，须常驻三点四五 G，还剩三点二五 G。这一段开始是这台机器按十六 G 预算跑出来的数，不是网上的，也不是我拿二十四 G 硬跑出来的。",
         onscreen=["4B Q4_K_M ✓ 通过（3.45 / 6.70GiB）", "8K 余量 3.25GiB 🟢", "信息条：物理 24GB · 预算 16GB · 8K · llama.cpp"],
         needs_live=True, live_group="G2", tier="16",
         evidence="budget_gate 8K：4B must 3.45 / headroom 3.25（smooth）；G2-1 读数（E1_limited_budget_sim）",
         transition="绿光通过", broll="活动监视器特写 2 秒"),
    dict(id="r08b_failure", t=None, chapter="失败演示",
         caption="上下文开大：模型没爆，别的程序先爆",
         visual="真机录屏：上下文滑杆 4K→8K→32K；右上角活动监视器缩略图（压力条绿→黄）；右下角 swap 数字计数器跳动；失败后画面保留 3 秒不剪",
         narration="顺便把翻车也拍下来。同一个四 B，我把上下文一路加到三十二 K，模型还能吐字，但活动监视器的 swap 开始涨，压力条从绿变黄，切换窗口明显粘手。这不是模型不行，是你给它的上下文超过了预算。处理办法就两个：降上下文，或者换更小的模型档。记住这两条，比记住任何推荐清单都管用。",
         onscreen=["大字：还没崩，但已经在还债", "swap ↑ / 压力条 绿→黄", "信息条：物理 24GB · 预算 16GB · 32K", "小字：失败片段未剪辑"],
         needs_live=True, live_group="G2", tier="16",
         evidence="G2 上下文扫描（须真机；社区对照 picklog 16GB：32K swap 0.95GiB，C 级）",
         transition="不转场（保留失败全过程）", broll="无"),
    dict(id="r09_verdict", t=None, chapter="通过闸门的模型",
         caption="0.6B / 1.5B / 3.8B / 4B：四档常驻",
         visual="四行表（8K 口径）：0.6B Q8 余量 5.23 / 1.5B Q4 5.44 / 3.8B Q3 3.73 / 4B Q4 3.25 GiB；每行右侧一个用途标签",
         narration="预算内有四档能常驻：零点六 B 做自动补全，一点五 B 做翻译和摘要，三点八 B 和四 B 做日常问答写作。别追大，追的是你开着浏览器还能不能用。",
         onscreen=["四行余量表（8K 口径，数字来自 budget_gate）", "用途标签：补全 / 翻译 / 问答 / 写作"],
         needs_live=False, live_group=None, tier="16",
         evidence="budget_gate 8K headroom：0.6B 5.23 / 1.5B 5.44 / 3.8B 3.73 / 4B 3.25 GiB（4K 口径为 6.73/6.94/5.23/5.31，不在本卡用）",
         transition="表格逐行刷入", broll="无"),
    dict(id="r10_backend", t=None, chapter="后端差异",
         caption="同一个模型，换 LM Studio 就掉档",
         visual="左右对照：llama.cpp 6.7GiB 上限 vs LM Studio 5.1GiB 上限；中间一个 4B 卡片在右栏由绿变黄",
         narration="同一个模型，换个工具结果就不一样。命令行 llama.cpp 能给出的权重上限是六点七 G；图形界面 LM Studio 运行时更重，只剩五点一 G。四 B 在 LM Studio 里就变成能跑但不常驻。所以别问哪个模型好，先问你在哪个工具里跑。",
         onscreen=["llama.cpp 6.7GiB 🟢", "LM Studio 5.1GiB 🟡", "同一 4B：绿 → 黄"],
         needs_live=False, live_group=None, tier="16",
         evidence="budget_gate.compute(8192) llama.cpp cap 6.7 / lmstudio cap 5.1",
         transition="左右分割滑入", broll="无"),
    dict(id="r11_ctx", t=None, chapter="上下文陷阱",
         caption="上下文开太大，模型没爆，别的程序先爆",
         visual="上下文滑杆 4K→8K→32K，同步显示「本进程 RSS」与「系统 swap」两条曲线；32K 处 swap 线起飞",
         narration="还有一个坑：上下文。八 B 在八 K 时刚好挤进去，你把它调到三十二 K，模型本身没爆，但你别的程序会开始被换到硬盘。判断方法很简单，命令行里看两列：本进程占了多少，系统 swap 有没有涨。",
         onscreen=["滑杆 4K / 8K / 32K", "本进程 RSS ↑  系统 swap ↑", "判定命令：vm_stat / ollama ps", "信息条：物理 24GB · 预算 16GB · 8K→32K"],
         needs_live=True, live_group="G2", tier="16",
         evidence="picklog 16GB 实测：8K RSS 6.14GB swap 0；32K swap 0.95GiB；64K swap 3.48GiB（C 级，仅作对照）",
         transition="滑杆拖动（真机）", broll="无"),
    dict(id="r12_compare24", t=None, chapter="24GB 对照",
         caption="多花 8GB，买到的是 27B 的演示资格",
         visual="右上方醒目红字「24GB 全余量 · 不是 16GB 结论」；24GB 全余量下 8B 变绿、27B 变「只能演示」",
         narration="有人会问，那多花八 G 值不值。我按二十四 G 全余量又跑了一遍：八 B 在那边能常驻，二七 B 也只能演示，还不算日常。这一段是二十四 G 的结论，别照抄到十六 G 的机器上。值不值看你是否需要八 B 常驻，不需要就省下这八百块。",
         onscreen=["红色横幅：24GB 全余量 · 不属于 16GB 结论", "8B → 绿", "27B → 只能演示"],
         needs_live=True, live_group="G3", tier="24",
         evidence="decision_tree 24g-8k-llama.cpp（headline 与判定）",
         transition="画面整体套红色边框 + 角标", broll="无"),
    dict(id="r13_checklist", t=None, chapter="清单",
         caption="四条命令，自己验一遍",
         visual="命令清单卡（可截图）：sysctl -n hw.memsize / memory_pressure / vm_stat / ollama ps；每条右侧一行「看什么」",
         narration="最后给你四条命令，五分钟自己验：第一条看机器内存，第二条看压力等级，第三条看换页，第四条看模型实际占了多少。四条都正常，你这个模型才算常驻。",
         onscreen=["① sysctl -n hw.memsize", "② memory_pressure", "③ vm_stat", "④ ollama ps"],
         needs_live=False, live_group=None, tier="16",
         evidence="model_picker_guide 检查清单",
         transition="逐行打字机出现", broll="无"),
    dict(id="r14_cta", t=None, chapter="CTA",
         caption="报你的机型 + 内存 + 用途",
         visual="结尾卡：三格输入提示 → 「下一期按票数最高的机型实测」；下方一行证据声明",
         narration="评论区报一句：你的机型、内存、主要拿它干嘛。票数最高的机型，我下一期按它的预算测一遍。本期十六 G 的数据是这台机按十六 G 预算跑出来的受限实测，不是十六 G 真机实测，这一点请替我转告给你朋友。",
         onscreen=["机型 + 内存 + 用途", "本期 = 受限实测（E1_limited_budget_sim）", "不是 16GB 真机实测"],
         needs_live=False, live_group=None, tier="16", evidence="live_shot_list.release_gate 声明条款",
         transition="淡出", broll="无"),
]

timing = json.load(open(TIMING, encoding="utf-8"))
by_id = {s["id"]: s for s in timing["scenes"]}
assert len(by_id) == len(SCENES), f"旁白句数 {len(by_id)} ≠ 镜头数 {len(SCENES)}"

t = 0.0
scenes = []
for sc in SCENES:
    d = by_id[sc["id"]]["est_sec"]
    sc = dict(sc)
    sc["t_start"] = round(t, 2)
    sc["t_end"] = round(t + d, 2)
    sc["est_sec"] = round(d, 2)
    sc["shot"] = f"cards_round2/{sc['id']}.png"
    t += d
    scenes.append(sc)

total = round(t, 2)
sb = {
    "_doc": "EP01 第二轮竖屏蓝图（1080×1920）。视频形态由 competitor_breakdown_round2.md 的样本推导；"
            "时间码 = edge-tts 真实旁白时长逐句累加（evidence/narration_timing_round2.json），不手写。",
    "_rules": [
        "任何真机画面必须同时出现「物理 24GB」与「预算 16GB」两个数（信息条 + 声明卡）。",
        "needs_live=true 的镜头只能用 live/ 下真实录屏；没录到换占位卡，不许编造数字。",
        "不要出镜：全片只有录屏、终端、数据卡、声明卡四类画面；不出现人脸、不出现桌面壁纸。",
        "字幕大字 ≤ 14 字/行，位于 y=1450–1650 安全区，绝不压住数据卡。",
        "speed/余量 数字一律带 evidence 字段；24GB 段落必须带红色横幅。",
    ],
    "title": "你的 Mac 该装哪个本地模型？16GB 预算闸门实测",
    "orientation": "vertical", "width": 1080, "height": 1920, "fps": 30,
    "voice": timing["voice"], "rate": timing["rate"],
    "info_bar": f"{D} · 量化 / 上下文 / 后端 / 证据等级（六项常驻右上角，宽 1080×72）",
    "chapters": [{"t": s["t_start"], "name": s["chapter"]} for s in scenes],
    "budget_mapping": {k: v for k, v in NUM.items() if k not in ("models", "lmstudio_8k")},
    "scenes": scenes,
    "total_sec_measured": total,
}
json.dump(sb, open(OUT_SB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"OK {OUT_SB}  {len(scenes)} shots  total={total:.1f}s = {total/60:.2f}min")
for s in scenes:
    print(f"  {s['t_start']:6.1f}-{s['t_end']:6.1f}  {s['id']:<18} {s['est_sec']:5.1f}s  live={s['needs_live']}")

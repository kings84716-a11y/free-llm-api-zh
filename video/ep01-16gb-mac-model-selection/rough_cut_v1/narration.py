#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 旁白稿（唯一文本源）

9 镜 / 目标 4:10（250s）/ 竖屏 1080x1920 / 不出镜
所有数字一律从 numbers.json 读，禁止手写 —— 改数字只改 build_numbers.py。

脚本内约定（改词前必读）
------------------------
1. 本版**没有真机**：任何镜头都不说「我实测」「我测出来」；速度一律说「待真机测量」。
2. 27B 超支 = 5.16GiB（8K 口径 / 预算闸门）。round3 里的 0.12 / 3.66 两个数**禁用**。
3. 4B 余量 = 3.25GiB，8B 余量 = 0.89GiB（heavy 口径）。4.75 / 2.39 是 light 旧口径，**禁用**。
4. 片尾声明顺序：先 CTA（报机型），最后一句是「测试方法见简介」，不是免责声明。
"""
import json
import os
import sys

RC = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(RC, "numbers.json"), encoding="utf-8"))
M = N["models"]

CAP = N["weight_cap_gib"]                 # 6.7
WIRED = N["metal_wired_gib_16"]           # 12.0
M4B = M["4B Q4_K_M"]
M8B = M["8B Q4_K_M"]
M27 = M["27B UD-IQ3_XXS"]
M14 = M["14B Q3_K_M"]
M4B3 = M["4B Q3_K_M"]
M7B = M["7B Q4_K_M"]
M38 = M["3.8B Q3_K_M"]
M06 = M["0.6B Q8_0"]

# ---- 画面/口播都从这里取（避免口播和卡片两套数）
V = {
    "phy": N["physical_ram_gb"],            # 24
    "bud": N["budget_ram_gb"],              # 16
    "os": N["baseline"]["os_gib"],          # 4.0
    "apps": N["baseline"]["daily_apps_gib"],# 1.5
    "sess": N["baseline"]["session_gib"],   # 1.2
    "rt": N["baseline"]["runtime_gib"],     # 1.4
    "safe": N["baseline"]["safety_gib"],    # 1.2
    "cap": CAP,                             # 6.7
    "wired": WIRED,                         # 12.0
    "cap_lms": N["lms_weight_cap_gib"],     # 5.1
    "w4b": M4B["weight_gib"], "kv4b": M4B["kv_8k_gib"], "hr4b": M4B["headroom_8k_gib"],
    "w8b": M8B["weight_gib"], "kv8b": M8B["kv_8k_gib"], "hr8b": M8B["headroom_8k_gib"],
    "w27": M27["weight_gib"], "over27": M27["over_8k_gib"], "v27": 0.77,
    "over14": M14["over_8k_gib"],
    "kv4b32": M4B["kv_32k_gib"], "over4b32": M4B["over_32k_gib"],
    "w38": M38["weight_gib"], "hr38": M38["headroom_8k_gib"],
    "hr38_32k": M38["headroom_32k_gib"],
    "w06": M06["weight_gib"], "hr06_32k": M06["headroom_32k_gib"],
    "over7b": M7B["over_8k_gib"],
}

SCENES = [
    # ======================================================= 1 · 0:00–0:09
    dict(
        id="s1_hook",
        title="钩子｜闸门拒绝 27B",
        t_start_s=0.0,
        target_sec=8.0,
        age="开场即结果，不铺垫",
        narration=(
            f"网上都在说，十六 G 能跑二十七 B。"
            f"那今天就先把它拦在门外。"
        ),
        caption="网上都说 16G 能跑 27B。今天我们把它拦在门外。",
        visual="static/mem_bar.png",
        visual_kind="card",
        motion="punch_in",
        needs_live=False,
        on_screen=[
            "16GB 能跑 27B？",
            "预算闸门：⛔ 拒绝",
        ],
        evidence="E2 预算账",
        numbers_used=["27B"],
        note="第 9 秒进第 2 镜：拒绝原文上屏（模拟终端样式，标注「待真机替换」）",
    ),
    # ======================================================= 2 · 0:09–0:24
    dict(
        id="s2_gate_reject",
        title="钩子②｜27B 拒绝原文 + 口径一句话",
        t_start_s=8.0,
        target_sec=16.0,
        age="全片最强画面前移；口径压成一句",
        narration=(
            f"结果很干脆：不让进。"
            f"权重加八 K 上下文的 KV，一共十一点八六 G，超了预算上限 {CAP} G，多了 {V['over27']} G。"
            f"为什么是 {CAP}？因为机器物理 {V['phy']} G，但这期我只花 {V['bud']} G 的钱。"
            f"物理 {V['phy']}，预算 {V['bud']}，这一句就够，后面不再解释。"
        ),
        caption=f"27B 权重 10.18 + KV 0.50 = 11.86G，超上限 {CAP}G 共 {V['over27']}G",
        visual="term/gate_reject_27b.png",
        visual_kind="terminal_mock",
        motion="slide_up",
        needs_live=True,
        live_shot_id="G1-4",
        placeholder_label="占位 · 模拟终端 · 待真机替换",
        on_screen=[
            f"物理 {V['phy']}GB · 预算 {V['bud']}GB",
            "⛔ over_budget",
        ],
        evidence="E2 预算闸门实算",
        numbers_used=["11.86", "5.16", "6.70", "10.18", "0.50"],
        note="真机替换 = plan_16gb_sim.py run --budget 16 的原始输出；本版是同样格式的模拟终端",
    ),
    # ======================================================= 3 · 0:24–0:54
    dict(
        id="s3_verdict",
        title="结论先行｜一句话三档",
        t_start_s=24.0,
        target_sec=14.0,
        age="装之前先知道答案（收藏动机）",
        narration=(
            f"结论先给你：十六 G 的 Mac，八 K 上下文、llama.cpp，"
            f"主力四 B；八 B 是上限，只剩 {V['hr8b']} G；十四 B 往上别装。"
        ),
        caption=f"16GB 结论：4B 主力 / 8B 上限 / 14B+ 别装",
        visual="static/verdict_3tier.png",
        visual_kind="card",
        motion="none",
        needs_live=False,
        on_screen=["4B 主力", f"8B 上限（余 {V['hr8b']}G）", "14B+ 别装"],
        evidence="E2 预算账",
        numbers_used=["4B", "8B", "0.89"],
        note="三档卡逐条点亮，不做大段声明",
    ),
    # ======================================================= 4 · 0:54–1:26
    dict(
        id="s4_waterfall",
        title="16GB 内存瀑布账",
        t_start_s=38.0,
        target_sec=20.0,
        age="结论的依据；六项减法，一屏讲完",
        narration=(
            f"十六 G 不是全给模型的。系统先吃 {V['os']} G，"
            f"你的日常 App 常驻 {V['apps']}，会话缓存 {V['sess']}，"
            f"推理运行时最坏 {V['rt']}，再留 {V['safe']} 的安全余量。"
            f"十六减完，只剩 {CAP} G 能放权重。"
            f"另外，Metal 能锁住的内存是零点七五乘十六，也就是 {V['wired']} G，"
            f"按十六算，不是按二十四算。"
        ),
        caption=f"16 − 4.0 − 1.5 − 1.2 − 1.4 − 1.2 = {CAP}GiB",
        visual="static/waterfall.png",
        visual_kind="card",
        motion="waterfall",
        needs_live=False,
        on_screen=[
            f"16.0 − 4.0 − 1.5 − 1.2 − 1.4 − 1.2 = {CAP} GiB",
            f"Metal wired = 0.75×16 = {V['wired']} GiB",
        ],
        evidence="E2（基线为 design_baseline 设计值，真机基线待量）",
        numbers_used=["16.0", "4.0", "1.5", "1.2", "1.4", "6.70", "12.0"],
        note="系统占用 4.0 是设计值 → 角标必须写「设计值」，不许说成实测",
    ),
    # ======================================================= 5 · 1:26–1:54
    dict(
        id="s5_steps",
        title="五步法｜可照着做的流程",
        t_start_s=58.0,
        target_sec=24.0,
        age="从审计转成方法；五步各一句，不展开",
        narration=(
            f"方法就五步。第一步，看机器：sysctl 查内存和型号。"
            f"第二步，量基线：你平时开着多少 App。"
            f"第三步，定用途：聊天、写代码、看图，只选一个。"
            f"第四步，选后端和量化：LM Studio 运行时更重，上限只有 {V['cap_lms']} G，"
            f"比 llama.cpp 少一点六 G。"
            f"第五步，装完自己验：看吞吐、看内存压力、看 swap。"
        ),
        caption="①看机器 ②量基线 ③定用途 ④选后端量化 ⑤验证",
        visual="static/five_steps.png",
        visual_kind="card",
        motion="step_reveal",
        needs_live=False,
        on_screen=[
            "①看机器 ②量基线 ③定用途 ④选后端+量化 ⑤验证",
            f"llama.cpp 上限 {CAP} / LM Studio 上限 {V['cap_lms']}",
        ],
        evidence="E2 + 方法定义（model_picker_guide §1）",
        numbers_used=["6.70", "5.1", "1.6"],
        note="每一步给一条命令，第 8 镜汇总，不在这里展开",
    ),
    # ======================================================= 6 · 1:54–2:34
    dict(
        id="s6_choice_4b",
        title="首选 4B｜账 + 8K vs 32K",
        t_start_s=82.0,
        target_sec=32.0,
        age="唯一正解，给余量和边界",
        narration=(
            f"首选说一下四 B。Q 四 K M 的权重 {V['w4b']} G，"
            f"八 K 上下文再加 {V['kv4b']} G，合计三点四五，"
            f"离上限还剩 {V['hr4b']} G。这 {V['hr4b']} 就是你能开浏览器、开编辑器的空间。"
            f"但上下文别贪：同样一个模型，上下文拉到三十二 K，"
            f"KV 就涨到 {V['kv4b32']} G，合计六点八三，超了 {V['over4b32']} G，直接不放行。"
        ),
        caption=f"4B Q4_K_M：2.33 + {V['kv4b']} = 3.45G，余 {V['hr4b']}G；32K 超 {V['over4b32']}G",
        visual="static/choice_4b.png",
        visual_kind="card",
        motion="two_state",
        needs_live=False,
        on_screen=[
            f"4B Q4_K_M @8K ✅ 余量 {V['hr4b']} GiB",
            f"4B Q4_K_M @32K ⛔ 超 {V['over4b32']} GiB",
        ],
        evidence="E2 预算账",
        numbers_used=["2.33", "1.12", "3.45", "3.25", "4.50", "6.83", "0.13"],
        note="这是全片第一次出现「装完有多少余量」，是观众最想要的那句",
    ),
    # ======================================================= 7 · 2:34–3:24
    dict(
        id="s7_try_two",
        title="两个可试｜8B 上限 + 3.8B 长上下文",
        t_start_s=114.0,
        target_sec=40.0,
        age="给「想再往上一步」的人一个诚实选择",
        narration=(
            f"想再往上，两个可以试，而且各有各的用处。"
            f"选型其实就一句话：谁的余量，还不够你日常开着的那堆 App 吃。"
            f"一个是八 B：权重 {V['w8b']} G，加 KV 合计五点八一，放行，剩 {V['hr8b']} G，"
            f"文案能写得更长一点，代价是开多一点就压不动。"
            f"另一个是三点八 B：十六 G 里最宽敞的一个，"
            f"八 K 余 {V['hr38']} G，上下文开到三十二 K 还在预算里，余 {V['hr38_32k']} G。"
            f"代价是它更小，复杂任务别指望它。"
        ),
        caption=f"8B 余 {V['hr8b']}G（贴边）｜3.8B 余 {V['hr38']}G（最宽敞）",
        visual="static/try_two.png",
        visual_kind="card",
        motion="split",
        needs_live=False,
        on_screen=[
            f"8B Q4_K_M @8K ✅ 余量 {V['hr8b']} GiB — 贴边",
            f"3.8B Q3_K_M @8K ✅ 余量 {V['hr38']} GiB — 宽敞",
        ],
        evidence="E2 预算账",
        numbers_used=["4.68", "5.81", "0.89", "1.97", "2.97", "3.73"],
        note="速度不报数（待真机测量），只说代价",
    ),
    # ======================================================= 8 · 3:24–3:36
    dict(
        id="s8_avoid",
        title="两个避雷｜14B / 27B / 7B",
        t_start_s=154.0,
        target_sec=21.0,
        age="观众最爱看的「别买/别装」；12 秒快打",
        narration=(
            f"要避开的是十四 B 和更大的。十四 B 三点量化超 {V['over14']} G，"
            f"二十七 B 超 {V['over27']} G，七 B 的 Q 四都超 {V['over7b']} G。"
            f"看到有人推荐十六 G 装这些，先让他报上下文和量化档。"
        ),
        caption=f"⛔ 14B 超 {V['over14']}G｜27B 超 {V['over27']}G｜7B Q4 超 {V['over7b']}G",
        visual="static/avoid.png",
        visual_kind="card",
        motion="stamp",
        needs_live=False,
        on_screen=[
            f"14B Q3_K_M ⛔ 超 {V['over14']} GiB",
            f"27B UD-IQ3_XXS ⛔ 超 {V['over27']} GiB",
            f"7B Q4_K_M ⛔ 超 {V['over7b']} GiB",
        ],
        evidence="E2 预算闸门",
        numbers_used=["1.37", "5.16", "2.46"],
        note="与第 1/2 镜呼应：这就是开场那台被拦在门外的机器",
    ),
    # ======================================================= 9 · 3:36–3:48
    dict(
        id="s9_demo_placeholder",
        title="装完能干嘛｜demo 占位",
        t_start_s=175.0,
        target_sec=17.0,
        age="补 round3 指出的最大缺口：使用类内容",
        narration=(
            f"装完能干什么？这一段本来要给你看三个真实任务：改邮件、读长文、写脚本。"
            f"但这版还没有真机，所以这里先留白，等真机录完补上，速度数字到时候一起给。"
        ),
        caption="【待真机替换】4B 三个真实任务 demo：改邮件 / 读长文 / 写脚本",
        visual="static/demo_slot.png",
        visual_kind="placeholder",
        motion="none",
        needs_live=True,
        live_shot_id="G2-6",
        placeholder_label="占位 · 待真机拍摄 · 不含任何实测画面",
        on_screen=[
            "DEMO 占位 · 待真机",
            "改邮件 / 读长文 / 写脚本",
            "速度：待真机测量",
        ],
        evidence="—",
        numbers_used=[],
        note="round3 新增的唯一一段，本版只能用占位卡；不假装有 demo",
    ),
    # ======================================================= 10 · 3:48–4:02
    dict(
        id="s10_verify",
        title="四步验证｜命令 + 边界",
        t_start_s=192.0,
        target_sec=30.0,
        age="唯一可照做的东西，必须留够读题时间",
        narration=(
            f"装完别只看能不能聊。跑这几步：先 load，看权重真读进来了没；"
            f"再 bench，看提示处理和生成两个吞吐；然后 vm_stat 看 swap 有没有从零起涨；"
            f"最后 memory_pressure，看压力是不是从绿变黄。变了，就降一档上下文。"
            f"记住一句话：闸门放行，不等于你的十六 G 一定不换页。"
        ),
        caption="load / bench / vm_stat / memory_pressure —— 放行 ≠ 不换页",
        visual="static/verify_cmds.png",
        visual_kind="card",
        motion="none",
        needs_live=False,
        on_screen=[
            "sysctl -n hw.memsize hw.model",
            "llama-server -m … -c 8192",
            "llama-bench -m … -p 512 -n 128",
            "vm_stat | head -8 · memory_pressure | tail -3",
            "⚠ 放行 ≠ 不换页",
        ],
        evidence="方法定义",
        numbers_used=[],
        note="命令是通用 llama.cpp 命令，不冒充本机输出",
    ),
    # ======================================================= 11 · 4:02–4:10
    dict(
        id="s11_cta",
        title="CTA + 证据边界声明",
        t_start_s=222.0,
        target_sec=24.0,
        age="最后一句是 CTA 和出处，不是免责",
        narration=(
            f"最后给你一个最省事的判断法：你的十六 G 要是还剩六点七 G 以上能给模型，就按这档选；"
            f"不够，就往下让一档。你的机型、内存、用途打在评论区，我按这本账帮你算。"
            f"方法和复现命令在简介里。"
        ),
        caption="报：机型 + 内存 + 用途 → 我按这本账帮你算",
        visual="static/cta_boundary.png",
        visual_kind="card",
        motion="none",
        needs_live=False,
        on_screen=[
            "报机型 + 内存 + 用途",
            "测试方法 / 复现命令 → 简介",
            "预算账（E2）· 0 条真机实测 · 非 16GB 真机实测",
            "系统占用为设计值，真机基线待量",
        ],
        evidence="证据边界",
        numbers_used=[],
        note="声明放片尾小字，不做独立声明镜；顺序=先 CTA 后出处",
    ),
]

TARGET_TOTAL = 250.0

out = {
    "version": "rough-cut-v1",
    "label": "受限预算方法演示版 · rough cut（非发布版）",
    "voice": "zh-CN-YunxiNeural",
    "rate": "+12%",
    "canvas": {"w": 1080, "h": 1920, "fps": 30},
    "target_total_sec": TARGET_TOTAL,
    "number_source": "rough_cut_v1/numbers.json (build_numbers.py ← budget_gate.py 现算)",
    "values": V,
    "scenes": SCENES,
}

json.dump(out, open(os.path.join(RC, "narration_draft.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

print(f"✅ narration_draft.json: {len(SCENES)} 镜, 目标 {TARGET_TOTAL}s")
tot = sum(s["target_sec"] for s in SCENES)
print(f"   目标时长合计 {tot}s")
for s in SCENES:
    print(f"   {s['id']:22s} {s['t_start_s']:6.1f}–{s['t_start_s']+s['target_sec']:6.1f}  "
          f"{s['target_sec']:4.0f}s  {len(s['narration']):3d}字")

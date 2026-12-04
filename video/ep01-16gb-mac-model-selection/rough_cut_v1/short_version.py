#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 rough-cut-v1 抖音短版（45–60s）脚本 + 分镜。

只出脚本，不合成（主 rough cut 优先，不被替代）。
结构与主片同源：钩子(9s) → 结论(8s) → 一条账(10s) → 首选(10s) → 避雷(8s) → CTA(6s)
"""
import json
import os

RC = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(RC, "numbers.json"), encoding="utf-8"))
M = N["models"]
CAP = N["weight_cap_gib"]
M4B, M8B, M27, M14, M7B, M38 = M["4B Q4_K_M"], M["8B Q4_K_M"], M["27B UD-IQ3_XXS"], M["14B Q3_K_M"], M["7B Q4_K_M"], M["3.8B Q3_K_M"]

SHORT = {
    "version": "short-v1-douyin",
    "platform": "抖音 / 视频号（竖屏 1080x1920）",
    "target_sec": [45, 60],
    "status": "脚本已定稿，未合成（主 rough cut 优先）",
    "source": "从 rough-cut-v1 主片裁剪 + 重写，数字同源 numbers.json",
    "rules": [
        "前 3 秒必须出结果（27B 被拒），不做自我介绍",
        "全片只留一条账（27B 的 5.16G 超支），不铺瀑布",
        "速度一律说「待真机测量」，不报 tok/s",
        "片尾 3 秒 CTA，不放免责长句，声明进简介置顶",
    ],
    "shots": [
        {
            "id": "ds1", "t": "0:00–0:03", "dur": 3,
            "narration": "网上说十六 G 能跑二十七 B。今天当着机器把它拦下。",
            "caption": "16G 跑 27B？先拦下再说",
            "visual": "mem_bar.png 快推 + 红字 ⛔",
            "reuse_from": "s1_hook",
        },
        {
            "id": "ds2", "t": "0:03–0:12", "dur": 9,
            "narration": f"权重十点一八，加八 K 的 KV 零点五，一共十一点八六，超上限 {CAP} G，多了 {M27['over_8k_gib']} G。机器物理 {N['physical_ram_gb']} G，这期只花 {N['budget_ram_gb']} G 的钱。",
            "caption": f"11.86G vs 上限 {CAP}G → 超 {M27['over_8k_gib']}G",
            "visual": "模拟终端拒绝原文（待真机替换）",
            "reuse_from": "s2_gate_reject",
        },
        {
            "id": "ds3", "t": "0:12–0:20", "dur": 8,
            "narration": f"十六 G 的答案就三档：四 B 当主力，八 B 是上限、只剩 {M8B['headroom_8k_gib']} G，十四 B 往上别装。",
            "caption": f"4B 主力｜8B 上限（余 {M8B['headroom_8k_gib']}G）｜14B+ 别装",
            "visual": "verdict_3tier.png",
            "reuse_from": "s3_verdict",
        },
        {
            "id": "ds4", "t": "0:20–0:30", "dur": 10,
            "narration": f"为什么上限是 {CAP}？十六减系统四、日常 App 一点五、会话一点二、运行时一点四、安全一点二，只剩 {CAP}。",
            "caption": f"16 − 4.0 − 1.5 − 1.2 − 1.4 − 1.2 = {CAP}",
            "visual": "waterfall.png（数字逐条砸下）",
            "reuse_from": "s4_waterfall（压缩版）",
        },
        {
            "id": "ds5", "t": "0:30–0:40", "dur": 10,
            "narration": f"所以首选四 B：权重二点三三，加八 K 的 KV 一点一二，合计三点四五，还剩 {M4B['headroom_8k_gib']} G 给你开浏览器。上下文别拉到三十二 K，一拉就超 {M4B['over_32k_gib']} G。",
            "caption": f"4B：3.45G / 余 {M4B['headroom_8k_gib']}G；32K 直接超 {M4B['over_32k_gib']}G",
            "visual": "choice_4b.png（8K ✅ / 32K ⛔ 两态）",
            "reuse_from": "s6_choice_4b",
        },
        {
            "id": "ds6", "t": "0:40–0:48", "dur": 8,
            "narration": f"想宽松就三点八 B，八 K 余 {M38['headroom_8k_gib']} G。别碰十四 B 和二十七 B，一个超 {M14['over_8k_gib']} G，一个超 {M27['over_8k_gib']} G。",
            "caption": f"3.8B 余 {M38['headroom_8k_gib']}G｜14B ⛔｜27B ⛔",
            "visual": "avoid.png 印章快打",
            "reuse_from": "s7 + s8",
        },
        {
            "id": "ds7", "t": "0:48–0:55", "dur": 7,
            "narration": "你的机型、内存、用途打在评论区，我按这本账帮你算。方法在简介。",
            "caption": "报机型 + 内存 + 用途",
            "visual": "cta.png + 片尾小字「预算账 E2 · 0 条真机实测」",
            "reuse_from": "s11_cta",
        },
    ],
    "total_sec": 55,
    "cover": {
        "text": f"16G Mac 能跑哪个模型？\n8B 只剩 {M8B['headroom_8k_gib']}G",
        "sub": "27B 被预算闸门拒绝",
        "note": "封面数字必须与正片一致（0.89G），不得写 2.39",
    },
    "pinned_comment": (
        f"本期是预算账（E2）：物理 {N['physical_ram_gb']}G 的机器按 {N['budget_ram_gb']}G 预算守门，"
        f"系统占用是设计值（未量真机基线），0 条 16GB 真机实测。"
        f"复现：budget_gate.py --candidates evidence/fit_table.json"
    ),
}

out = os.path.join(RC, "short_v1_douyin.json")
json.dump(SHORT, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"✅ {out}: {len(SHORT['shots'])} 镜, {SHORT['total_sec']}s")

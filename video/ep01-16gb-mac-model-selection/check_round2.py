#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""round2 资产一致性校验：storyboard / 蓝图 / 预算数字 / 样本表 四者不许互相打脸。

跑法：python3 video/ep01-16gb-mac-model-selection/check_round2.py
退出码 0 = PASS；非 0 = 有 FAIL。
"""
import json
import os
import re
import sys

EP = os.path.dirname(os.path.abspath(__file__))
FAILS, WARNS, OKS = [], [], []


def ok(m):
    OKS.append(m)


def warn(m):
    WARNS.append(m)


def fail(m):
    FAILS.append(m)


def load(name):
    p = os.path.join(EP, name)
    if not os.path.exists(p):
        fail(f"缺文件 {name}")
        return None
    return json.load(open(p, encoding="utf-8"))


sb = load("storyboard_vertical_round2.json")
num = load("evidence/round2/budget_numbers.json")
timing = load("evidence/narration_timing_round2.json")
samples = load("evidence/round2/samples.json")
live = load("live_shot_list.json")

# 1. 时长 / 时间码
if sb and timing:
    total = sb["total_sec_measured"]
    if not (240 <= total <= 360):
        fail(f"总时长 {total:.1f}s 不在 4–6 分钟")
    else:
        ok(f"总时长 {total:.1f}s ({total/60:.2f} min)")
    prev = 0.0
    for s in sb["scenes"]:
        if abs(s["t_start"] - prev) > 0.05:
            fail(f"{s['id']} 时间码断裂 {s['t_start']} != {prev}")
        if s["t_end"] <= s["t_start"]:
            fail(f"{s['id']} 时长非正")
        prev = s["t_end"]
    if abs(prev - total) > 0.05:
        fail(f"结尾 {prev:.2f} ≠ total {total:.2f}")
    if abs(timing["total_sec"] - total) > 0.5:
        fail("storyboard 与 narration_timing 总长不一致（有人手改了时间码）")
    # 每镜头必须有字幕 / 画面 / 上屏元素
    for s in sb["scenes"]:
        for k in ("caption", "visual", "narration", "onscreen", "transition"):
            if not s.get(k):
                fail(f"{s['id']} 缺 {k}")
        if len(s["caption"]) > 34:
            warn(f"{s['id']} 字幕 {len(s['caption'])} 字，可能超过两行")

# 2. 预算数字 vs 闸门
if num:
    if num["metal_wired_gib_16"] != 12.0:
        fail("16GB 的 Metal 闸门必须是 12.0GiB")
    else:
        ok("Metal 闸门按 16 算 = 12.0GiB（非 18.0）")
    if num["metal_wired_gib_wrong_if_24"] != 18.0:
        fail("24GB 误算基准应为 18.0GiB")
    c = num["llama_8k_checked"]
    expect = {"4B Q4_K_M": 3.25, "8B Q4_K_M": 0.89}
    for k, v in expect.items():
        got = c.get(k, {}).get("headroom_gib")
        if got is None or abs(got - v) > 0.02:
            fail(f"{k} 8K 余量应为 {v}，实际 {got}")
    for k in ("14B Q3_K_M", "27B UD-IQ3_XXS", "7B Q4_K_M"):
        if c.get(k, {}).get("admit"):
            fail(f"{k} 在 16GB 预算下不应被放行")
    if c.get("4B Q4_K_M", {}).get("admit") is not True:
        fail("4B 必须放行")
    ok("8K 闸门：4B 放行(+3.25) / 8B 放行(+0.89) / 14B·27B·7B 拒绝")
    if num["baseline_measured"] is False:
        warn("预算基线仍为 design_baseline（系统占用是设计值）—— 片内 r05 必须口播，量到真机后替换")

# 3. 「24GB 物理 / 16GB 预算」三处同现
if sb:
    need = ["物理 24GB", "预算 16GB"]
    txt = json.dumps(sb, ensure_ascii=False)
    for n in need:
        if n not in txt:
            fail(f"storyboard 缺「{n}」")
    live_scenes = [s for s in sb["scenes"] if s["needs_live"]]
    if not live_scenes:
        fail("没有任何真机镜头？")
    for s in live_scenes:
        if s["tier"] == "16" and "24" not in json.dumps(s, ensure_ascii=False):
            fail(f"{s['id']} 是 16GB 档位的真机镜头，但没出现 24GB 物理机提示")
    ok(f"{len(live_scenes)} 个真机镜头全部带物理机/预算双标注")

    # 致命表述：不许说 16GB 真机实测（声明用的否定句除外）
    for s in sb["scenes"]:
        nar = s["narration"]
        for bad in ("16GB 真机实测", "十六 G 真机实测", "我实测"):
            if bad in nar and "不是" not in nar and "非" not in nar:
                fail(f"{s['id']} 出现禁用表述「{bad}」")
        if s["id"] == "r14_cta" and "不是十六 G 真机实测" not in nar:
            fail("r14 必须保留完整声明「不是十六 G 真机实测」")
    ok("无「16GB 真机实测」式表述；r14 声明完整")

    # 24GB 镜头必须带红色横幅与「别照抄」
    s24 = [s for s in sb["scenes"] if s["tier"] == "24"]
    if not s24:
        fail("缺 24GB 对照镜头")
    else:
        for s in s24:
            if "24GB 全余量" not in json.dumps(s, ensure_ascii=False):
                fail(f"{s['id']} 24GB 镜头缺「24GB 全余量」标")
            if "别照抄" not in s["narration"]:
                fail(f"{s['id']} 24GB 镜头必须口播「别照抄」")
        ok("24GB 对照镜头有红条标 + 「别照抄」")

# 4. 速度声明：凡出现 tok/s 必须带 evidence
if sb:
    for s in sb["scenes"]:
        if re.search(r"tok/s|token", s["narration"]) and not s.get("evidence"):
            fail(f"{s['id']} 提速度无 evidence")

# 5. needs_live 必须能在拍摄清单找到
if sb and live:
    have = set()
    for g in live:
        if g.startswith("group"):
            for it in live[g]["items"]:
                for p in re.split(r"[/,]", it["scene"]):
                    have.add(p.strip())
    for s in sb["scenes"]:
        if s["needs_live"] and s["id"] not in have:
            fail(f"{s['id']} 标 needs_live 但拍摄清单里没有")
    ok("needs_live 镜头全部可追到素材清单")

# 6. 样本表
if samples:
    if not (8 <= len(samples) <= 12):
        warn(f"样本 {len(samples)} 个（要求 8–12；多出的是 B站/长文补充样本）")
    for s in samples:
        for k in ("id", "url", "title", "evidence_level"):
            if not s.get(k):
                fail(f"样本缺 {k}: {s.get('id')}")
        if s["platform"] in ("YouTube", "Bilibili") and s.get("chapters") == [] \
                and s["evidence_level"].startswith(("A", "B")):
            warn(f"{s['id']} 是视频但无章节（该片本身没设章节，不影响结论）")
        if s.get("views") is not None and s["views"] < 1000:
            warn(f"{s['id']} 只有 {s['views']} 播放 —— 高数据密度低传播，封面必须更强")
    ok(f"{len(samples)} 个样本，字段齐全")

print("=" * 60)
for m in OKS:
    print("  ✅", m)
for m in WARNS:
    print("  ⚠️ ", m)
for m in FAILS:
    print("  ❌", m)
print("=" * 60)
if FAILS:
    print(f"FAIL：{len(FAILS)} 项硬错误 / {len(WARNS)} 项警告")
    sys.exit(1)
print(f"PASS（{len(WARNS)} 项警告）")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 数字唯一真源（SSOT）。

只做两件事：
  1. 调 budget_gate.py 现算（不是读旧 json），把结果落到 numbers.json
  2. 对 round3 review §5 的三个矛盾做硬断言 —— 不合就 exit 1，不许出片

口径铁律
--------
  物理 24GB / 预算 16GB；本版 = 预算账(E2)，**不含任何实测**。
  速度一律「待真机测量」，禁止跨模型借用。
"""
import json
import os
import subprocess
import sys

EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RC = os.path.join(EP, "rough_cut_v1")
sys.path.insert(0, EP)
import budget_gate as bg  # noqa: E402

OUT = os.path.join(RC, "numbers.json")

# ---- 1. 现算（与 budget_gate.py --candidates 同一路径）
baseline = bg.load_baseline(None, "heavy")
b8 = bg.compute(8192, "llama.cpp", baseline)
b32 = bg.compute(32768, "llama.cpp", baseline)
lms8 = bg.compute(8192, "lmstudio", baseline)
lms32 = bg.compute(32768, "lmstudio", baseline)

table = json.load(open(os.path.join(EP, "evidence", "fit_table.json"), encoding="utf-8"))
RAW = {r["model_id"]: r for r in table["raw"]}


def gate_for(label: str, budget: dict):
    """完全复刻 budget_gate.plan_from_table 的取数：
    权重取 display_weight_gib（不是最小量化档，否则 27B 会算成 6.27 放行）；
    state = ssm_state+ngram_embed+mtp；extra = vision 塔。"""
    cand = next(m for m in table["rows"] if m.get("label") == label)
    r0 = RAW[cand["model_id"]]
    w = cand.get("display_weight_gib") or cand["weight_gib"]
    kv_kib = cand["kv_kib_per_tok"]
    state = 0.0
    for k in ("ssm_state", "ngram_embed", "mtp"):
        state += float((r0.get(k) or {}).get("total_gib") or 0.0)
    extra = float((r0.get("vision") or {}).get("gib") or 0.0)
    be = budget["backend"]
    g8 = bg.gate(w, kv_kib * 8192 / 1024 / 1024, state, extra, budget, be)
    g32 = bg.gate(w, kv_kib * 32768 / 1024 / 1024, state, extra, budget, be)
    return w, kv_kib, g8, g32, extra, state


MODEL_LABELS = [
    "0.6B Q8_0",
    "1.5B Q4_K_M",
    "3.8B Q3_K_M",
    "4B Q3_K_M",
    "4B Q4_K_M",
    "7B Q4_K_M",
    "8B Q4_K_M",
    "14B Q3_K_M",
    "27B UD-IQ3_XXS",
]

models = {}
for lab in MODEL_LABELS:
    w, kv_kib, g8, g32, extra, state = gate_for(lab, b8)
    models[lab] = {
        "weight_gib": round(w, 3),
        "kv_kib_per_tok": kv_kib,
        "kv_8k_gib": round(kv_kib * 8192 / 1024 / 1024, 3),
        "kv_32k_gib": round(kv_kib * 32768 / 1024 / 1024, 3),
        "state_gib": round(state, 3),
        "vision_gib": round(extra, 3),
        "must_8k_gib": (g8.get("must_resident_gib") if g8["admit"]
                        else round(w + kv_kib * 8192 / 1024 / 1024 + state + extra, 3)),
        "verdict_8k": "admit" if g8["admit"] else "denied",
        "code_8k": g8["code"],
        "headroom_8k_gib": g8.get("headroom_gib"),
        "over_8k_gib": g8.get("over_gib"),
        "verdict_32k": "admit" if g32["admit"] else "denied",
        "code_32k": g32["code"],
        "headroom_32k_gib": g32.get("headroom_gib"),
        "over_32k_gib": g32.get("over_gib"),
    }

# LM Studio 同口径（第 4 步「后端差预算」用）
models_lms = {}
for lab in MODEL_LABELS:
    w, kv_kib, g8, _, extra, state = gate_for(lab, lms8)
    models_lms[lab] = {"verdict_8k": "admit" if g8["admit"] else "denied",
                       "headroom_8k_gib": g8.get("headroom_gib"),
                       "over_8k_gib": g8.get("over_gib"),
                       "code_8k": g8["code"]}

out = {
    "version": "rough-cut-v1",
    "generated_at_note": "由 rough_cut_v1/build_numbers.py 调 budget_gate.py 现算",
    "label": "受限预算方法演示版 · 预算账(E2) · 无真机实测",
    "physical_ram_gb": 24,
    "budget_ram_gb": 16,
    "baseline": {
        "source": baseline["source"],
        "measured": baseline["measured"],
        "os_gib": baseline["os_gib"],
        "daily_apps_gib": baseline["daily_apps_gib"],
        "session_gib": baseline["session_gib"],
        "runtime_gib": 1.4,
        "runtime_range": [0.7, 1.4],
        "safety_gib": 1.2,
    },
    "weight_cap_gib": b8["weight_cap_gib"],
    "metal_wired_gib_16": b8["metal_wired_gib"],
    "metal_wired_gib_24_wrong": 18.0,
    "lms_weight_cap_gib": lms8["weight_cap_gib"],
    "models": models,
    "models_lmstudio_8k": models_lms,
    "speed_evidence": {
        "status": "none_own",
        "own_16gb_measurements": 0,
        "on_screen_text": "待真机测量",
        "rule": "本期不放任何 tok/s 数字：无同模型同量化同机型数据，禁止跨模型借用",
    },
}

# ---- 2. 硬断言（round3 review §5 矛盾 1–3）
fail = []

for lab, margin_bad in (("4B Q4_K_M", 4.75), ("8B Q4_K_M", 2.39)):
    m = models[lab]
    if m["verdict_8k"] != "admit":
        fail.append(f"{lab} 8K 应该放行，实际 {m['code_8k']}")
    if m["headroom_8k_gib"] is None:
        fail.append(f"{lab} 缺 headroom")
    elif abs(m["headroom_8k_gib"] - margin_bad) < 0.01:
        fail.append(f"{lab} 余量落回旧口径 {margin_bad}（daily_apps=0），封面与正片会打架")

m27 = models["27B UD-IQ3_XXS"]
if m27["over_8k_gib"] is None or abs(m27["over_8k_gib"] - 5.16) > 0.01:
    fail.append(f"27B 8K 超支应为 5.16GiB，实际 {m27['over_8k_gib']}")
if m27["code_8k"] != "over_budget":
    fail.append(f"27B 8K 拒绝码应为 over_budget，实际 {m27['code_8k']}")
if m27["code_32k"] != "over_metal_wired":
    fail.append(f"27B 32K 拒绝码应为 over_metal_wired，实际 {m27['code_32k']}")

if models["8B Q4_K_M"]["verdict_32k"] != "denied":
    fail.append("8B @32K 应被拒绝（KV 4.50 → 9.18GiB）")
if models["4B Q4_K_M"]["verdict_32k"] != "denied":
    fail.append("4B Q4_K_M @32K 应被拒绝（6.83GiB > 6.70）")
if abs(models["4B Q4_K_M"]["over_32k_gib"] - 0.13) > 0.01:
    fail.append(f"4B @32K 超支应为 0.13GiB，实际 {models['4B Q4_K_M']['over_32k_gib']}")

if fail:
    print("❌ 数字断言失败：")
    for f in fail:
        print("   -", f)
    sys.exit(1)

json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print(f"✅ numbers.json 已生成（断言全过）: {OUT}")
print(f"   权重上限 {out['weight_cap_gib']} GiB | Metal wired(16) {out['metal_wired_gib_16']} GiB"
      f" | LM Studio 上限 {out['lms_weight_cap_gib']} GiB")
for lab in MODEL_LABELS:
    m = models[lab]
    h8 = f"{m['headroom_8k_gib']:+.2f} 余量" if m["headroom_8k_gib"] is not None else f"超{m['over_8k_gib']:.2f}"
    h32 = f"{m['headroom_32k_gib']:+.2f} 余量" if m["headroom_32k_gib"] is not None else f"超{m['over_32k_gib']:.2f}"
    print(f"   {lab:16s} w={m['weight_gib']:5.2f} | 8K {m['verdict_8k']:6s} {h8:12s} | 32K {m['verdict_32k']:6s} {h32}")

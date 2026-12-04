#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""budget_gate.py — EP01「16GB 预算守门」闸门（纯估算，零侵入，可在任何机器上跑）

为什么要有这个文件
------------------
EP01 的拍摄机是 **24GB Mac mini**，但视频服务的是 **16GB 用户**。
所以真机测试**不允许**用这台机器的全部 24GB 余量去跑模型 ——
必须先把内存**记账记成 16GB**，再判断权重装不装得下。

这一层只做**预算账**（E2 级估算），它回答的是"该不该加载"。
"到底换没换页 / 多少 tok/s"必须靠 plan_16gb_sim.py 的真机观测。

内存预算公式（16GB 口径）
------------------------
    16 GiB
    − macOS + 日常 App 基线        (baseline，真机先量)
    − 后端运行时固定开销           (hwfit.RUNTIME_FIXED)
    − KV / 上下文                 (hwfit 按原仓 config 实算)
    − 安全余量                    (默认 1.2 GiB)
    = 模型权重上限

外加一条硬件闸门：Metal wired ≈ 0.75 × 预算内存 = 12.0 GiB。

⚠️ 关键口径：**wired 闸门按 16GB 算，不按物理 24GB 算**。
在 24GB 机上跑 24GB 的 wired 闸门（18GiB），就等于把 16GB 用户会 OOM 的模型放行。
这是本期最容易犯、也最致命的一个错。

用法
----
    # 用默认预算（设计假设，非实测）
    python3 budget_gate.py Qwen/Qwen3-4B-GGUF

    # 用真机量出来的基线（plan_16gb_sim.py collect 的产物）
    python3 budget_gate.py --baseline evidence/16gb_sim/baseline_measured.json \
        --backend llama.cpp --ctx 8192 --json

    # 只看本地 GGUF 文件（不联网，按真实字节）
    python3 budget_gate.py --file ./models/Qwen3-4B-Q4_K_M.gguf --ctx 8192

    # 纯账目模式：全部候选一把过闸（给视频演示"拒绝原因"用）
    python3 budget_gate.py --candidates evidence/fit_table.json --plan
"""
from __future__ import annotations

import argparse
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "model_lib"))
import hwfit  # noqa: E402

GIB = 2 ** 30

# ---------------------------------------------------------------- 口径常量
BUDGET_RAM_GB = 16          # 要模拟的机器档位（不是物理内存！）
DEFAULT_CTX = (8192, 32768)  # EP01 只讲这两档
DEFAULT_SAFETY = 1.2         # 与 hwfit TIERS[16].safety 一致
METAL_RATIO = hwfit.METAL_WIRED_RATIO

# 设计假设（hwfit.TIERS[16]）：没真机基线时用这套账，标签必须是 design_baseline
DESIGN_BASELINE = {
    "source": "design_baseline",
    "measured": False,
    "os_gib": hwfit.TIERS[16]["os"],
    "daily_apps_gib": 0.0,
    "session_gib": hwfit.TIERS[16]["session"],
    "note": "hwfit.TIERS[16] 的通用假设：macOS 4.0 + 会话杂项 1.2；日常 App 未计入 → 偏乐观",
}

# 后端额外增益：同模型同上下文下，GUI 壳/服务壳相对裸 llama.cpp 多吃的内存
BACKEND_EXTRA = {
    "llama.cpp": 0.0,
    "lmstudio": 0.0,     # 已由 RUNTIME_FIXED 覆盖
    "mlx-lm": 0.0,
    "ollama": 0.0,
}


def load_baseline(path: str | None, daily_preset: str = "heavy") -> dict:
    """基线来源：**合规实测** > 设计假设。

    ⚠️ 合规实测必须同时满足：
      1) host 是真 Mac（darwin）；
      2) os_gib / daily_apps_gib 都拿到了数字（不是 None）。
    非 macOS 名义上"量到"的基线（例如 Linux 演练）一律退化为设计假设 ——
    否则会把 Linux 的"系统占 0GiB"当成 Mac 基线，预算直接放宽 4GiB。
    """
    if path:
        with open(path, encoding="utf-8") as f:
            b = json.load(f)
        host_os = str((b.get("host") or {}).get("os") or "")
        usable = ("mac" in host_os.lower() or host_os.startswith("Darwin")) \
            and b.get("os_gib") is not None and b.get("daily_apps_gib") is not None
        if usable:
            return {
                "source": "measured_baseline",
                "measured": True,
                "os_gib": float(b.get("os_gib") or 0.0),
                "daily_apps_gib": float(b.get("daily_apps_gib") or 0.0),
                "session_gib": float(b.get("session_gib") or 0.0),
                "raw": b,
                "note": b.get("note") or "plan_16gb_sim.py collect 实测",
            }
        fallback = dict(DESIGN_BASELINE)
        add = {"heavy": 1.5, "light": 0.5, "none": 0.0}[daily_preset]
        fallback["daily_apps_gib"] = add
        fallback["note"] = (f"给了基线文件但不可用（host={host_os or '?'}，os_gib="
                            f"{b.get('os_gib')}）→ 退回设计假设 + daily={daily_preset}")
        fallback["rejected_baseline"] = {"host": host_os, "os_gib": b.get("os_gib")}
        return fallback
    b = dict(DESIGN_BASELINE)
    add = {"heavy": 1.5, "light": 0.5, "none": 0.0}[daily_preset]
    b["daily_apps_gib"] = add
    b["note"] = (f"设计假设 + 日常 App {daily_preset}(+{add}GiB)；"
                 f"跑 plan_16gb_sim.py collect 换成实测更可信")
    return b


def compute(ctx: int, backend: str, baseline: dict, safety: float = DEFAULT_SAFETY) -> dict:
    """16GB 预算：返回每一项与最后能留给权重的上限。"""
    be = hwfit.backend_key(backend)
    lo, hi = hwfit.RUNTIME_FIXED[be]
    total = float(BUDGET_RAM_GB)
    fixed = (baseline["os_gib"] + baseline["daily_apps_gib"] + baseline["session_gib"]
             + hi + safety + BACKEND_EXTRA.get(be, 0.0))
    weight_cap = round(total - fixed, 2)
    wired = round(total * METAL_RATIO, 2)
    # 权重上限还受 wired 限制：权重必须在 wired 里（KV 也一样）
    return {
        "ram_gb_assumed": BUDGET_RAM_GB,
        "backend": be,
        "ctx": ctx,
        "total_gib": total,
        "deductions": {
            "os_gib": round(baseline["os_gib"], 2),
            "daily_apps_gib": round(baseline["daily_apps_gib"], 2),
            "session_gib": round(baseline["session_gib"], 2),
            "runtime_gib": hi,
            "runtime_range": [lo, hi],
            "safety_gib": safety,
        },
        "weight_cap_gib": weight_cap,
        "metal_wired_gib": wired,
        "weight_cap_check": "min(总可用, wired)",
        "baseline_source": baseline["source"],
        "baseline_measured": bool(baseline["measured"]),
        "baseline_note": baseline.get("note"),
    }


def gate(weights_gib: float | None, kv_gib: float, state_gib: float, extra_gib: float,
         budget: dict, backend: str) -> dict:
    """一道闸门：装得下就放行，装不下就给出拒绝原因（人话版 + 机器版）。"""
    if weights_gib is None:
        return {"gate": "unknown", "admit": False, "reason": "拿不到真实权重字节，不能加载",
                "code": "no_weight_bytes"}
    be = budget["backend"]
    must = weights_gib + kv_gib + state_gib + extra_gib
    wired_ok = must <= budget["metal_wired_gib"]
    budget_ok = must <= budget["weight_cap_gib"]
    if not wired_ok:
        over = must - budget["metal_wired_gib"]
        return {
            "gate": "denied", "admit": False, "code": "over_metal_wired",
            "over_gib": round(over, 2),
            "reason": (f"权重+KV 共 {must:.2f}GiB，超 16GB 的 Metal wired 上限 "
                       f"{budget['metal_wired_gib']}GiB（多了 {over:.2f}GiB）。"
                       f"不是慢，是压缩/swap 或直接 OOM —— 不加载。"),
            "hint": "换更小的量化档，或把上下文降到 8K 以下",
        }
    if not budget_ok:
        over = must - budget["weight_cap_gib"]
        return {
            "gate": "denied", "admit": False, "code": "over_budget",
            "over_gib": round(over, 2),
            "reason": (f"权重+KV 共 {must:.2f}GiB，超 16GB 预算上限 "
                       f"{budget['weight_cap_gib']:.2f}GiB（多了 {over:.2f}GiB）。"
                       f"预算里已经扣掉系统/日常 App/运行时/KV/安全余量 —— 不加载。"),
            "hint": "降低上下文、换更小量化、或先关掉日常 App 再量一次基线",
        }
    return {"gate": "admitted", "admit": True, "code": "ok",
            "must_resident_gib": round(must, 2),
            "headroom_gib": round(budget["weight_cap_gib"] - must, 2),
            "wired_headroom_gib": round(budget["metal_wired_gib"] - must, 2)}


# ---------------------------------------------------------------- 输入源
def resolve_weights(mid: str | None, file: str | None, model_json: str | None,
                    ctx: int) -> dict:
    d = {}
    if file:
        # 本地文件按真实字节（含同目录分片）
        p = os.path.expanduser(file)
        if not os.path.exists(p):
            raise SystemExit(f"文件不存在：{p}")
        d = {"weight_gib": None, "kv": None, "state_gib": 0.0, "extra_gib": 0.0}
        return d
    if model_json:
        with open(model_json, encoding="utf-8") as f:
            raw = f.read().strip()
        try:
            d = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            return {"error": "model_json_unparsable"}
        if not d:
            return {"error": "model_json_empty"}
        src = "model_json"
    elif mid:
        d = hwfit.analyze_hf(mid, ctx=ctx)
        src = "hf"
    else:
        raise SystemExit("需要 --mid / --file / --model-json 之一")
    if d.get("error"):
        return {"error": d["error"]}
    routes = d.get("routes") or {}
    route = routes.get("gguf") or routes.get("mlx") or {}
    kt = (d.get("kv") or {}).get("kv_kib_per_tok")
    st = d.get("ssm_state") or {}
    state = float(st.get("total_gib") or 0.0)
    return {
        "source": src,
        "model_id": d.get("model_id"),
        "weight_gib": route.get("gib"),
        "quant": route.get("quant") or route.get("bits"),
        "weight_bytes": "hf_tree_bytes",
        "kv_kib_per_tok": kt,
        "kv_gib": round(kt * 1024 * ctx / GIB, 3) if kt else 0.0,
        "kv_known": bool(kt),
        "state_gib": round(state, 3),
        "extra_gib": 0.0,
    }


def local_file_weights(path: str, kv_kib_per_tok: float, ctx: int) -> dict:
    """本地 GGUF：按文件字节（同目录同档位分片求和）。"""
    import glob
    p = os.path.expanduser(path)
    d = os.path.dirname(p) or "."
    name = os.path.basename(p)
    import re
    stem = re.sub(r"-(\d{5})-of-(\d{5})\.gguf$", "", name, flags=re.I)
    total, found = 0, False
    for f in glob.glob(os.path.join(d, "*.gguf")):
        if re.sub(r"-(\d{5})-of-(\d{5})\.gguf$", "", os.path.basename(f), flags=re.I) == stem:
            total += os.path.getsize(f)
            found = True
    kv_gib = kv_kib_per_tok * 1024 * ctx / GIB if kv_kib_per_tok else 0.0
    return {"source": "local_file", "model_id": os.path.basename(path),
            # 文件不存在时**不许**回 0GiB 当"装得下" —— 那是假放行
            "weight_gib": round(total / GIB, 3) if found else None,
            "weight_bytes": "local_file" if found else "missing_file",
            "kv_kib_per_tok": kv_kib_per_tok, "kv_gib": round(kv_gib, 3),
            "kv_known": bool(kv_kib_per_tok), "state_gib": 0.0, "extra_gib": 0.0}


# ---------------------------------------------------------------- 计划表
def plan_from_table(table: dict, baseline: dict, backend: str = "llama.cpp") -> dict:
    """把 fit_table.json 的候选逐个过闸（8K / 32K 两档），输出可演示的拒绝理由表。"""
    out = {"backend": hwfit.backend_key(backend), "baseline": baseline, "ctx": {}, "models": []}
    rows = table.get("rows") or []
    raw = {r["model_id"]: r for r in (table.get("raw") or [])}
    for row in rows:
        mid = row["model_id"]
        r0 = raw.get(mid) or {}
        route = (r0.get("routes") or {}).get("gguf") or {}
        # ⚠️ 权重必须取「该行展示的量化档」的字节，而不是 route.gib（那是最小档）。
        # 用最小档会让 27B/14B 看起来"才 6.27/3.56GiB，放行" —— 和结论完全相反。
        want_q = (row.get("display_quant") or row.get("quant") or "").upper()
        w = row.get("display_weight_gib") or row.get("weight_gib")
        for t in (route.get("tiers") or []):
            if str(t.get("quant", "")).upper() == want_q and t.get("complete"):
                w = round(t["gib"], 3)
                break
        if not w:
            w = route.get("gib")
        kt = row.get("kv_kib_per_tok") or (r0.get("kv") or {}).get("kv_kib_per_tok")
        state = 0.0
        extra = 0.0
        for k in ("ssm_state", "ngram_embed", "mtp"):
            v = r0.get(k) or {}
            state += float(v.get("total_gib") or 0.0)
        extra = float((r0.get("vision") or {}).get("gib") or 0.0)
        entry = {"model_id": mid, "label": row.get("label"), "quant": row.get("quant"),
                 "weight_gib": w, "kv_kib_per_tok": kt, "state_gib": round(state, 3),
                 "vision_gib": extra, "gates": {}}
        for ctx in DEFAULT_CTX:
            bud = compute(ctx, backend, baseline)
            kv = (kt * 1024 * ctx / GIB) if kt else 0.0
            g = gate(w, kv, state, extra, bud, backend)
            g["kv_gib"] = round(kv, 3)
            g["budget"] = bud
            entry["gates"][str(ctx)] = g
            out["ctx"][str(ctx)] = bud
        out["models"].append(entry)
    return out


def render_plan(plan: dict) -> str:
    L = []
    b0 = plan["ctx"].get("8192") or {}
    L.append("=" * 78)
    L.append(f"16GB 预算闸门（模拟 16GB，物理内存不参与计算）  backend={plan['backend']}")
    L.append(f"基线来源：{b0.get('baseline_source')}  "
             f"{'(实测)' if b0.get('baseline_measured') else '(设计假设，偏乐观)'}")
    d = b0.get("deductions") or {}
    L.append(f"  16.0 − 系统 {d.get('os_gib')} − 日常App {d.get('daily_apps_gib')} "
             f"− 杂项 {d.get('session_gib')} − 运行时 {d.get('runtime_gib')} "
             f"− 安全 {d.get('safety_gib')} = 权重上限 {b0.get('weight_cap_gib')} GiB")
    b1 = plan["ctx"].get("32768") or {}
    d1 = b1.get("deductions") or {}
    L.append(f"  32K 档同一公式（运行时取高值 {d1.get('runtime_gib')}）→ "
             f"权重上限 {b1.get('weight_cap_gib')} GiB")
    L.append(f"  Metal wired 闸门 = 0.75×16 = {b0.get('metal_wired_gib')} GiB（**按 16 算，不是 24**）")
    L.append("=" * 78)
    for ctx in ("8192", "32768"):
        L.append(f"\n## 上下文 {int(ctx)//1024}K")
        L.append(f"{'模型':<26}{'量化':<12}{'权重':>7}{'KV':>7}{'合计':>8}  判定")
        for m in plan["models"]:
            g = m["gates"][ctx]
            w = m["weight_gib"] or 0
            kv = g["kv_gib"]
            tot = w + kv + (m["state_gib"] or 0) + (m["vision_gib"] or 0)
            mark = "✅ 放行" if g["admit"] else "⛔ 拒绝"
            L.append(f"{m['label'] or m['model_id']:<26}{(m['quant'] or '-'):<12}"
                     f"{w:>7.2f}{kv:>7.2f}{tot:>8.2f}  {mark}"
                     + ("" if g["admit"] else f"  [{g['code']}] {g['reason']}"))
    L.append("\n注意：这是**预算账（E2）**，不是实测。放行 ≠ 一定不换页，"
             "放行后还必须跑 plan_16gb_sim.py run 记录真机读数。")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="EP01 16GB 预算闸门")
    ap.add_argument("mid", nargs="?", help="HF 模型 id，如 Qwen/Qwen3-4B-GGUF")
    ap.add_argument("--file", help="本地 GGUF 文件（按真实字节）")
    ap.add_argument("--kv-kib", type=float, default=None, help="每 token KV（KiB），--file 时必须给")
    ap.add_argument("--model-json", help="hwfit analyze 的 JSON 产物")
    ap.add_argument("--backend", default="llama.cpp")
    ap.add_argument("--ctx", type=int, default=None, help="单个上下文（默认两档都给）")
    ap.add_argument("--baseline", help="真机基线 JSON（plan_16gb_sim.py collect 产物）")
    ap.add_argument("--daily", default="heavy", choices=("heavy", "light", "none"),
                    help="没实测基线时，日常 App 档位（默认 heavy）")
    ap.add_argument("--safety", type=float, default=DEFAULT_SAFETY)
    ap.add_argument("--candidates", help="fit_table.json：全部候选过闸")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    baseline = load_baseline(a.baseline, a.daily)

    if a.candidates:
        table = json.load(open(a.candidates, encoding="utf-8"))
        plan = plan_from_table(table, baseline, a.backend)
        print(json.dumps(plan, ensure_ascii=False, indent=1) if a.json else render_plan(plan))
        return

    ctxs = [a.ctx] if a.ctx else list(DEFAULT_CTX)
    results = []
    errors = []
    for ctx in ctxs:
        bud = compute(ctx, a.backend, baseline, a.safety)
        if a.file:
            w = local_file_weights(a.file, a.kv_kib, ctx)
            if w["kv_kib_per_tok"] is None:
                print("⚠️ --file 需要同时给 --kv-kib（每 token KV，KiB）；"
                      "取不到就只算权重，闸门会标 kv_unknown", file=sys.stderr)
        else:
            w = resolve_weights(a.mid, None, a.model_json, ctx)
            if w.get("error"):
                errors.append({"error": w["error"], "ctx": ctx})
                continue
        g = gate(w["weight_gib"], w["kv_gib"], w["state_gib"], w["extra_gib"], bud, a.backend)
        rec = {"ctx": ctx, "budget": bud, "weights": w, "gate": g}
        if not w.get("kv_known"):
            rec["gate"]["warnings"] = ["KV 未知（缺 config），结论只能当日志，不得当放行依据"]
        results.append(rec)

    if a.json:
        print(json.dumps(results if len(results) > 1 else results[0],
                         ensure_ascii=False, indent=1))
        return
    if errors:
        for e in errors:
            print(json.dumps(e, ensure_ascii=False))
        return
    for rec in results:
        bud, w, g = rec["budget"], rec["weights"], rec["gate"]
        d = bud["deductions"]
        print("=" * 74)
        print(f"{w.get('model_id')}  后端 {bud['backend']}  上下文 {bud['ctx']}")
        print(f"  16.0 − 系统 {d['os_gib']} − 日常App {d['daily_apps_gib']} − 杂项 {d['session_gib']}"
              f" − 运行时 {d['runtime_gib']} − 安全 {d['safety_gib']}"
              f" → 权重上限 {bud['weight_cap_gib']} GiB")
        print(f"  Metal wired（0.75×16）= {bud['metal_wired_gib']} GiB")
        print(f"  权重 {w['weight_gib']} GiB（{w['weight_bytes']}）"
              f" + KV {w['kv_gib']} GiB ({w['kv_kib_per_tok']} KiB/tok)"
              f" + 状态 {w['state_gib']} + 附加 {w['extra_gib']}")
        print(f"  → {'✅ 放行' if g['admit'] else '⛔ 拒绝'}  [{g['code']}]")
        if not g["admit"]:
            print(f"     原因：{g['reason']}")
            print(f"     建议：{g['hint']}")
        if rec["gate"].get("warnings"):
            print("     ⚠️ " + "；".join(rec["gate"]["warnings"]))
    print("=" * 74)
    print("预算账 = E2 估算；放行后仍需 plan_16gb_sim.py run 做真机观测（E1_limited_budget_sim）。")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""ep01 数据支撑表生成器。

只调用 model_lib/hwfit.py 的权威实现（真实权重字节 + base_model config + KV/状态 + 运行时 + 0.75×RAM 闸门），
不手算、不用 params×0.06 经验公式。输出：
  evidence/fit_table.json      机器可读全量结果
  evidence/fit_table.md        给人看的表（含证据等级 + 淘汰理由）
任何结论都带 evidence 等级与 needs_verify，绝不写成实测。
"""
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, "video", "ep01-16gb-mac-model-selection", "evidence")
sys.path.insert(0, os.path.join(BASE, "model_lib"))
import hwfit  # noqa: E402

CTX = 8192

# 第一期候选：(repo, 档位, 展示名, 用途, 备注)
CANDS = [
    ("Qwen/Qwen3-0.6B-GGUF", "0.6B", "Qwen3 0.6B Q8_0", "分类/打标/极速补全", "小到没脾气，但别指望它写文章"),
    ("Qwen/Qwen2.5-1.5B-Instruct-GGUF", "1.5B", "Qwen2.5 1.5B Q4_K_M", "翻译/改写/离线助手", "老架构，胜在便宜"),
    ("Qwen/Qwen3-4B-GGUF", "4B", "Qwen3 4B Q4_K_M", "日常聊天 + 轻代码（主推）", "本期最优解"),
    ("unsloth/gemma-3-4b-it-GGUF", "4B", "Gemma 3 4B UD-Q4_K_XL", "聊天/写作/看图（带视觉塔）", "对标 Qwen3 4B 的另一个选择"),
    ("bartowski/microsoft_Phi-4-mini-instruct-GGUF", "3.8B", "Phi-4-mini IQ4_XS", "推理/数学/结构化输出", "小模型里的理科生"),
    ("Qwen/Qwen2.5-Coder-7B-Instruct-GGUF", "7B", "Qwen2.5-Coder 7B Q3_K_M", "代码补全/写脚本", "7B 代码档，但只能吃 Q3"),
    ("Qwen/Qwen3-8B-GGUF", "8B", "Qwen3 8B Q4_K_M", "全能力（但内存吃紧）", "网上最常推荐，实际是��限档"),
    ("unsloth/Qwen3-14B-GGUF", "14B", "Qwen3 14B UD-IQ2_M", "想要更大脑容量", "全靠 2bit 量化挤进来，质量存疑"),
    ("unsloth/Qwen3.8-27B-GGUF", "27B", "Qwen3.8 27B UD-IQ1_M", "想一步到位", "16GB 上的反面案例"),
]


def pick_tier(route, want_quant):
    """在 route.tiers 里找指定量化档；找不到就退到主档（最小完整档）。"""
    tiers = (route or {}).get("tiers") or []
    for t in tiers:
        if t.get("quant", "").upper() == want_quant.upper() and t.get("complete"):
            return t
    return tiers[0] if tiers else None


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    raw = []
    for mid, tier, label, use, note in CANDS:
        r = hwfit.analyze_hf(mid, ctx=CTX)
        r["_probed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        raw.append(r)
        route = (r.get("routes") or {}).get("gguf") or {}
        tierinfo = pick_tier(route, (r.get("routes") or {}).get("gguf", {}).get("quant"))
        t16 = ((r.get("fit") or {}).get("16") or {}).get("16") or {}
        lc = t16.get("llama.cpp") or {}
        lms = t16.get("lmstudio") or {}
        rows.append({
            "model_id": mid,
            "tier": tier,
            "label": label,
            "use_case": use,
            "note": note,
            "license": route.get("license"),
            "weight_gib": (r.get("weight_gib") or {}).get("gguf"),
            "quant": route.get("quant"),
            "quant_gib": tierinfo.get("gib") if tierinfo else None,
            "parts": tierinfo.get("part_count") if tierinfo else None,
            "kv_kib_per_tok": (r.get("kv") or {}).get("kv_kib_per_tok"),
            "hybrid": (r.get("kv") or {}).get("hybrid"),
            "kv_gib_8192": (lc.get("kv_gib") if lc else None),
            "vision_gib": (r.get("vision") or {}).get("gib"),
            "backend": "llama.cpp / LM Studio / Ollama",
            "v16_lc": lc.get("verdict"),
            "v16_lc_text": lc.get("verdict_text"),
            "v16_lc_peak_worst": lc.get("peak_gib_worst"),
            "v16_lc_margin": lc.get("margin_gib"),
            "v16_lms": lms.get("verdict"),
            "v16_lms_text": lms.get("verdict_text"),
            "v16_lms_margin": lms.get("margin_gib"),
            "offload": (lc.get("ssd_offload") or {}).get("level"),
            "evidence": r.get("evidence"),
            "min_tier": (r.get("summary") or {}).get("min_usable_tier"),
            "needs_verify": True,
            "error": r.get("error"),
        })
        time.sleep(0.3)

    json.dump({"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "ctx": CTX, "engine": "model_lib/hwfit.py", "rows": rows,
               "raw": raw}, open(os.path.join(OUT, "fit_table.json"), "w"),
              ensure_ascii=False, indent=1)

    # ---- markdown ----
    zh = {"smooth": "🟢 流畅干活", "ok_slow": "🟡 能跑但慢", "demo": "🟠 只能演示",
          "offload_only": "🟤 只能 SSD offload", "no": "🔴 跑不动",
          "unknown": "❔ 无法判定", "not_applicable": "—"}
    ev_zh = {"E1_measured": "E1 真机实测", "E2_config_file": "E2 真实字节+原仓config",
             "E3_partial": "E3 部分（缺 config/字节不全）", "E4_unknown": "E4 未知"}
    L = []
    L.append("# ep01 数据支撑表：16GB Mac mini × 本地大模型\n")
    L.append("> 生成时间：%s ｜ 判定引擎 `model_lib/hwfit.py` ｜ 上下文口径 %d ｜ **全部为估算，无真机 bench**\n" %
             (time.strftime("%Y-%m-%d %H:%M UTC"), CTX))
    L.append("内存账：总 16GiB − macOS 4.0 − 会话杂项 1.2 − 运行时 0.7~1.4(llama.cpp)/1.8~3.0(LM Studio) − 安全 1.2")
    L.append("→ **llama.cpp 可用 8.2–8.9GiB，LM Studio 可用 6.6–7.8GiB**，硬闸门 0.75×16 = **12.0GiB**（Metal wired）\n")
    L.append("| # | 档位 | 模型 | 量化 | **真实权重字节** | KV/8K | 后端 | 16GB 结论(llama.cpp) | 余量 | 16GB 结论(LM Studio) | 证据等级 | 推荐用途 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        w = "%.2f GiB" % r["weight_gib"] if r["weight_gib"] else "—"
        kv = ("%.1f KiB/tok → %.2f GiB" % (r["kv_kib_per_tok"], r["kv_gib_8192"])) \
            if (r["kv_kib_per_tok"] and r["kv_gib_8192"] is not None) else "缺 config/未实算"
        mg = "%+.2f GiB" % r["v16_lc_margin"] if r["v16_lc_margin"] is not None else "—"
        L.append("| %d | %s | `%s` | %s | **%s** | %s | %s | %s | %s | %s | %s | %s |" % (
            i, r["tier"], r["model_id"], r["quant"], w, kv, "GGUF",
            zh.get(r["v16_lc"], r["v16_lc"]), mg,
            zh.get(r["v16_lms"], r["v16_lms"]),
            ev_zh.get(r["evidence"], r["evidence"]), r["use_case"]))
    L.append("\n## 淘汰/降级理由（逐条）\n")
    for r in rows:
        L.append("- **%s**（%s，权重 %s GiB）：%s%s" % (
            r["tier"], r["label"],
            ("%.2f" % r["weight_gib"]) if r["weight_gib"] else "?",
            r["note"],
            "；判定 " + (zh.get(r["v16_lc"]) or "?") + ("，余量 %+.2f GiB" % r["v16_lc_margin"] if r["v16_lc_margin"] is not None else "")))
    L.append("\n## 证据等级定义\n")
    L.append("- **E1 真机实测**：本机 bench.json 有 tok/s/TTFT/峰值内存。**本期 0 条**，全部待补。")
    L.append("- **E2**：HF API `?blobs=true` 真实分片字节 + base_model 原仓 config 实算 KV/状态 → 内存账可信，速度为估算。")
    L.append("- **E3**：字节齐但 config 取不到（如 gemma-3 视觉塔未计入），结论只能当日志。")
    L.append("- 视频里凡出现速度数字，必须念「社区实测，出处 ×××」或「估算」，不得称本机实测。\n")
    open(os.path.join(OUT, "fit_table.md"), "w").write("\n".join(L))
    print("rows", len(rows))
    for r in rows:
        print("%-6s %-46s w=%-6s kv=%-8s 16GB=%-12s margin=%s ev=%s" % (
            r["tier"], r["model_id"], r["weight_gib"], r["kv_kib_per_tok"],
            r["v16_lc"], r["v16_lc_margin"], r["evidence"]))


if __name__ == "__main__":
    main()

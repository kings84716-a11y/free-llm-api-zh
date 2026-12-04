#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 选型工具生成器：decision_tree.json + model_picker_guide.md

口径铁律
--------
- 所有硬件判定**只调** `model_lib/hwfit.py`（唯一权威实现）：
  权重字节来自 evidence/fit_table.json（HF tree API 真实分片字节），
  KV/状态/运行时/0.75×RAM Metal 闸门全部走 `hwfit.fit_one()`；
- 不做任何 `params × 0.06` 之类的经验折算，不手写余量数字；
- 速度只有两档来源：E1 本机 bench.json（当前 0 条）/ C 级社区一手数据（带 URL）；
  其余一律留 null → 视频里只能说「没实测，不下速度结论」；
- 证据等级沿用 E1/E2/E3，凡 E2 必带 needs_verify=true。

产物
----
  evidence/decision_tree.json   机器可读决策树（档位→候选→结论→证据→风险）
  evidence/decision_tree.md     决策树摘要（给人看）
  model_picker_guide.md         5 步决策法教程（发布用）
"""
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EP = os.path.join(BASE, "video", "ep01-16gb-mac-model-selection")
EVID = os.path.join(EP, "evidence")
sys.path.insert(0, os.path.join(BASE, "model_lib"))
import hwfit  # noqa: E402

FIT_TABLE = os.path.join(EVID, "fit_table.json")
PERF_LEDGER = os.path.join(EVID, "external_perf_ledger.json")
OUT_JSON = os.path.join(EVID, "decision_tree.json")
OUT_MD = os.path.join(EVID, "decision_tree.md")
OUT_GUIDE = os.path.join(EP, "model_picker_guide.md")

RAMS = [16, 24, 32, 48]
CTXS = [4096, 8192, 32768]
BACKENDS = [("llama.cpp", "llama.cpp / llama-server（CLI，最省内存）"),
            ("lmstudio", "LM Studio（GUI，运行时开销更大）"),
            ("mlx-lm", "MLX（Apple 原生框架，速度取向）")]

# 用途 → 候选偏好（每类给一个「主推」+ 备选）。候选必须真实存在于 fit_table。
# 顺序即偏好；偏好表**不再把"装不下/只能演示"的档放在前面** —— 那会让 16GB 分支把
# 14B/27B 当成主推（它们的 Q3/IQ3 档在 16GB 上根本装不下）。
# 想表达"更大的模型是上限档"，另用 `stretch` 字段说明，不要塞进首选。
USE_CASES = [
    {
        "id": "chat_writing",
        "label": "聊天 / 写作 / 翻译",
        "zh": "日常问答、写邮件、改文案、中英互译",
        "preferred": ["Qwen/Qwen3-8B-GGUF", "Qwen/Qwen3-4B-GGUF",
                      "Qwen/Qwen2.5-1.5B-Instruct-GGUF", "Qwen/Qwen3-0.6B-GGUF"],
        "stretch": ["unsloth/Qwen3-14B-GGUF", "unsloth/Qwen3.8-27B-GGUF"],
        "why": "写作吃语言能力：在预算内从大往小试，第一个 smooth 的就是你的上限；"
               "16GB 通常落在 4B，8B 是上限档（能跑但没余量）。",
    },
    {
        "id": "coding",
        "label": "写代码 / 补全 / 改脚本",
        "zh": "VS Code 插件补全、写 shell/Python 脚本、读代码库",
        "preferred": ["Qwen/Qwen3-4B-GGUF", "Qwen/Qwen3-8B-GGUF",
                      "Qwen/Qwen2.5-1.5B-Instruct-GGUF"],
        "stretch": ["Qwen/Qwen2.5-Coder-7B-Instruct-GGUF"],
        "why": "代码任务吃精确语法，专用 Coder 模型通常更准；"
               "但 16GB 预算下 Coder-7B 的 Q4_K_M 是 8.72GiB、直接超预算（只能 Q3_K_M 3.55GiB），"
               "所以先看通用 4B/8B，再考虑 Coder 的低比特档 —— 这是最需要真机对比的一格。",
    },
    {
        "id": "vision",
        "label": "看图 / 截图问答",
        "zh": "丢截图让模型读图、OCR 后问答、看设计稿",
        "preferred": ["unsloth/gemma-3-4b-it-GGUF"],
        "stretch": [],
        "why": "视觉塔要额外内存（mmproj 一般 0.3–1GiB，且多为 bf16）；"
               "gemma-3 的视觉塔无法从 config 完整实算 → E3，只能给「试装」结论。",
    },
    {
        "id": "reasoning",
        "label": "数学 / 结构化输出 / 表单提取",
        "zh": "算题、抽字段、转 JSON、批量打标",
        "preferred": ["bartowski/microsoft_Phi-4-mini-instruct-GGUF",
                      "Qwen/Qwen3-4B-GGUF", "Qwen/Qwen3-0.6B-GGUF"],
        "stretch": [],
        "why": "小模型里的「理科生」；批量打标这类简单任务用 0.6B 就够，别拿大模型硬扛吞吐。",
    },
    {
        "id": "offline_privacy",
        "label": "离线 / 隐私数据",
        "zh": "断网也能用、合同/病历/客户资料不出本机",
        "preferred": ["Qwen/Qwen3-4B-GGUF", "Qwen/Qwen3-8B-GGUF",
                      "Qwen/Qwen2.5-1.5B-Instruct-GGUF"],
        "stretch": ["unsloth/Qwen3-14B-GGUF"],
        "why": "离线只要求「能跑 + 不换页」，不追最强模型；"
               "但既然离线就要能长期常驻，所以取预算内最稳的那档，而不是最紧的那档。",
    },
]

# 社区一手数据（C 级，非本机实测）→ 按候选挂速度参照
SPEED_REFS = [
    {"id": "C5", "model_key": "Qwen3-4B", "tok_s": 33.40,
     "human": "Qwen3-4B Q4_K_M 在 M4 16GB MacBook Air 上 33.4 tok/s 生成、355.8 tok/s 读提示（llama.cpp b11960）"},
    {"id": "C1", "model_key": "3B", "tok_s": 47.37,
     "human": "Qwen2.5-3B-Instruct Q4_K_M 在 M4 16GB Mac mini 上 47.37 tok/s（llama-bench tg128）"},
    {"id": "C2", "model_key": "Llama-3.1-8B", "tok_s": 20.95,
     "human": "Llama-3.1-8B-Instruct Q4_K_M 在 M4 16GB Mac mini 上 20.95 tok/s；8K RSS 6.14GB，32K 起 swap 0.95GiB"},
    {"id": "C5", "model_key": "Qwen3-8B", "tok_s": 16.6,
     "human": "Qwen3-8B 4bit 在 M4 16GB 上中位 16.6 tok/s（llamaperf，37 份报告）"},
    {"id": "C4", "model_key": "7B", "tok_s": 24.11,
     "human": "7B Q4_0 在 M4 10 核 GPU 上 TG 24.11 tok/s（llama.cpp discussion #4167）"},
]


def match_speed(model_id, tier):
    """给候选挂上社区速度参照；只挂能明确对上的，不猜。"""
    hay = (model_id + " " + (tier or "")).lower()
    if "qwen3-4b" in hay:
        return [r for r in SPEED_REFS if r["model_key"] == "Qwen3-4B"]
    if "coder-7b" in hay:
        return [r for r in SPEED_REFS if r["model_key"] == "7B"]
    if "qwen3-8b" in hay:
        return [r for r in SPEED_REFS if r["model_key"] == "Qwen3-8B"]
    return []


def load_ledger():
    try:
        d = json.load(open(PERF_LEDGER))
    except Exception:
        return {}
    return {it["id"]: it for it in d.get("items", [])}


def add_tier_gib(rows):
    """给每个候选补「档位字面值」（4B→4.0、3.8B→3.8、0.6B→0.6），
    仅用于排序展示，不参与任何内存判定。"""
    for r in rows.values():
        t = (r.get("tier") or "").upper().replace("B", "").strip()
        try:
            r["tier_gib"] = float(t)
        except ValueError:
            r["tier_gib"] = None
    return rows


# ---- 展示用推荐档位 ----
# hwfit 的 route.quant 是「最小可加载档」（法律意义上的“能跑”），
# 但最小档在本期样本里落在 Q2_K / UD-IQ1_S —— 这种档位质量会明显退化，
# 拿它当「推荐模型」会误导用户。展示标签按「该仓文件中实际存在的档位」取优先顺序里的第一个；
# 字节数一律用 hwfit 从 HF tree API 实算的值，绝不手填。
PREFER_QUANTS = ["Q4_K_M", "UD-Q4_K_XL", "Q4_K_S", "Q3_K_M", "UD-IQ3_XXS", "IQ4_XS"]
# 兜底：这些仓根本没有 ≥Q3 的常用档（bartowski 的 Phi-4-mini 只到 IQ3_M，unsloth 的
# Gemma-3 只到 UD-Q3_K_M），按"能拿到的最高档"展示，而不是随便挑一个 Q2。
FALLBACK_ORDER = ["Q3_K_L", "Q3_K_M", "UD-Q3_K_M", "IQ3_M", "UD-IQ3_M", "Q2_K_L", "UD-Q2_K_XL"]


def display_tier(raw):
    """返回 (展示量化名, 仓里是否真有这一档)。

    ⚠️ 展示档位 vs 计算档位必须分家：
        展示 = 用户真会装的那档（优先 Q4_K_M，其次该仓能拿到的最高常用档）
        计算 = 与展示档一致的**真实字节**（从 HF 档位表里按名字取）
    早先 `rows[mid]["weight_gib"]` 一直是最小档的字节，而 `quant` 是 Q4_K_M，
    于是出现"8B Q4_K_M 权重 4.68"（其实那是 Q2_K 字节）、"Coder 7B Q4_K_M 3.55"
    （其实是 Q3_K_M 字节）这类标签与数字对不上的行 —— 预算闸门会因此判错。
    现在：`weight_gib` / `quant` 一律与被展示的档位一致；
    最小完整档另存 `min_complete_quant` / `min_complete_weight_gib`。
    """
    route = (raw.get("routes") or {}).get("gguf") or {}
    tiers = route.get("tiers") or []
    by_q = {t["quant"].upper(): t for t in tiers}
    for want in PREFER_QUANTS + FALLBACK_ORDER:
        if want.upper() in by_q:
            return by_q[want.upper()]["quant"], True
    if tiers:
        return tiers[0]["quant"], True
    return route.get("quant"), False


def quant_weight(raw, quant):
    """按量化名从 HF 真实档位表取字节；找不到返回 None（不猜）。"""
    tiers = ((raw.get("routes") or {}).get("gguf") or {}).get("tiers") or []
    if not quant:
        return None
    for t in tiers:
        if t["quant"].upper() == str(quant).upper() and t.get("complete"):
            return round(t["gib"], 3)
    return None


def load_table():
    d = json.load(open(FIT_TABLE))
    rows = {r["model_id"]: r for r in d["rows"]}
    rows = add_tier_gib(rows)
    # label / quant / 权重一律以仓里真实档位为准（fit_table.json 里 label 的档位写错过）
    for raw in d["raw"]:
        mid = raw["model_id"]
        if mid not in rows:
            continue
        q, exists = display_tier(raw)
        route = (raw.get("routes") or {}).get("gguf") or {}
        base = (rows[mid].get("tier") or "").strip()
        disp_w = quant_weight(raw, q)
        rows[mid]["display_quant"] = q
        rows[mid]["display_weight_gib"] = disp_w
        rows[mid]["min_complete_quant"] = route.get("quant")
        rows[mid]["min_complete_weight_gib"] = route.get("gib")
        # 计算用的档位与字节：优先展示档（用户真会装的那档）；取不到才退回最小档并标注
        if disp_w is not None:
            rows[mid]["quant"] = q
            rows[mid]["weight_gib"] = disp_w
            rows[mid]["weight_basis"] = "display_quant"
            if q and base:
                rows[mid]["label"] = f"{base} {q}"
            # display_tier 已经按「优先 Q4_K_M → 该仓最高常用档」挑过，
            # 走到这里说明这已经是该仓能给的最佳档；只有真正的低比特兜底才提示
            if q.upper() not in [x.upper() for x in PREFER_QUANTS]:
                rows[mid]["quant_note"] = (
                    f"该仓没有 Q4_K_M/UD-Q4 档，展示的是它最高可用档 {q}；"
                    f"模型能力会比同参数量 Q4 更弱")
        else:
            rows[mid]["quant"] = route.get("quant")
            rows[mid]["weight_gib"] = route.get("gib")
            rows[mid]["weight_basis"] = "min_complete_quant"
            if route.get("quant") and base:
                rows[mid]["label"] = f"{base} {route.get('quant')}"
        rows[mid]["quant_exists"] = exists
        rows[mid]["all_tiers"] = [{"quant": t["quant"], "gib": t["gib"]}
                                  for t in (route.get("tiers") or [])]
    kv = {}
    for raw in d["raw"]:
        if raw.get("kv"):
            kv[raw["model_id"]] = raw["kv"]
        state = {}
        for k in ("ssm_state", "ngram_embed", "mtp", "vision"):
            v = raw.get(k) or {}
            g = v.get("total_gib") or v.get("gib") or 0
            if g:
                state[k] = round(g, 3)
        kv.setdefault("_state", {})[raw["model_id"]] = state
    return rows, d, kv


def median_tok_s(rows, tier):
    """用途桶的代表速度：只取带社区数据的那几个候选，取中位数，注明是 C 级。"""
    vals = [s["tok_s"] for r in rows for s in match_speed(r["model_id"], r["tier"])]
    if not vals:
        return None
    vals.sort()
    n = len(vals)
    med = vals[n // 2] if n % 2 else round((vals[n // 2 - 1] + vals[n // 2]) / 2, 2)
    return med


def evaluate(ram, ctx, backend, rows, kvmap, use_case=None):
    """核心：对给定 (内存, 上下文, 后端) 用 hwfit 重算全部候选。"""
    out = []
    for mid, row in rows.items():
        kv = kvmap.get(mid) or {}
        kt = row.get("kv_kib_per_tok") or kv.get("kv_kib_per_tok")
        if not kt:
            continue
        # 该后端有没有这个仓的权重路径（GGUF 仓没有 MLX 路径 → not_applicable）
        if backend == "mlx-lm" and not mid.lower().startswith(("mlx-community/", "mlx/")) \
                and "-mlx" not in mid.lower():
            verdict_be = "not_applicable"
        else:
            verdict_be = None
        state = (kvmap.get("_state") or {}).get(mid) or {}
        state_gib = sum(state.get(k, 0) for k in ("ssm_state", "ngram_embed", "mtp"))
        extra = (state.get("vision") or 0)
        m = hwfit.fit_one(ram, backend, row.get("weight_gib"),
                          kt * 1024 * ctx / 2**30, state_gib=state_gib,
                          extra_gib=extra)
        mid_ctx = m.get("margin_gib")
        rec = {
            "model_id": mid,
            "label": row.get("label"),
            "tier": row.get("tier"),
            "tier_gib": row.get("tier_gib"),
            "quant": row.get("quant"),
            "use_case": row.get("use_case"),
            "weight_gib": row.get("weight_gib"),
            "kv_gib": round(kt * 1024 * ctx / 2**30, 2),
            "kv_kib_per_tok": kt,
            "state_gib": round(state_gib, 3),
            "vision_gib": round(extra, 3) or None,
            "verdict": verdict_be or m.get("verdict"),
            "verdict_text": "— 无该后端权重" if verdict_be else m.get("verdict_text"),
            "reason": m.get("reason"),
            "margin_gib": mid_ctx,
            "must_resident_gib": m.get("must_resident_gib"),
            "wired_headroom_gib": m.get("wired_headroom_gib"),
            "evidence": row.get("evidence"),
            "needs_verify": True,
            "quant_note": row.get("quant_note") or (None if row.get("quant_exists") else "该仓没有该后端的标准 GGUF 档位"),
            "weight_is_min_tier": True,
            "in_use_case": bool(use_case and mid in use_case["preferred"]),
            "speed_refs": None,
        }
        if row.get("tier_gib") and row.get("tier_gib") >= 7 and row.get("quant") in ("Q2_K", "Q3_K_S"):
            rec["risk_quant"] = ("仓里只提供低比特档；展示用的 Q4 档字节未入表，"
                                 "实际装 Q4 会更吃内存，比表上更紧")
        if m.get("verdict") in ("no",) and (m.get("wired_headroom_gib") or 0) > 0:
            rec["remedy"] = "降上下文或换更小量化档"
        elif m.get("verdict") == "offload_only":
            rec["remedy"] = "只能走 SSD offload（速度掉 2–5 倍，社区量级），不建议当日常主力"
        elif m.get("verdict") == "demo":
            rec["remedy"] = "只适合单轮短演示，不要默认开长上下文"
        elif m.get("verdict") == "ok_slow":
            rec["remedy"] = "能用，但对话一长就要盯内存压力；先关浏览器/微信再试"
        elif m.get("verdict") == "smooth":
            rec["remedy"] = None
        out.append(rec)
    out.sort(key=lambda r: ({"smooth": 0, "ok_slow": 1, "demo": 2,
                             "offload_only": 3, "no": 4, "unknown": 5}.get(r["verdict"], 9),
                            -(r["margin_gib"] or -99)))
    return out


def risk_notes(ram, ctx, backend, best):
    notes = []
    if backend == "lmstudio":
        notes.append("LM Studio 运行时开销取 1.8–3.0GiB（GUI + 服务进程），"
                     "同样模型比 llama.cpp 少 1.6–2.4GiB 余量——这就是「为什么同一个模型，"
                     "LM Studio 说装不下、命令行却能跑」的原因。")
    if backend == "mlx-lm":
        notes.append("MLX 只认 MLX 权重（safetensors/_4bit 之类），本表候选全是 GGUF，"
                     "故 mlx-lm 列为 not_applicable；想走 MLX 要另下 MLX 版仓。")
    if ctx >= 32768:
        notes.append("32K 上下文让 KV cache 涨 4 倍（4B: 1.12→4.50GiB）。16GB 上几乎所有 4B 以上模型"
                     "都会掉到「只能演示」。不是模型不行，是上下文太长。")
    if ram == 16:
        notes.append("16GB 的 Metal 可 wired 上限 ≈12GiB（0.75×16，社区实测 "
                     "recommendedMaxWorkingSetSize=12713MB 印证）。超过就不报错而是疯狂换页——"
                     "所以必须留 ≥4GiB 余量给系统和你的浏览器。")
    if best and best["verdict"] == "offload_only":
        notes.append("这一档已经需要 SSD offload：首次命中慢、SSD 磨损、速度掉 2–5 倍"
                     "（社区量级，未本机复现）。")
    if not notes:
        notes.append("该组合内存账宽松，主要风险在模型能力而非内存。")
    return notes


def build_tree(rows, kvmap):
    tree = {
        "_doc": "EP01 选型决策树：输入（总内存 / 上下文 / 后端 / 用途 / 是否常驻日常 App）→ "
                "输出（推荐档位 / 候选 / 证据等级 / 风险）。所有内存判定由 model_lib/hwfit.py 重算，"
                "权重字节取自 evidence/fit_table.json（HF 真实分片字节）。",
        "primary_tier": 16,
        "tier_roles": {
            "16": {
                "role": "target_audience",
                "label": "16GB = 目标观众 / 决策基准",
                "why": "大多数 Mac 用户与入门用户买的就是 16GB；第一期所有重点结论、标题、封面都围绕这一档。"
                       "16GB 的结论有两个来源：① hwfit 内存账（E2 估算）；"
                       "② 在 24GB 拍摄机上**按 16GB 预算守门**跑出来的真机读数（E1_limited_budget_sim，受限实测）。"
                       "**不得把 24GB 全余量跑出来的结果标成 16GB**，也不得把受限实测说成「16GB 真机实测」。",
                "evidence_status": "E2 估算；有预算守门真机记录后为 E1_limited_budget_sim（受限实测）；"
                                   "不是 16GB 物理机实测",
            },
            "24": {
                "role": "creator_host",
                "label": "24GB = 拍摄机（默认按 16GB 预算用）",
                "why": "本项目只有一台 24GB Mac mini。它在本期的默认角色是**16GB 预算的试验台**："
                       "先量基线，再按 16GB 建预算，超预算的模型直接拒绝加载。"
                       "只有在明确要演示「多 8GB 买到什么」时，才把它按 24GB 全余量跑，"
                       "并且必须显式标「24GB 全余量 · 不属于 16GB 结论」。",
                "evidence_status": "16GB 预算守门 → E1_limited_budget_sim；24GB 全余量 → E1（只能是 24GB 结论）",
            },
            "32": {"role": "method_only", "label": "32GB = 方法可套用", "evidence_status": "E2 估算"},
            "48": {"role": "method_only", "label": "48GB = 方法可套用", "evidence_status": "E2 估算"},
        },
        "evidence_rule_per_tier": {
            "16": "E2 估算 → 预算守门实测后升 E1_limited_budget_sim；**永远不得说「16GB 真机实测」**",
            "24": "只有 24GB 全余量跑才算 E1，且必须显式写「24GB」；预算守门跑的是 16GB 口径，"
                  "每条记录要带 evidence_limits=[host_is_larger_than_budget]",
        },
        "budget_gate_16": {
            "why": "拍摄机是 24GB，观众大多是 16GB：不能拿物理余量当观众的上限",
            "formula": "16 GiB − (macOS + 日常 App 基线) − 后端运行时 − KV/上下文 − 安全余量 = 权重上限",
            "wired_gate": "Metal wired 按 16 算 = 0.75×16 = 12.0 GiB（按 24 算的 18GiB 是错的）",
            "inputs_8k": {"os+apps": "真机 collect 实测；无实测时用 4.0+1.5（heavy）",
                          "runtime": "llama.cpp 1.4 / LM Studio 3.0（取高值）",
                          "kv": "hwfit 按原仓 config 实算",
                          "safety": 1.2},
            "tools": ["budget_gate.py", "plan_16gb_sim.py"],
            "evidence_grades": {
                "E1_measured": "16GB 物理机实测（本期没有）",
                "E1_limited_budget_sim": "24GB 机按 16GB 预算守门 + 真机读数（本期目标等级）",
                "E2_config_file": "只有内存账，没有本机读数（当前全部候选）",
            },
        },
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "engine": "model_lib/hwfit.py::fit_one",
        "budget_rule": "可用预算 = 总内存 − macOS − 会话杂项 − 运行时(取高值) − 安全余量；"
                       "硬闸门 = 0.75 × 总内存（Metal wired）",
        "verdict_rule": {
            "smooth": "余量 ≥4GiB 且 wired 够 → 可当日常主力",
            "ok_slow": "余量 2–4GiB → 能跑但慢，长上下文/多任务要盯内存压力",
            "demo": "余量 <2GiB → 只能单轮短上下文演示",
            "offload_only": "权重进得了 wired 但预算不够 → 只能 SSD offload 体验级",
            "no": "余量 <0 且 offload 救不了 → 跑不动",
            "not_applicable": "该仓没有该后端权重路径",
        },
        "evidence_rule": {
            "E1_measured": "小内存物理机（16GB 真机）实测 tok/s/峰值 RSS（本期 0 条）",
            "E1_limited_budget_sim": "大内存机（24GB 拍摄机）按 16GB 预算守门 + 真机读数；"
                                     "比估算强，但**不等于 16GB 物理机**",
            "E2_config_file": "HF 真实字节 + 原仓 config 实算 → 内存账可信，速度不可说",
            "E3_partial": "缺量化档/KV 参数/原仓 config，结论封顶「只能演示」",
        },
        "inputs": {
            "ram_gb": {"type": "enum", "values": RAMS,
                       "how": "关于本机 → 内存（买之前看官网配置）"},
            "ctx": {"type": "enum", "values": CTXS,
                    "how": "你实际要喂多少上下文：4K≈一页文档；8K≈几页；32K≈一篇长报告/一个代码文件"},
            "backend": {"type": "enum", "values": [b for b, _ in BACKENDS],
                        "how": "想要 GUI 第一 → LM Studio；想要最省内存/可脚本化 → llama.cpp"},
            "use_case": {"type": "enum", "values": [u["id"] for u in USE_CASES],
                         "how": "一次只选主用途；多用途按「代码 > 视觉 > 写作 > 聊天」排优先级"},
            "daily_apps": {
                "type": "enum",
                "values": ["heavy", "light", "none"],
                "how": "heavy = 常开 Chrome 20 标签 + 微信 + VS Code；light = 只开浏览器少量标签；"
                       "none = 只跑模型",
                "default": "heavy",
                "note": "hwfit 预算里固定扣了 1.2–1.5GiB 会话杂项，"
                        "对应 light/none；heavy 额外 +1.5GiB 的等价说明见 daily_app_adjust",
            },
        },
        "daily_app_adjust": {
            "heavy": {"delta_gib": -1.5,
                      "evidence": "Z2 实测：16GB + qwen3:8b + Chrome/VS Code/微信 → 已用 13.2GB、"
                                  "Swap 1.1GB、内存压力变黄",
                      "rule": "余量 <2.5GiB 的一律降一档（smooth→ok_slow，ok_slow→demo）"},
            "light": {"delta_gib": -0.5, "evidence": "同 Z2，负载轻但仍有浏览器与系统进程"},
            "none": {"delta_gib": 0.0, "evidence": "hwfit 固定扣 1.2–1.5GiB 会话杂项即对应此档"},
        },
        "step0_measure_baseline": {
            "title": "先量你自己的内存基线（别抄别人的结论）",
            "commands": [
                {"cmd": "sysctl -n hw.memsize hw.model",
                 "read": "hw.memsize 是字节数，除以 1073741824 得 GiB；hw.model 是你的机型"},
                {"cmd": "vm_stat | head -12",
                 "read": "Page size 常为 16384；swapins/swapouts 只要持续增长就是在换页"},
                {"cmd": "sysctl -n kern.memorystatus_vm_pressure_level",
                 "read": "1=正常(绿) 2=警告(黄) 4=严重(红)，与活动监视器的压力条一一对应；"
                         "比 memory_pressure 的输出更适合脚本采样"},
                {"cmd": "ps -o rss= -p $(pgrep -d, -f 'Cursor|Chrome|WeChat|Docker') | awk '{s+=$1} END {print s/1048576\" GiB\"}'",
                 "read": "日常常开 App 的常驻合计量——这就是你要从 16GB 里先扣掉的"},
            ],
            "rule": "把「日常 App 常驻合计」记下来：<6GiB → light，6–9GiB → heavy，>9GiB → "
                    "16GB 机器不建议本地跑 4B 以上",
        },
        "host_budget_discipline": {
            "_doc": "拍摄机是 24GB，观众大多是 16GB：预算一律按 16 建，不用物理余量",
            "rule": [
                "先 collect 量基线，再按 16GB 建预算（budget_gate.py）",
                "超预算 = 直接拒绝加载，并录下拒绝原因（画面素材）",
                "预算内才安装/加载，同时采 RSS / swap / 压力等级 / tok/s / 首 token",
                "任何一条预算守门记录的证据等级是 E1_limited_budget_sim，不是 E1_measured",
            ],
            "cannot_do": "macOS 没有 cgroups，ulimit -v/-m 在 Apple Silicon 上被内核拒绝（EINVAL）；"
                         "所以做不到「把这台 Mac 变成 16GB」，只能做预算守门 + 真机观测 + 压力验证",
        },
        "flow": [
            {"step": 1, "ask": "你的 Mac 总内存多少？", "field": "ram_gb",
             "hint": "16GB = 入口档（本期重点示范）；24/32/48GB 同一张表照套"},
            {"step": 2, "ask": "你平时开着的 App 合计占多少？", "field": "daily_apps",
             "hint": "跑 Step0 命令量，别凭感觉"},
            {"step": 3, "ask": "你最常让它干什么？", "field": "use_case",
             "hint": "选一个主用途；没想清楚就先按「聊天/写作」"},
            {"step": 4, "ask": "你要它一次读多长的内容？", "field": "ctx",
             "hint": "默认 8K；要用长文档/代码库再升 32K，代价是 KV 涨 4 倍"},
            {"step": 5, "ask": "你想用哪个后端？", "field": "backend",
             "hint": "新手 LM Studio；够装得下又想省内存 → llama.cpp"},
        ],
        "branches": [],
        "upgrade_delta_16_vs_24": {
            "_doc": "对照表：同一模型同上下文下，16GB 档 vs 24GB 档的判定跃迁。"
                    "**这是账目对照，不是 16GB 实测**；EP01 的 16GB 结论以 16 档为准，"
                    "24 档只用于「多 8GB 买到什么」的说明，画面必须标 24GB。",
            "ctx": 8192,
            "backend": "llama.cpp",
            "evidence_16": "E2 估算（或 E1_limited_budget_sim，若该模型有预算守门记录）",
            "evidence_24": "E2 估算；24GB 全余量实跑可升 E1（只能标 24GB）",
            "rows": [],
        },
        "host_budget_sim_plan": {
            "_doc": "EP01 真机测试流程：在 24GB 拍摄机上按 16GB 预算守门。",
            "host": "24GB Mac mini（物理内存更大，但预算按 16 建）",
            "evidence_level": "E1_limited_budget_sim",
            "steps": [
                {"n": 1, "do": "plan_16gb_sim.py collect", "why": "量 macOS + 日常 App 基线，替换设计假设",
                 "artifact": "evidence/16gb_sim/baseline.json"},
                {"n": 2, "do": "budget_gate.py / plan_16gb_sim.py gate",
                 "why": "每个候选先过预算闸门；超限 = 拒绝加载 + 录拒绝原因", "artifact": "拒绝画面素材"},
                {"n": 3, "do": "plan_16gb_sim.py run --ctx 8192,32768",
                 "why": "放行的才加载；采 RSS/swap/压力/tok/s/首 token", "artifact": "evidence/16gb_sim/runs.jsonl"},
                {"n": 4, "do": "plan_16gb_sim.py check", "why": "缺列的记录不许当证据",
                 "artifact": "可用 / 不可用清单"},
                {"n": 5, "do": "plan_16gb_sim.py pressure-test（可选）",
                 "why": "warn 级压力反应模拟，只证明系统/后端会怎么反应", "artifact": "reaction_sim 记录"},
            ],
            "not_allowed": [
                "把这台 24GB 机说成 16GB 机",
                "把 24GB 全余量跑出来的读数标成 16GB",
                "把 pressure-test 当成「模拟出 16GB 缺内存」的证据",
                "预算闸门 denied 了还硬加载（那就等于回到用 24GB 余量跑）",
            ],
        },
        "speed_reference": {
            "label": "C 级 · 社区一手实测（非本机）",
            "rule": "视频里出现 tok/s 必须念出处；本机 16GB Mac mini 实测尚未补（E1=0 条）",
            "items": SPEED_REFS,
        },
        "sources": {},
    }

    ledger = load_ledger()
    for b, blabel in BACKENDS:
        for ram in RAMS:
            for ctx in CTXS:
                full = evaluate(ram, ctx, b, rows, kvmap)
                usable = [r for r in full if r["verdict"] in ("smooth", "ok_slow", "demo")]

                def by_capacity(r):
                    """预算内优先：先保证装得下（verdict 已排序），再按参数规模挑最大的，
                    最后才看余量。按余量排会选出 0.6B/1.5B（余量最大），
                    而用户要的是「能跑的最大档」——余量是"稳不稳"的辅助，不是主键。"""
                    return ({"smooth": 0, "ok_slow": 1, "demo": 2}.get(r["verdict"], 3),
                            -(r["tier_gib"] or 0), -(r["margin_gib"] or -99))

                # 推荐档位：优先 smooth 里能力最强的，其次 ok_slow
                smooth = sorted([r for r in usable if r["verdict"] == "smooth"], key=by_capacity)
                ok = sorted([r for r in usable if r["verdict"] == "ok_slow"], key=by_capacity)
                primary = smooth[0] if smooth else (ok[0] if ok else None)
                tier_txt = ("smooth" if smooth else "ok_slow" if ok else
                            "offload_only" if any(r["verdict"] == "offload_only" for r in full) else "no")
                per_use = {}
                for u in USE_CASES:
                    cands = [r for r in full if r["model_id"] in u["preferred"]]
                    cands.sort(key=lambda r: ({"smooth": 0, "ok_slow": 1, "demo": 2,
                                               "offload_only": 3, "no": 4}.get(r["verdict"], 9),
                                              -(r["tier_gib"] or 0),
                                              -(r["margin_gib"] or -99)))
                    best = cands[0] if cands else None
                    pick = best
                    # 若首选不可用（no/offload），退到同用途里最能当主力的档，并标 override
                    downgraded = False
                    if best and best["verdict"] in ("no", "offload_only"):
                        alt = sorted([r for r in full if r["verdict"] in ("smooth", "ok_slow", "demo")
                                      and r != best], key=by_capacity)
                        if alt:
                            pick = alt[0]
                            downgraded = True
                    elif best and best["verdict"] == "demo":
                        # 首选只能是演示档：同样要标"这是降级结果"，并带上更好的替代档
                        alt = sorted([r for r in full if r["verdict"] in ("smooth", "ok_slow")
                                      and r != best], key=by_capacity)
                        if alt:
                            pick = alt[0]
                            downgraded = True
                    for c in cands:
                        c["speed_refs"] = match_speed(c["model_id"], c["tier"]) or None
                    per_use[u["id"]] = {
                        "label": u["label"],
                        "preferred_model": best["label"] if best else None,
                        "preferred_verdict": best["verdict"] if best else None,
                        "recommended": pick["label"] if pick else None,
                        "recommended_model_id": pick["model_id"] if pick else None,
                        "recommended_verdict": pick["verdict"] if pick else None,
                        "recommended_margin_gib": pick["margin_gib"] if pick else None,
                        "downgraded_from_preferred": downgraded,
                        "evidence": pick["evidence"] if pick else None,
                        "needs_verify": True,
                        "why": u["why"],
                        "candidates": [{k: c[k] for k in
                                        ("model_id", "label", "tier", "quant", "weight_gib", "kv_gib",
                                         "verdict", "verdict_text", "reason", "margin_gib",
                                         "evidence", "speed_refs", "remedy")}
                                       for c in cands],
                    }
                branch = {
                    "id": f"{ram}g-{ctx//1024}k-{b}",
                    "if": {"ram_gb": ram, "ctx": ctx, "backend": b},
                    "tier": tier_txt,
                    "tier_text": {"smooth": "可当日常主力", "ok_slow": "能跑，别当主力",
                                  "demo": "只能演示", "offload_only": "只能 SSD offload",
                                  "no": "跑不动"}[tier_txt],
                    "headline_model": primary["label"] if primary else None,
                    "headline_margin_gib": primary["margin_gib"] if primary else None,
                    "headline_evidence": primary["evidence"] if primary else None,
                    "counts": {k: sum(1 for r in full if r["verdict"] == k)
                               for k in ("smooth", "ok_slow", "demo", "offload_only", "no")},
                    "by_use_case": per_use,
                    "risks": risk_notes(ram, ctx, b, primary),
                    "all_models": full,
                }
                tree["branches"].append(branch)

    for rid in ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"):
        it = ledger.get(rid)
        if it:
            tree["sources"][rid] = {"source": it["source"], "url": it["url"],
                                    "machine": it["machine"], "fact": it["fact"],
                                    "level": "C · 社区（非本机实测）"}

    # ---- 16GB vs 24GB 跃迁表（叙事核心，全部同一份 hwfit 实算）
    b16 = next(x for x in tree["branches"] if x["if"] == {"ram_gb": 16, "ctx": 8192,
                                                          "backend": "llama.cpp"})
    b24 = next(x for x in tree["branches"] if x["if"] == {"ram_gb": 24, "ctx": 8192,
                                                          "backend": "llama.cpp"})
    m24 = {m["model_id"]: m for m in b24["all_models"]}
    for m in b16["all_models"]:
        o = m24.get(m["model_id"])
        if not o:
            continue
        tree["upgrade_delta_16_vs_24"]["rows"].append({
            "model_id": m["model_id"], "label": m["label"], "quant": m["quant"],
            "weight_gib": m["weight_gib"],
            "ctx": 8192,
            "v16": m["verdict"], "v16_text": m["verdict_text"], "v16_margin_gib": m["margin_gib"],
            "v24": o["verdict"], "v24_text": o["verdict_text"], "v24_margin_gib": o["margin_gib"],
            "upgraded": m["verdict"] != o["verdict"],
            "evidence_16": "E2 估算（无 16GB 物理机；有预算守门记录时为 E1_limited_budget_sim）",
            "evidence_24": "E2 估算；24GB 全余量实跑可升 E1（只能标 24GB）",
        })
    tree["upgrade_delta_16_vs_24"]["upgraded_models"] = [
        r["label"] for r in tree["upgrade_delta_16_vs_24"]["rows"] if r["upgraded"]]
    return tree


def _gate_plan(branch, rows_by_label):
    """在给定分支上跑一遍 16GB 预算闸门（与 budget_gate.py 同一公式），
    返回 [(label, total_gib, admit, code)]，用于「超限 = 不加载」的展示。"""
    import importlib.util
    p = os.path.join(EP, "budget_gate.py")
    spec = importlib.util.spec_from_file_location("budget_gate_ep01", p)
    bg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bg)
    baseline = bg.load_baseline(None, "heavy")
    bud = bg.compute(branch["if"]["ctx"], branch["if"]["backend"], baseline)
    out = []
    for m in branch["all_models"]:
        total = (m["weight_gib"] or 0) + (m["kv_gib"] or 0) + (m.get("state_gib") or 0) \
            + (m.get("vision_gib") or 0)
        g = bg.gate(m["weight_gib"], m["kv_gib"] or 0, m.get("state_gib") or 0,
                    m.get("vision_gib") or 0, bud, branch["if"]["backend"])
        out.append((m["label"], m["quant"], total, g["admit"], g["code"]))
    out.sort(key=lambda x: x[2])
    return bud, out


def write_md(tree):
    L = []
    L.append("# EP01 决策树摘要（16/24/32/48GB × 4K/8K/32K × 三后端）\n")
    L.append("> 生成 %s ｜ 判定引擎 `%s` ｜ 全部 `needs_verify=true`\n"
             % (tree["generated_at"], tree["engine"]))
    L.append("## 口径：24GB 拍摄机，按 16GB 预算测\n")
    L.append("> **视频服务 16GB 用户，所以拍摄机（24GB）不能拿物理余量跑模型。**\n"
             "> 每个候选先过 16GB 预算闸门：超限 = 不加载，并录下拒绝原因；"
             "预算内才装、才测。\n"
             "> 证据等级是 `E1_limited_budget_sim`（受限实测），**不是** 16GB 物理机实测。\n")
    bg0 = tree["budget_gate_16"]
    L.append("**预算公式**：" + bg0["formula"] + "\n")
    L.append("| 档位 | 16GB 预算（heavy 设计假设） | 说明 |")
    L.append("|---|---|---|")
    for name, be, ctx, total, fixed, cap in (
            ("llama.cpp / 8K", "llama.cpp", 8192, 16.0, 4.0 + 1.5 + 1.2 + 1.4 + 1.2,
             16.0 - (4.0 + 1.5 + 1.2 + 1.4 + 1.2)),
            ("llama.cpp / 32K", "llama.cpp", 32768, 16.0, 4.0 + 1.5 + 1.2 + 1.4 + 1.2,
             16.0 - (4.0 + 1.5 + 1.2 + 1.4 + 1.2)),
            ("LM Studio / 8K", "lmstudio", 8192, 16.0, 4.0 + 1.5 + 1.2 + 3.0 + 1.2,
             16.0 - (4.0 + 1.5 + 1.2 + 3.0 + 1.2))):
        L.append("| %s | %.1f GiB | 系统 4.0 + 日常App 1.5 + 杂项 1.2 + 运行时 %.1f + 安全 1.2 |"
                 % (name, cap, fixed - (4.0 + 1.5 + 1.2 + 1.2)))
    L.append("\n> 上下文两档（8K / 32K）用的是**同一套预算**，差别在 KV："
             "KV 计入「权重 + KV + 状态」而不占预算额度，所以 32K 的拒绝更多来自总量超限。"
             "Metal wired 闸门按 16 算 = **12.0 GiB**（不是 24GB 的 18GiB）。\n")
    L.append("## 一张总表：给定内存 × 上下文，各用途该装哪个（llama.cpp）\n")
    L.append("| 内存 | 上下文 | 聊天/写作 | 写代码 | 看图 | 数学/结构化 | 离线隐私 |")
    L.append("|---|---|---|---|---|---|---|")
    for ram in RAMS:
        for ctx in CTXS:
            br = next(x for x in tree["branches"]
                      if x["if"] == {"ram_gb": ram, "ctx": ctx, "backend": "llama.cpp"})
            cells = []
            for u in USE_CASES:
                v = br["by_use_case"][u["id"]]
                if not v["recommended"] or v["recommended_verdict"] not in ("smooth", "ok_slow"):
                    cells.append("—（没有能当主力的档）")
                    continue
                ok = v["recommended_verdict"] == "smooth"
                cells.append("%s%s（%+.1fG）" % (
                    v["recommended"], "" if ok else " ⚠️只能凑合",
                    v["recommended_margin_gib"] or 0))
            L.append("| %dGB | %s | %s |" % (ram, "%dK" % (ctx // 1024), " | ".join(cells)))
    L.append("\n> 同一台机器换后端（LM Studio 运行时多 1.6–2.4GiB）会整档往下掉，见下表。\n")
    L.append("| 后端 | 内存 | 4K | 8K | 32K |")
    L.append("|---|---|---|---|---|")
    for b, blabel in BACKENDS:
        for ram in RAMS:
            cells = []
            for ctx in CTXS:
                br = next(x for x in tree["branches"]
                          if x["if"] == {"ram_gb": ram, "ctx": ctx, "backend": b})
                main = br["by_use_case"]["chat_writing"]["recommended"]
                if b == "mlx-lm":
                    cells.append("n/a（候选是 GGUF 仓）")
                elif main:
                    cells.append("%s（%s, %+.2fG）" % (main, br["tier_text"],
                                                     br["headline_margin_gib"] or 0))
                else:
                    cells.append("—")
            L.append("| %s | %dGB | %s |" % (b, ram, " | ".join(cells)))
    L.append("\n## 16GB 重点：8K 上下文下的用途分层（llama.cpp）\n")
    br = next(x for x in tree["branches"] if x["if"] == {"ram_gb": 16, "ctx": 8192, "backend": "llama.cpp"})
    L.append("| 用途 | 首选 | 判定 | 余量 | 证据 | 说明 |")
    L.append("|---|---|---|---|---|---|")
    for u in USE_CASES:
        v = br["by_use_case"][u["id"]]
        L.append("| %s | %s | %s | %+.2f GiB | %s | %s |" % (
            v["label"], v["preferred_model"] or "—", v["preferred_verdict"] or "—",
            v["recommended_margin_gib"] if v["recommended_margin_gib"] is not None else 0,
            v["evidence"],
            ("首选是演示档 → 已降级到 " + (v["recommended"] or "-")) if v["downgraded_from_preferred"] else ""))
    L.append("\n## 16GB / llama.cpp / 8K：逐模型内存账 + 预算闸门结果\n")
    bud8, gates = _gate_plan(br, {})
    L.append("> 预算：总 16.0 − 系统 4.0 − 日常App 1.5 − 杂项 1.2 − 运行时 1.4 − 安全 1.2"
             " = **权重上限 %.2f GiB**；Metal wired（0.75×16）= **%.1f GiB**\n"
             % (bud8["weight_cap_gib"], bud8["metal_wired_gib"]))
    L.append("| 模型 | 量化 | 权重 | KV@8K | 合计 | 闸门 | 判定 | 证据 |")
    L.append("|---|---|---|---|---|---|---|---|")
    by_label = {m["label"]: m for m in br["all_models"]}
    for label, quant, total, admit, code in gates:
        m = by_label[label]
        L.append("| %s | %s | %.2f | %.2f | %.2f | %s | %s | %s |" % (
            label, quant, m["weight_gib"] or 0, m["kv_gib"] or 0, total,
            "✅ 放行" if admit else "⛔ 拒绝（%s）" % code,
            m["verdict_text"], m["evidence"]))
    L.append("\n> ⛔ 拒绝 = 真机测试时**不加载**，并把这个拒绝原因直接做成画面素材。\n")
    L.append("## 16GB / llama.cpp / 32K：同两档对比\n")
    br32 = next(x for x in tree["branches"] if x["if"] == {"ram_gb": 16, "ctx": 32768, "backend": "llama.cpp"})
    bud32, gates32 = _gate_plan(br32, {})
    L.append("| 模型 | 量化 | 权重 | KV@32K | 合计 | 闸门 | 判定 |")
    L.append("|---|---|---|---|---|---|---|")
    by_label32 = {m["label"]: m for m in br32["all_models"]}
    for label, quant, total, admit, code in gates32:
        m = by_label32[label]
        L.append("| %s | %s | %.2f | %.2f | %.2f | %s | %s |" % (
            label, quant, m["weight_gib"] or 0, m["kv_gib"] or 0, total,
            "✅ 放行" if admit else "⛔ 拒绝（%s）" % code, m["verdict_text"]))
    L.append("\n## 风险清单（16GB）\n")
    for x in br["risks"]:
        L.append("- " + x)
    L.append("\n## 速度数据：只有 C 级，无 E1\n")
    L.append("| ID | 数字 | 出处 |")
    L.append("|---|---|---|")
    for s in tree["speed_reference"]["items"]:
        L.append("| %s | %s | %s |" % (s["id"], s["human"], s["human"] and
                                       tree["sources"].get(s["id"], {}).get("url", "")))
    L.append("\n**本机 16GB 物理机实测为 0 条**：视频里出现 tok/s 必须念「社区实测，出处 ×××」，"
             "不得称本机实测；24GB 机按 16GB 预算跑出来的读数只能叫「受限实测」。\n")
    open(OUT_MD, "w").write("\n".join(L))
    return "\n".join(L)


def main():
    rows, table, kvmap = load_table()
    tree = build_tree(rows, kvmap)
    json.dump(tree, open(OUT_JSON, "w"), ensure_ascii=False, indent=1)
    md = write_md(tree)
    print("branches", len(tree["branches"]))
    print(md[:2500])


if __name__ == "__main__":
    main()

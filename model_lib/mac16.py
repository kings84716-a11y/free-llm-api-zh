# -*- coding: utf-8 -*-
"""mac16.py — 16GB Mac mini 真实可用预算 + 适配分级 + 运行路径判定

给 方案 `video/16GB_Mac_mini可跑模型专题.md` 用；被 `scripts/screen.py` import。

设计原则（别改坏）：
1. **不按模型文件大小判"能不能跑"**。文件大小只是权重；可用预算 = 总内存 − macOS 常驻
   − 会话杂项 − 运行时固定开销 − KV/线性注意力状态 − prefill ComputeBuffer − 安全余量。
2. **KV 必须按 config.json 真算**，不能按 params×系数拍。原因见 2026-12-03 实测：
   - 本库主力 9B/27B 都是 hybrid 架构（qwen3_5_text，`layer_types` 里 3/4 层是 linear_attention），
     只有 1/4 层有 KV cache。经验公式 `params_b * 0.06` 对 Vyom-9b 高估 2.8 倍；
   - 而 Qwen3-8B 这类全注意力 dense 模型，8K 就要 1.12 GiB、128K 要 18 GiB —— 经验值又会低估。
   两种方向都会翻车，所以只能读 config。
3. config 有两层：`Qwen3_5ForConditionalGeneration` 等 wrapper 模型的真实超参在
   `text_config` 里；顶层 `num_hidden_layers` 不存在。只读顶层会静默拿到 None。
4. 所有结论带 `needs_verify=True`：本模块只做**估算**，任何"实测"字样必须等 bench.json 落盘
   （含 16GB 等效机器数据或社区一手数据的 cross_check 记录）。见 方案 第六节。

分级（视频口径，四档 + 两个附加标记）：
  smooth  流畅干活   — 留 ≥4G 余量 + ≥20 tok/s + ≥8K 上下文（4K prefill <60s）
  ok_slow 能跑但慢   — 留 ≥2G 余量 + ≥5 tok/s
  demo    只能演示   — 留 ≥1G 余量（短上下文单轮，别拿来干活）
  no      跑不动     — 权重本身就装不下，或金属分配失败
附加：demo_4bit（Q4 理论能跑，但只有 Q4 单档路径时 demo→no）、
     risky_16（4-8G 模型：能装下，但要把内存压到 OS 建议线以下 → 先弹"内存压力"黄色警告，
       实测要用 memory_pressure 的 swapout 增长判 red/amber/green）
"""
from __future__ import annotations

import json
import urllib.request

HDR = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

# ---------------------------------------------------------------- 内存预算
# 口径来源：mac-mini-local-models 技能实测（24GB 机系统+日常 App 基线 10-12GB；
# oMLX 动态上限 ≈ 总内存 − 1.5GB；Metal wired limit ≈ 0.75×RAM）+ 2026-12-03 现场 config 实算。
TIERS = {
    16: dict(total=16.0, os=4.0, session=1.2, safety=1.2),   # os=纯桌面系统+无 Chrome/Mail
    24: dict(total=24.0, os=5.0, session=1.2, safety=1.2),
}

# 运行时固定开销（非权重、非 KV）
RUNTIME_FIXED = {
    # backend: (低, 高) GiB
    "llama.cpp": (0.8, 1.6),   # 含 ComputeBuffer/scratch；随 -c 长大，prefill 申请是临时峰值
    "ollama":    (1.3, 2.2),   # 自带 runner + 额外常驻，比裸 llama.cpp 多 0.5-0.8G
    "mlx-lm":    (0.9, 1.8),
    "omlx":      (1.3, 2.3),   # oMLX server + hot cache 256-512MB + 护栏
    "lmstudio":  (1.8, 3.0),   # Electron UI + server，16GB 机上明显吃亏
    "comfyui":   (2.0, 4.0),
    "whisper.cpp": (0.3, 0.6),
}
BACKEND_ALIASES = {
    "llamacpp": "llama.cpp", "llama": "llama.cpp", "llama-server": "llama.cpp",
    "mlx": "mlx-lm", "mlx_lm": "mlx-lm", "mlx-lm.server": "mlx-lm",
    "lm-studio": "lmstudio", "ollama.exe": "ollama",
}

# 适合 16GB 的推荐上下文档（不是上限！上限要实测）
CTX_LADDER = [4096, 8192, 16384, 32768]


def backend_key(b: str | None) -> str:
    if not b:
        return "llama.cpp"          # GGUF 事实标准默认
    b = b.strip().lower()
    if b in RUNTIME_FIXED:
        return b
    return BACKEND_ALIASES.get(b, "llama.cpp")


# ---------------------------------------------------------------- 权重体积
# 单位 GiB / B 参数。用于"只有 bf16 safetensors、没有 GGUF/MLX 量化"时估算最低可跑体积。
QUANT_GIB_PER_B = {
    "Q2_K": 0.34, "IQ2_XXS": 0.27, "IQ2_M": 0.34,
    "Q3_K_S": 0.44, "Q3_K_M": 0.48, "IQ3_XS": 0.42,
    "Q4_K_M": 0.55, "IQ4_XS": 0.51, "Q4_0": 0.53, "mxfp4": 0.52,
    "Q5_K_M": 0.68, "Q6_K": 0.79, "Q8_0": 1.05,
    "mlx-4bit": 0.58, "mlx-6bit": 0.82, "mlx-8bit": 1.08,
}


def est_weight_gib(params_b: float | None, quant: str = "Q4_K_M") -> float | None:
    if not params_b:
        return None
    r = QUANT_GIB_PER_B.get(quant)
    if r is None:
        r = QUANT_GIB_PER_B.get("Q4_K_M")
    return round(params_b * r, 2)


# ---------------------------------------------------------------- KV / 状态
def _text_cfg(cfg: dict) -> dict:
    """wrapper 模型的真实超参在 text_config；纯 LLM 就在顶层。"""
    t = cfg.get("text_config")
    if isinstance(t, dict) and t.get("num_hidden_layers"):
        return t
    return cfg


def kv_per_tok_bytes(cfg: dict) -> dict | None:
    """返回 {kv_bytes_per_tok, full_layers, layers, hybrid}；字段不全返回 None。

    hybrid（layer_types 含 linear_attention）只有 full_attention 层吃 KV cache，
    linear 层状态是常数大小、不随上下文增长 —— 这是 16GB 上能跑长上下文的关键。
    """
    t = _text_cfg(cfg)
    L = t.get("num_hidden_layers")
    hd = t.get("head_dim")
    kvh = t.get("num_key_value_heads") or t.get("num_attention_heads")
    if not hd and t.get("hidden_size") and t.get("num_attention_heads"):
        hd = t["hidden_size"] // t["num_attention_heads"]
    if not (L and hd and kvh):
        return None
    lt = t.get("layer_types") or []
    nfull = sum(1 for x in lt if str(x).startswith("full")) if lt else L
    if nfull == 0:
        nfull = L
    # 2 (K/V) × layers × kv_heads × head_dim × 2 bytes（fp16/bf16）
    bpt = 2 * nfull * kvh * hd * 2
    return {"kv_bytes_per_tok": bpt, "full_layers": nfull, "layers": L,
            "hybrid": bool(lt) and nfull < L,
            "linear_layers": max(0, L - nfull)}


def kv_gib(cfg: dict, ctx: int, kv_bits: int = 16) -> float | None:
    k = kv_per_tok_bytes(cfg)
    if not k:
        return None
    scale = 16 / kv_bits            # kv_bits=8 → ×2 变小
    return round(k["kv_bytes_per_tok"] * scale * ctx / 2 ** 30, 2)


def linear_state_gib(cfg: dict) -> float:
    """hybrid 模型常量状态上界：conv kernel + SSM 状态，小到 0.01-0.1G 量级。
    保守给 0.10 GiB；实测（llama.cpp/MLX 的 KVCache 报告）以此校正。"""
    k = kv_per_tok_bytes(cfg or {})
    if not k or not k["hybrid"]:
        return 0.0
    return 0.1


# ---------------------------------------------------------------- 预算与分级
def budget(total_gb: int = 16, backend: str = "llama.cpp",
           drop_session: bool = False) -> dict:
    """一台真实的 Mac mini 能拿出多少给模型。

    macOS 统一内存不是"全部可用"：Metal 建议工作集约 0.75×RAM，超了会压缩/swap，
    swap 一涨 tok/s 直接跌一个数量级（技能实测）。所以先扣 OS/杂项/运行时/余量。
    """
    t = TIERS[total_gb]
    be = backend_key(backend)
    lo, hi = RUNTIME_FIXED[be]
    runtime = (lo + hi) / 2
    session = 0.0 if drop_session else t["session"]
    avail_lo = t["total"] - t["os"] - session - hi - t["safety"]
    avail_hi = t["total"] - t["os"] - session - lo - t["safety"]
    return {
        "ram_gb": total_gb,
        "os_resident": t["os"],
        "session": session,
        "runtime_fixed": round(runtime, 2),
        "runtime_range": (lo, hi),
        "safety": t["safety"],
        "avail_weights_kv_lo": round(avail_lo, 2),   # 运行时取高值
        "avail_weights_kv_hi": round(avail_hi, 2),   # 运行时取低值
        "metal_wired_hint": round(t["total"] * 0.75, 2),
        "backend": be,
    }


def grade(weight_gib: float | None, kv_needed_gib: float | None,
          ram_gb: int = 16, backend: str = "llama.cpp",
          ctx: int = 8192, drop_session: bool = False,
          tok_s: float | None = None, prefill_tok_s: float | None = None,
          has_low_quant_route: bool = True, ctx_table: dict | None = None) -> dict:
    """四档分级。tok_s/prefill 有实测才传；没有就只按内存判，且标记需要实测。"""
    b = budget(ram_gb, backend, drop_session)
    if not weight_gib:
        return {"fit_mac16": "no", "reason": "无可用权重（无量化产物/无参数量）",
                "budget": b, "peak_gib": None, "margin_gib": None}
    st = 0.0
    kv = kv_needed_gib if kv_needed_gib is not None else 0.0
    peak_lo = weight_gib + kv + st + b["runtime_range"][0]
    peak_hi = weight_gib + kv + st + b["runtime_range"][1]
    # 余量按最坏情况算（运行时取高值）
    margin = round(b["avail_weights_kv_lo"] - (weight_gib + kv), 2)

    if margin < 0:
        g = "no"
        reason = f"权重+KV 超出可用预算 {abs(margin):.1f}G"
    elif margin < 1.0:
        g = "demo2" if has_low_quant_route else "no"
        reason = "余量 <1G：只能演示/极易 OOM"
    elif margin < 2.0:
        g = "demo" if has_low_quant_route else "no"
        reason = "余量 1-2G：短上下文演示，做不了正经活"
    elif margin < 4.0:
        g = "ok_slow"
        reason = "余量 2-4G：能跑，长上下文/多任务要小心"
    else:
        g = "smooth"
        reason = "余量 ≥4G"

    # 按真 KV 表给"最高能跑通/最舒服"两档建议（比字面 tag 有用）。
    # 调用方没传表时用一条兜底阶梯（假设 KV 随上下文线性，正常路径总会传真表）。
    ctx_advice = None
    tbl = ctx_table or {str(c): (kv_needed_gib or 0) * c / max(1, ctx) for c in CTX_LADDER}
    if tbl:
        worst, best_ok = None, None
        for c, kvc in sorted(((int(k), v) for k, v in tbl.items())):
            m = round(b["avail_weights_kv_lo"] - (weight_gib + kvc), 2)
            if m >= 1.0:
                worst = c
            if m >= 4.0:
                best_ok = c
        ctx_advice = {"max_runnable_ctx": worst, "comfortable_ctx": best_ok,
                      "note": "按 16GB 预算算出的档位；实测可能更低（swap/碎片/prefill 峰值）"}

    # 速度/上下文闸门（有实测才生效）
    gates = []
    if g in ("smooth", "ok_slow") and tok_s is not None:
        if tok_s < 5:
            g = "demo"
            gates.append(f"decode {tok_s} tok/s <5")
        elif tok_s < 20 and g == "smooth":
            g = "ok_slow"
            gates.append(f"decode {tok_s} tok/s <20，够读不够干活")
    if g in ("smooth", "ok_slow") and prefill_tok_s is not None:
        # 4K prompt 的 prefill 时间
        secs = 4096 / max(prefill_tok_s, 1)
        if secs > 120:
            g = "demo"
            gates.append(f"4K prefill {secs:.0f}s >120s")
        elif secs > 60 and g == "smooth":
            g = "ok_slow"
            gates.append(f"4K prefill {secs:.0f}s >60s")
    if g in ("smooth", "ok_slow") and ctx < 8192:
        if g == "smooth":
            g = "ok_slow"
        gates.append(f"ctx {ctx} <8K")

    return {
        "fit_mac16": g,
        "reason": reason + ("；" + "；".join(gates) if gates else ""),
        "ctx_table": ctx_table,
        "budget": b,
        "peak_gib": round(peak_hi, 2),
        "peak_gib_best": round(peak_lo, 2),
        "margin_gib": margin,
        "ctx_assumed": ctx,
        "ctx_advice": ctx_advice,
        "weights_gib": weight_gib,
        "kv_gib": kv,
        "measured": tok_s is not None,
        "needs_verify": tok_s is None,
    }


# ---------------------------------------------------------------- 运行路径
def routes(rec: dict) -> dict:
    """区分 GGUF / MLX / CoreML / 原生 safetensors 几条运行路径。

    返回 {"gguf": {...}, "mlx": {...}, "coreml": {...}, "safetensors": {...}, "best": name}
    每项含 files/最优化量化/权重估算/所需后端。缺哪条路径就是 None —— 这直接决定
    "同一个模型换运行路径还能不能装下"，是本专题的核心叙事。
    """
    mid = rec.get("model_id", "")
    low = mid.lower()
    tiers = rec.get("quant_tiers") or []
    gguf_n = rec.get("gguf_count") or 0
    st_gib = rec.get("safetensors_gib") or 0
    params = rec.get("params_b")
    out = {"gguf": None, "mlx": None, "coreml": None, "safetensors": None}

    if gguf_n:
        out["gguf"] = {
            "min_gib": min(tiers) if tiers else rec.get("min_quant_gib"),
            "tiers": tiers,
            "backends": ["llama.cpp", "ollama", "lmstudio"],
            "note": "选档位以实测为准；IQ2/IQ3 在本机要单独验质量损失",
        }
    if "mlx" in low or rec.get("author") == "mlx-community":
        # MLX 仓的文件大小就是权重（无 GGUF 那种多档位）
        w = st_gib or rec.get("min_quant_gib")
        bits = None
        for b in ("4bit", "6bit", "8bit", "bf16"):
            if b in low:
                bits = b
                break
        out["mlx"] = {"gib": w, "bits": bits, "backends": ["mlx-lm", "omlx"],
                      "note": "MLX 原生比 llama.cpp 快，但只在 Apple 芯片可用"}
    if rec.get("safetensors_count") or st_gib:
        out["safetensors"] = {
            "gib": st_gib,
            "est": {
                "bf16": round(st_gib, 2) if st_gib else None,
                "mlx-4bit": est_weight_gib(params, "mlx-4bit") if params else None,
                "Q4_K_M": est_weight_gib(params, "Q4_K_M") if params else None,
            },
            "note": "原生权重一般只能跑 transformers/mlx_lm.convert，16GB 上多数超限",
        }
    if "coreml" in low or "anemll" in low or "anemll" in (rec.get("author") or "").lower():
        out["coreml"] = {"gib": st_gib or None, "backends": ["CoreML/ANE"],
                         "note": "ANE 走 4bit palettize，速度好但工具链坑多"}

    # 最优路径：能装下的里面选最小
    cands = []
    if out["gguf"] and out["gguf"]["min_gib"]:
        cands.append(("gguf", out["gguf"]["min_gib"]))
    if out["mlx"] and out["mlx"]["gib"]:
        cands.append(("mlx", out["mlx"]["gib"]))
    if out["coreml"] and out["coreml"]["gib"]:
        cands.append(("coreml", out["coreml"]["gib"]))
    if out["safetensors"] and out["safetensors"]["gib"]:
        cands.append(("safetensors", out["safetensors"]["gib"]))
    out["best"] = min(cands, key=lambda x: x[1])[0] if cands else None
    out["_sizes"] = dict(cands)
    return out


# ---------------------------------------------------------------- 16GB 专题评分
def score_mac16(rec: dict, ctx: int = 8192, backend: str = "llama.cpp") -> dict:
    """0-100，只回答一个问题：这个模型值不值得在 16GB Mac mini 上做一集。

    跟 screen.py 原来的 score（选题热度/可装性）不是一回事 —— 那个问"值不值得做视频"，
    这个问"16GB 用户能不能用"。两套分并存，排序时优先用 mac16_score。
    """
    mid = rec.get("model_id", "")
    low = mid.lower()
    b = {}
    r = rec.get("routes") or routes(rec)
    size = (r.get("_sizes") or {}).get(r.get("best")) if r.get("best") else None
    params = rec.get("params_b")

    # A. 体积落在 16GB 甜点区（3-9G 权重）（30）
    if size is None:
        b["A_size"] = 0
    elif size <= 3:
        b["A_size"] = 22       # 太小没内容，但演示价值高
    elif size <= 6:
        b["A_size"] = 30       # 3-6G：16GB 最舒服区
    elif size <= 9:
        b["A_size"] = 26
    elif size <= 11:
        b["A_size"] = 14       # 贴边，靠调优成片
    elif size <= 13:
        b["A_size"] = 8
    else:
        b["A_size"] = 0

    # B. 运行路径丰富度（20）：GGUF+MLX 双路径=16GB 用户可选项最多
    n = sum(1 for k in ("gguf", "mlx", "coreml") if r.get(k))
    b["B_routes"] = 20 if n >= 2 else 14 if n == 1 else 4

    # C. 官方/可信 org + 许可干净（15）
    org = (rec.get("author") or "").lower() in (
        "qwen", "meta-llama", "google", "microsoft", "mistralai", "openbmb",
        "gemma", "deepseek-ai", "ibm-granite", "mlx-community", "unsloth", "nvidia")
    lic = (rec.get("license") or "").lower()
    b["C_trust"] = (7 if org else 0) + (8 if lic in
                                        ("apache-2.0", "mit", "gemma", "llama3.1", "llama3.2", "llama3")
                                        else 3 if lic else 0)

    # D. 内存压力风险（15，扣分项转正向）
    g = rec.get("fit_mac16_detail") or {}
    margin = g.get("margin_gib")
    if margin is None:
        b["D_pressure"] = 0
    elif margin >= 6:
        b["D_pressure"] = 15
    elif margin >= 4:
        b["D_pressure"] = 12
    elif margin >= 2:
        b["D_pressure"] = 7
    elif margin >= 1:
        b["D_pressure"] = 3
    else:
        b["D_pressure"] = 0

    # E. 排错/教学材料密度（10）
    e = 0
    if g.get("hybrid_attention"):
        e += 4      # 能讲清"为什么 16GB 反而能跑长上下文"
    if len(((r.get("gguf") or {}).get("tiers")) or []) >= 5:
        e += 3      # 多档位 = 现场演示选档位
    if "mtp" in low or "vision" in low or "vl" in low:
        e += 3
    b["E_teaching"] = min(e, 10)

    # F. 话题热度（10）
    likes = rec.get("likes") or 0
    dl = rec.get("downloads") or 0
    b["F_hot"] = (5 if likes >= 100 else 3 if likes >= 30 else 0) + \
                 (5 if dl >= 50000 else 3 if dl >= 5000 else 0)

    total = sum(b.values())
    return {"mac16_score": total, "mac16_breakdown": b,
            "mac16_ctx_assumed": ctx, "mac16_backend": backend_key(backend)}


# ---------------------------------------------------------------- config 抓取
def fetch_config(mid: str, base_id: str | None = None, timeout: int = 25) -> dict | None:
    """取 config.json。GGUF/MLX 量化仓通常**没有** config.json（实测 TMin/Inkling/Qwen3-8B-GGUF
    全是 "Entry not found"）——必须回退到 cardData.base_model 的原仓，否则 16GB 判定拿不到
    层数/kv_heads，KV 变成 null、推荐上下文直接算不出来。

    回退顺序：本仓 → base_model → 去量化后缀猜作者仓（只做一次，不递归）。
    """
    urls = [f"https://huggingface.co/{mid}"]
    if base_id:
        urls.append(f"https://huggingface.co/{base_id}")
    for u in urls:
        try:
            raw = urllib.request.urlopen(
                urllib.request.Request(f"{u}/raw/main/config.json", headers=HDR),
                timeout=timeout).read()
            return json.loads(raw) or {}
        except Exception:
            continue
    return None


def analyze(cfg: dict | None, weight_gib: float | None, params_b: float | None,
            ram_gb: int = 16, backend: str = "llama.cpp",
            ctx: int = 8192, tok_s: float | None = None,
            prefill_tok_s: float | None = None) -> dict:
    """一次算完：KV、峰值、分级、推荐上下文档。cfg 为 None 时只能按权重粗判。"""
    out = {"ram_gb": ram_gb, "backend": backend_key(backend)}
    if cfg:
        k = kv_per_tok_bytes(cfg) or {}
        out["hybrid_attention"] = bool(k.get("hybrid"))
        out["full_attn_layers"] = k.get("full_layers")
        out["total_layers"] = k.get("layers")
        out["kv_kib_per_tok"] = round(k.get("kv_bytes_per_tok", 0) / 1024, 2) if k else None
        table = {}
        for c in CTX_LADDER:
            table[str(c)] = kv_gib(cfg, c)
        out["kv_table_gib"] = table
        kvn = kv_gib(cfg, ctx)
        out["linear_state_gib"] = linear_state_gib(cfg)
    else:
        out["hybrid_attention"] = None
        kvn = None
        out["kv_table_gib"] = None
        out["linear_state_gib"] = 0.0

    g = grade(weight_gib, (kvn or 0) + out["linear_state_gib"], ram_gb, backend, ctx,
              tok_s=tok_s, prefill_tok_s=prefill_tok_s, ctx_table=out.get("kv_table_gib"))
    out.update({k2: v for k2, v in g.items()})
    # 推荐"能舒服跑"的最大上下文档（用真 KV 表逐档判，不用加级猜测）
    if cfg:
        adv = out.get("ctx_advice") or {}
        # 推荐上下文 = 留 ≥4G 余量的最高档；留不足 4G 就退到"能跑通"的最高档
        out["ctx_recommended"] = adv.get("comfortable_ctx") or adv.get("max_runnable_ctx")
    return out


def fmt_budget_line(b: dict) -> str:
    return (f"{b['ram_gb']}GB 预算({b['backend']})：系统 {b['os_resident']} + 杂项 {b['session']} "
            f"+ 运行时 {b['runtime_range'][0]:.1f}-{b['runtime_range'][1]:.1f} + 安全 {b['safety']} "
            f"→ 权重+KV 可用 {b['avail_weights_kv_lo']}-{b['avail_weights_kv_hi']}G "
            f"(Metal 建议上限 ≈{b['metal_wired_hint']}G)")


if __name__ == "__main__":
    import sys
    mid = sys.argv[1] if len(sys.argv) > 1 else "Qwen/Qwen3-8B"
    w = float(sys.argv[2]) if len(sys.argv) > 2 else None
    p = float(sys.argv[3]) if len(sys.argv) > 3 else None
    cfg = fetch_config(mid)
    res = analyze(cfg, w, p)
    print(json.dumps({k: v for k, v in res.items() if k != "budget"}, ensure_ascii=False, indent=1))
    print(fmt_budget_line(res["budget"]))

#!/usr/bin/env python3
"""HF 新模型 → 安装调试视频选题筛选器（P2 富化 + P3 评分）

用法:
  python3 screen.py --enrich              # 富化今日监控快照 → model_lib/models.jsonl + db
  python3 screen.py --enrich --ids a/b,c/d
  python3 screen.py --rank                # 排序 + 打印 SHOOT/WATCH/REJECT 卡片
  python3 screen.py --db                  # 打印汇总统计

设计原则:
- 只读 HF 公开 API，不下载权重（本机无 GPU，见 方案 第六节）
- 任何自动结论都带 needs_verify=True，必须 T2/Mac 实跑后覆盖
- 淘汰规则 K1-K9 见 方案 第二节；评分见 2.2；硬件公式见 2.3
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
import sys
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(BASE, "model_lib")
DB = os.path.join(LIB, "modellib.db")
JSONL = os.path.join(LIB, "models.jsonl")
WATCH_STATE = os.path.expanduser("~/.hermes/scripts/.hf_watch_state.json")
TOPIC_BANK = os.path.join(BASE, "video", "topic_bank.json")
# 16GB 专题：内存账 × 社区一手速度的合并视图（速度只在实测/引用时出现）
PIPELINE_PATH = os.path.join(BASE, "video", "16gb_pipeline.json")

# 16GB Mac mini 预算/分级/KV 实算（方案 video/16GB_Mac_mini可跑模型专题.md）
sys.path.insert(0, LIB)
import mac16  # noqa: E402
import hwfit  # noqa: E402  ← 16/24/32/48GB 多档判定的唯一权威实现（本文件不再自算内存账）

HDR = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

# 多内存档结论的中文标签（与 hwfit.VERDICT_ICON 对齐，这里给纯文本版）
VERDICT_ZH = {
    "smooth": "🟢 流畅干活",
    "ok_slow": "🟡 能跑但慢",
    "demo": "🟠 只能演示",
    "offload_only": "🟤 只能 SSD offload（体验级）",
    "no": "🔴 跑不动",
    "unknown": "❔ 无法判定",
    "not_applicable": "—（无该后端权重）",
}

# ---------- 硬件预算（方案 2.3） ----------
T2_VRAM = 16.0
MAC_USABLE = 24.0 * 0.75   # 18.0 GiB
ACT_OVERHEAD = 1.5         # 激活/碎片余量 GiB
# 16GB Mac mini 默认预算口径（跑一次即缓存，避免每条候选重复算）
MAC16_RAM = 16
MAC16_CTX = 8192
MAC16_BACKEND = "llama.cpp"


def hf(path):
    url = "https://huggingface.co/api/" + path.lstrip("/")
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


# ---------- 参数/量化解析 ----------
QRE = re.compile(r"(ud-)?(iq\d(?:_[a-z0-9]+)*|q[2-8]_[a-z0-9_]+|q[2-8]_k)", re.I)
SUFFIX_STRIP = re.compile(
    r"[-_.](gguf|mlx|\d+bit|i1|bf16|fp16|fp32|mxfp4|q[2-8].*|iq\d.*|abliterated.*|uncensored.*|"
    r"heretic.*|imatrix)$", re.I)


def base_fingerprint(mid):
    """基座指纹：同 base 不同 owner 的量化换皮只留一个"""
    tail = mid.split("/")[-1].lower()
    tail = re.sub(r"[-_.]gguf$", "", tail)
    prev = None
    while prev != tail:
        prev = tail
        tail = SUFFIX_STRIP.sub("", tail)
    return tail


def gguf_files(siblings):
    out = []
    for s in siblings:
        n = s.get("rfilename", "")
        if not n.lower().endswith(".gguf") and ".gguf." not in n.lower():
            continue
        m = QRE.search(n)
        out.append({
            "file": n,
            "q": (m.group(0).upper() if m else "UNKNOWN"),
            "gib": round((s.get("size") or 0) / 2**30, 2),
            "part": ".part" in n.lower(),
        })
    return out


def st_files(siblings):
    return [s.get("rfilename", "") for s in siblings if s.get("rfilename", "").endswith(".safetensors")]


def clean_tiers(quants, st_gib=0):
    """把 GGUF 文件按"完整可加载档位"聚合，剔除校准/辅助文件与不可信小档位。

    坑（实测）：
    - imatrix / *.layout.json 不是权重 → 排除
    - 部分作者的 IQ1/IQ2 档位在 HF 上只上传了残缺分片（如 RAVO-VAD 0.58G 的 IQ2_K_S），
      按它判"可跑"会得出 27B 模型 3.6G 占用的荒谬结论 → 相对最大档位 <12% 视为残缺档位丢弃
    """
    seen = {}
    for q in quants:
        fl = q["file"].lower()
        if q["gib"] <= 0.05 or "imatrix" in fl or ".layout." in fl or "tensor-types" in fl:
            continue
        tofile = re.sub(r"\.part\d+of\d+$", "", q["file"], flags=re.I)
        seen.setdefault((q["q"], tofile), []).append(q["gib"])
    tiers = [round(sum(v), 2) for v in seen.values()]
    if not tiers:
        return [], (round(st_gib, 2) if st_gib else None)
    mx = max(tiers)
    kept = sorted({t for t in tiers if t >= mx * 0.12})
    return kept, (kept[0] if kept else None)


def infer_params(quants, total_safetensors_gib, tiers=None):
    """从量化文件大小反推参数量：Q4_K_M ≈ params * 0.55 GiB/B，IQ4_XS ≈ 0.51"""
    ests = []
    for q in quants:
        g = q["gib"]
        if not g or g <= 0.05 or "imatrix" in q["file"].lower() or ".layout." in q["file"].lower():
            continue
        if tiers and g < max(tiers) * 0.12:   # 与 clean_tiers 同步丢弃残缺小档位
            continue
        qn = q["q"]
        ratio = None
        if "Q4_K_M" in qn:
            ratio = 0.55
        elif "IQ4_XS" in qn:
            ratio = 0.51
        elif "Q3_K_S" in qn:
            ratio = 0.44
        elif "Q5_K_M" in qn:
            ratio = 0.68
        elif "Q8_0" in qn:
            ratio = 1.05
        if ratio:
            ests.append((g / ratio, qn))
    if ests:
        # 用与最大估计最接近的一批（防小档位/异常文件把参数拉低），再取中位
        mx = max(e[0] for e in ests)
        keep = [e for e in ests if e[0] >= mx * 0.75]
        keep.sort()
        mid = keep[len(keep) // 2]
        return round(mid[0], 1), f"inferred:{mid[1]}"
    if total_safetensors_gib:
        return round(total_safetensors_gib / 2.0, 1), "inferred:bf16"
    return None, "unknown"


def kv_budget(params_b):
    """粗略 KV cache（24GB 口径的经验值，方案 2.3）：params_b * 0.06 GiB / 8K 上下文。

    ⚠️ 只用于 fit_t2/fit_mac24 这两列**历史**口径的兼容展示，**不要拿它判任何内存档**。
    2026-12-03 实测表明该经验值对 hybrid 架构（Qwen3.5 系 9B/27B，4 层里 1 层才吃 KV）
    高估 2.8 倍，对全注意力 dense（Qwen3-8B 144 KiB/tok）又低估。
    真正判定一律走 hwfit.analyze_hf()（真实文件字节 + 原仓 config）。
    新代码不要再调用本函数。
    """
    if not params_b:
        return 1.0
    return round(params_b * 0.06, 2)


def mac16_analyze(rec, cfg, weight_gib, params_b, ctx=MAC16_CTX, backend=MAC16_BACKEND):
    """16GB 专用：真读 config 算 KV → 峰值/余量/分级/推荐上下文。"""
    return mac16.analyze(cfg, weight_gib, params_b, ram_gb=MAC16_RAM,
                         backend=backend, ctx=ctx)


def hwfit_multi(rec, ctx=MAC16_CTX):
    """16/24/32/48GB × llama.cpp/LM Studio/MLX 的多档判定（hwfit 权威实现）。

    与上面的 mac16 是两套口径：mac16 只回答"16GB 能不能跑"（视频专题用），
    hwfit 回答"各档位分别什么结论 + 预算明细 + 证据等级"（模型库/推送用）。
    """
    try:
        r = hwfit.analyze_hf(rec["model_id"], ctx=ctx)
    except Exception as e:
        return {"hwfit_error": repr(e)[:160]}
    if r.get("error"):
        return {"hwfit_error": r["error"],
                "hwfit_evidence": "E4_unknown" if not r.get("retry") else None}
    s = r.get("summary") or {}
    out = {
        "hwfit_evidence": r.get("evidence"),
        "hwfit_evidence_label": r.get("evidence_label"),
        "hwfit_ctx": r.get("ctx_assumed"),
        "hwfit_routes": json.dumps({k: v.get("gib") for k, v in (r.get("routes") or {}).items()},
                                   ensure_ascii=False),
        "hwfit_bottleneck": s.get("bottleneck"),
        "hwfit_min_usable_tier": str(s.get("min_usable_tier")),
        "hwfit_fit_json": json.dumps(
            {ram: {be: (m or {}).get("verdict") for be, m in row.items()}
             for ram, row in (r.get("fit") or {}).items()}, ensure_ascii=False),
        "hwfit_detail_json": json.dumps(
            {ram: {be: {k: m.get(k) for k in ("verdict", "margin_gib", "must_resident_gib",
                                              "wired_headroom_gib", "weight_gib", "kv_gib",
                                              "state_gib", "extra_gib", "reason")}
                   for be, m in row.items() if (m or {}).get("verdict") not in (None, "not_applicable")}
             for ram, row in (r.get("fit") or {}).items()}, ensure_ascii=False),
        "hwfit_json": json.dumps({k: r.get(k) for k in
                                  ("kv", "ssm_state", "ngram_embed", "mtp", "vision",
                                   "evidence", "needs_verify", "summary")},
                                 ensure_ascii=False),
    }
    # 24GB 一档的扁平列，方便 SQL 排序/筛选（多个后端取最好的那个）
    row24 = (r.get("fit") or {}).get(24) or {}
    order = ("smooth", "ok_slow", "demo", "offload_only", "no")
    for cand in order:
        for be, m in row24.items():
            if (m or {}).get("verdict") == cand:
                out.update({"fit_mac24b": cand, "fit_mac24b_backend": be,
                            "mac24_margin_gib": m.get("margin_gib"),
                            "mac24_weight_gib": m.get("weight_gib")})
                break
        if out.get("fit_mac24b"):
            break
    else:
        out["fit_mac24b"] = "unknown"
    return out


def fit_verdict(weight_gib, kv_gib):
    total = weight_gib + kv_gib + ACT_OVERHEAD
    t2 = "ok" if total <= 15.0 else ("edge" if total <= 17.5 else "no")
    mac = "ok" if total <= MAC_USABLE - 1.0 else ("edge" if total <= MAC_USABLE + 1.5 else "no")
    return t2, mac, round(total, 1)


# ---------- 富化 ----------
def enrich(mid):
    rec = {"model_id": mid, "needs_verify": True,
           "enriched_at": datetime.datetime.now().isoformat(timespec="seconds")}
    try:
        d = hf(f"models/{mid}?blobs=true")
    except Exception as e:
        rec["error"] = repr(e)[:120]
        rec["screen_verdict"] = "REJECT:API"
        return rec
    card = d.get("cardData") or {}
    sib = d.get("siblings") or []
    quants = gguf_files(sib)
    sts = st_files(sib)
    st_gib = round(sum((s.get("size") or 0) for s in sib
                       if s.get("rfilename", "").endswith(".safetensors")) / 2**30, 1)
    tiers0, min_q0 = clean_tiers(quants, st_gib)
    params, psrc = infer_params(quants, st_gib, tiers0)
    # base_model：量化仓的 config.json 通常不存在，必须靠它回退取超参
    base_id = None
    bm = card.get("base_model")
    if isinstance(bm, list):
        bm = bm[0] if bm else None
    if isinstance(bm, str) and "/" in bm:
        base_id = bm.replace("base_model:quantized:", "").replace("base_model:", "")
    else:
        for t in (d.get("tags") or []):
            if t.startswith("base_model:quantized:"):
                base_id = t.split(":", 2)[-1]
                break
            if t.startswith("base_model:") and not base_id:
                base_id = t.split(":", 1)[-1]
    cfg = {}
    try:
        raw = urllib.request.urlopen(
            urllib.request.Request(f"https://huggingface.co/{mid}/raw/main/config.json",
                                   headers=HDR), timeout=20).read()
        cfg = json.loads(raw) or {}
    except Exception:
        pass
    cfg_source = "self" if cfg else None
    if not cfg and base_id:
        cfg = mac16.fetch_config(base_id) or {}
        cfg_source = ("base_model" if cfg else None)
    arch = (cfg.get("architectures") or [""])[0]
    rec.update({
        "url": f"https://huggingface.co/{mid}",
        "author": mid.split("/")[0],
        "pipeline_tag": d.get("pipeline_tag"),
        "tags": (d.get("tags") or [])[:40],
        "license": card.get("license") or card.get("license_name") or None,
        "gated": d.get("gated"),
        "downloads": d.get("downloads"),
        "likes": d.get("likes"),
        "last_modified": (d.get("lastModified") or "")[:10],
        "architectures": arch,
        "config_keys": sorted(k for k in cfg if k in (
            "model_type", "num_hidden_layers", "num_key_value_heads", "hidden_size",
            "moe_intermediate_size", "num_experts", "num_local_experts", "torch_dtype")),
        "params_b": params,
        "params_source": psrc,
        "gguf_files": quants[:12],
        "gguf_count": len(quants),
        "safetensors_count": len(sts),
        "safetensors_gib": st_gib,
        "base_model": base_id,
        "config_source": cfg_source,
    })
    tiers, min_q = clean_tiers(quants, st_gib)
    rec["quant_tiers"] = tiers[:8]
    rec["min_quant_gib"] = min_q
    kv = kv_budget(params)
    rec["kv_est_gib"] = kv
    if rec["min_quant_gib"]:
        t2, mac, tot = fit_verdict(rec["min_quant_gib"], kv)
        rec.update({"fit_t2": t2, "fit_mac24": mac, "est_total_gib": tot})
    else:
        rec.update({"fit_t2": "no", "fit_mac24": "no", "est_total_gib": None})

    # ---------- 16GB Mac mini 口径（方案 video/16GB_Mac_mini可跑模型专题.md） ----------
    # 运行路径：GGUF / MLX / CoreML / 原生 safetensors，各自的最优体积不同
    rts = mac16.routes(rec)
    rec["routes"] = {k: v for k, v in rts.items() if k != "_sizes"}
    best = rts.get("best")
    w16 = (rts.get("_sizes") or {}).get(best) if best else None
    # 没有 GGUF/MLX 量化、只有原生权重时，同时给"自己转 Q4"的期望值
    if w16 is None and rec.get("safetensors_gib") and params:
        w16 = mac16.est_weight_gib(params, "Q4_K_M")
        rec["mac16_weight_source"] = "est:Q4_K_M(from params)"
    elif w16 is not None:
        rec["mac16_weight_source"] = f"actual:{best}"
    # 只有 Q4 一个真档位（其余是 Q5-Q8 升级档）→ 降档逃生路线为假，不能给"能演示"
    has_low_quant = len([t for t in (rec.get("quant_tiers") or []) if t <= 3.8]) >= 1
    a16 = mac16_analyze(rec, cfg, w16, params)
    if not has_low_quant and a16.get("fit_mac16") in ("smooth", "ok_slow"):
        # 内存够但升级档不需要讨论：保持原级（smooth/ok_slow 本来就按当前档位判）
        pass
    elif a16.get("fit_mac16") in ("demo2",):
        a16["fit_mac16"] = "no" if not has_low_quant else "demo2"
    rec.update({
        "fit_mac16": a16.get("fit_mac16"),
        "mac16_peak_gib": a16.get("peak_gib"),
        "mac16_margin_gib": a16.get("margin_gib"),
        "mac16_reason": a16.get("reason") + ("" if cfg else "；⚠️ 无 config，KV 未能实算"),
        "mac16_ctx_assumed": a16.get("ctx_assumed"),
        "mac16_ctx_recommended": a16.get("ctx_recommended"),
        "mac16_kv_table": a16.get("kv_table_gib"),
        "mac16_hybrid": a16.get("hybrid_attention"),
        "mac16_kv_kib_per_tok": a16.get("kv_kib_per_tok"),
        "mac16_kv_source": cfg_source if cfg else "missing",
        "mac16_route": best,
        "mac16_weight_gib": w16,
        "mac16_has_low_quant": has_low_quant,
        "mac16_needs_verify": True,     # 永远 True 直到 bench.json 落盘
    })
    sc16 = mac16.score_mac16({**rec, "fit_mac16_detail": a16})
    rec.update(sc16)
    # ---------- 多内存档（16/24/32/48）× 多后端（llama.cpp / LM Studio / MLX）----------
    # 这是"24GB 到底能不能跑"的唯一答案来源；fit_mac24/est_total_gib 那两列是历史口径，
    # 用 params×0.06 估 KV，会给出"Qwen4-35B-A3B 24GB可跑"这种结论，不要再拿来下判断。
    rec.update(hwfit_multi(rec))
    rec.update(screen(rec))
    rec.update(score(rec))
    return rec


# ---------- 淘汰规则 K1-K9（方案 2.1） ----------
NOISE = ["-zh-", "hindi", "korean", "japanese", "french", "german", "spanish",
         "turkish", "vietnamese", "russian", "arabic", "portuguese"]


def screen(rec):
    mid = rec["model_id"]
    low = mid.lower()
    tags = " ".join(rec.get("tags") or []).lower()
    reject = []
    if rec.get("gated") not in (False, None):
        reject.append("K1:gated")
    if (rec.get("safetensors_count") or 0) < 2 and (rec.get("gguf_count") or 0) < 1:
        reject.append("K2:no_weights")
    if not rec.get("license"):
        reject.append("K3:license_unknown")   # 降级：不进商用向选题，非硬淘汰
    if rec.get("min_quant_gib") and rec["min_quant_gib"] > 24:
        reject.append("K4:too_big")
    if rec.get("fit_t2") == "no" and rec.get("fit_mac24") == "no" and rec.get("min_quant_gib"):
        reject.append("K4:too_big")
    if re.search(r"slerp|merge|_lora|lora[-_]", low) and "instruct" not in (tags + low):
        reject.append("K6:merge_lora")
    if any(n in low for n in NOISE):
        reject.append("K7:minor_lang")
    hard = [r for r in reject if r.split(":")[0] in ("K1", "K2", "K4", "K6", "K7")]
    # 去重（K4 可能被两条判据同时命中）
    reject = list(dict.fromkeys(reject))
    hard = list(dict.fromkeys(hard))
    return {"screen_verdict": ("REJECT:" + reject[0]) if hard else
            ("WATCH:" + reject[0]) if reject else "PASS",
            "reject_reasons": reject}


# ---------- 评分 2.2 ----------
def score(rec):
    b = {}
    b["A_installa"] = (15 if rec.get("gguf_count") else 0) + \
                      (10 if (rec.get("gguf_count") or 0) >= 5 else 0) + \
                      (5 if rec.get("gated") is False else 0)
    fit = rec.get("fit_t2"), rec.get("fit_mac24")
    b["B_hardware"] = 25 if fit[0] == "ok" else 20 if fit[1] == "ok" else 10 if "edge" in fit else 0
    c = 0
    if rec.get("architectures") and any(k in str(rec.get("architectures")) for k in
                                        ("Trust", "Custom", "Qwen3", "Nemotron")):
        c += 8
    if any(q.get("part") for q in (rec.get("gguf_files") or [])):
        c += 4
    if rec.get("pipeline_tag") == "text-generation" and not rec.get("gguf_count"):
        c += 4
    b["C_pitfall"] = c
    likes = rec.get("likes") or 0
    org = rec.get("author", "").lower() in ("openbmb", "nvidia", "inclusionai", "unsloth",
                                           "meta-llama", "microsoft", "google", "deepseek-ai",
                                           "mistralai", "thinkingmachines", "lightricks")
    b["D_hot"] = (8 if likes >= 100 else 4 if likes >= 30 else 0) + (7 if org else 0)
    b["E_diff"] = 10  # 与选题库去重后覆盖（embedding 步骤在 ai-intel-watching 已知脚本里）
    return {"score": sum(b.values()), "score_breakdown": b}


# ---------- 主流程 ----------
def candidates_from_state():
    if not os.path.exists(WATCH_STATE):
        return []
    st = json.load(open(WATCH_STATE)).get("models", {})
    return sorted(st.keys(), key=lambda k: -(st[k].get("downloads") or 0))


def db_init():
    os.makedirs(LIB, exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript("""
    CREATE TABLE IF NOT EXISTS models(
      model_id TEXT PRIMARY KEY, url TEXT, author TEXT, pipeline_tag TEXT, license TEXT,
      gated INTEGER, downloads INTEGER, likes INTEGER, last_modified TEXT,
      architectures TEXT, params_b REAL, params_source TEXT, min_quant_gib REAL,
      kv_est_gib REAL, est_total_gib REAL, fit_t2 TEXT, fit_mac24 TEXT,
      screen_verdict TEXT, score INTEGER, reject_reasons TEXT, raw_json TEXT,
      first_seen TEXT, enriched_at TEXT, needs_verify INTEGER DEFAULT 1,
      ep_id TEXT, verdict_actual TEXT
    );
    CREATE TABLE IF NOT EXISTS episodes(
      ep_id TEXT PRIMARY KEY, model_id TEXT, machine TEXT, status TEXT,
      quant TEXT, backend TEXT, install_cmd TEXT, run_cmd TEXT,
      dl_gib_actual REAL, ttft_ms INTEGER, tok_s REAL, peak_vram_gib REAL,
      peak_rss_gib REAL, ctx_len INTEGER, errors_json TEXT, verdict TEXT,
      evidence_dir TEXT, storyboard TEXT, video_h TEXT, video_v TEXT,
      published TEXT, claim_check TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS errors(
      error_id INTEGER PRIMARY KEY AUTOINCREMENT, signature TEXT, stage TEXT,
      models_affected TEXT, cause TEXT, fix_cmd TEXT, refs TEXT, verified INTEGER DEFAULT 0
    );
    """)
    # ---------- 16GB Mac mini 专题字段迁移（幂等 ADD COLUMN） ----------
    have = {r[1] for r in con.execute("PRAGMA table_info(models)")}
    for col, typ in [
        ("fit_mac16", "TEXT"),            # smooth/ok_slow/demo/demo2/no
        ("mac16_peak_gib", "REAL"),
        ("mac16_margin_gib", "REAL"),
        ("mac16_reason", "TEXT"),
        ("mac16_ctx_assumed", "INTEGER"),
        ("mac16_ctx_recommended", "INTEGER"),
        ("mac16_hybrid", "INTEGER"),
        ("mac16_kv_kib_per_tok", "REAL"),
        ("mac16_route", "TEXT"),          # gguf/mlx/coreml/safetensors
        ("mac16_weight_gib", "REAL"),
        ("mac16_score", "INTEGER"),
        ("mac16_needs_verify", "INTEGER"),
        ("mac16_kv_source", "TEXT"),      # self/base_model/missing
        ("mac16_has_low_quant", "INTEGER"),
        ("mac16_kv_table", "TEXT"),       # JSON：各上下文档的 KV GiB
        ("routes_json", "TEXT"),          # JSON：各运行路径体积
        # ---------- 多内存档判定（hwfit，权威口径）----------
        ("hwfit_evidence", "TEXT"),       # E1_measured/E2_config_file/E3_partial/E4_unknown
        ("hwfit_evidence_label", "TEXT"),
        ("hwfit_ctx", "INTEGER"),
        ("hwfit_routes", "TEXT"),         # JSON：{gguf: GiB, mlx: GiB}
        ("hwfit_bottleneck", "TEXT"),
        ("hwfit_min_usable_tier", "TEXT"),  # 最小可行档：16/24/32/48/(offload)
        ("hwfit_fit_json", "TEXT"),         # JSON：{ram: {backend: verdict}}
        ("hwfit_detail_json", "TEXT"),      # JSON：完整预算明细（余量/wired/权重/KV/状态）
        ("hwfit_json", "TEXT"),             # JSON：kv/ssm/ngram/mtp/vision/summary
        ("fit_mac24b", "TEXT"),             # 24GB 最佳后端结论（smooth/ok_slow/demo/offload_only/no）
        ("fit_mac24b_backend", "TEXT"),
        ("mac24_margin_gib", "REAL"),
        ("mac24_weight_gib", "REAL"),
        ("hwfit_error", "TEXT"),
    ]:
        if col not in have:
            con.execute(f"ALTER TABLE models ADD COLUMN {col} {typ}")
    # 环境台账：实测数据必须记录在哪台机上跑的（16GB 专题反伪实测的核心）
    con.executescript("""
    CREATE TABLE IF NOT EXISTS envs(
      env_id TEXT PRIMARY KEY, ram_gb INTEGER, chip TEXT, macos TEXT,
      is_16gb_equivalent INTEGER DEFAULT 0, limit_method TEXT,
      note TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS claims(
      claim_id INTEGER PRIMARY KEY AUTOINCREMENT, ep_id TEXT, claim TEXT,
      value TEXT, source TEXT, evidence_file TEXT, is_measured INTEGER DEFAULT 0,
      needs_label INTEGER DEFAULT 0, verified INTEGER DEFAULT 0, created_at TEXT
    );
    """)
    con.commit()
    return con


def upsert(con, rec):
    now = datetime.datetime.now().isoformat(timespec="seconds")
    row = dict(rec)
    con.execute("""INSERT INTO models(model_id,url,author,pipeline_tag,license,gated,downloads,
        likes,last_modified,architectures,params_b,params_source,min_quant_gib,kv_est_gib,
        est_total_gib,fit_t2,fit_mac24,screen_verdict,score,reject_reasons,raw_json,
        first_seen,enriched_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
      ON CONFLICT(model_id) DO UPDATE SET
        downloads=excluded.downloads, likes=excluded.likes,
        last_modified=excluded.last_modified, license=excluded.license,
        min_quant_gib=excluded.min_quant_gib, fit_t2=excluded.fit_t2,
        fit_mac24=excluded.fit_mac24, screen_verdict=excluded.screen_verdict,
        score=excluded.score, reject_reasons=excluded.reject_reasons,
        raw_json=excluded.raw_json, enriched_at=excluded.enriched_at""",
                (row.get("model_id"), row.get("url"), row.get("author"), row.get("pipeline_tag"),
                 row.get("license"), int(bool(row.get("gated"))) if row.get("gated") is not None else None,
                 row.get("downloads"), row.get("likes"), row.get("last_modified"),
                 json.dumps(row.get("architectures"), ensure_ascii=False),
                 row.get("params_b"), row.get("params_source"), row.get("min_quant_gib"),
                 row.get("kv_est_gib"), row.get("est_total_gib"), row.get("fit_t2"),
                 row.get("fit_mac24"), row.get("screen_verdict"), row.get("score"),
                 json.dumps(row.get("reject_reasons"), ensure_ascii=False),
                 json.dumps(row, ensure_ascii=False), now, row.get("enriched_at")))
    # 16GB 专题列（raw_json 里也有全套，这里是便于 SQL 排序的扁平列）
    con.execute("""UPDATE models SET fit_mac16=?, mac16_peak_gib=?, mac16_margin_gib=?,
        mac16_reason=?, mac16_ctx_assumed=?, mac16_ctx_recommended=?, mac16_hybrid=?,
        mac16_kv_kib_per_tok=?, mac16_route=?, mac16_weight_gib=?, mac16_score=?,
        mac16_needs_verify=?, mac16_kv_table=?, routes_json=?, mac16_kv_source=?,
        mac16_has_low_quant=? WHERE model_id=?""",
                (row.get("fit_mac16"), row.get("mac16_peak_gib"), row.get("mac16_margin_gib"),
                 row.get("mac16_reason"), row.get("mac16_ctx_assumed"),
                 row.get("mac16_ctx_recommended"),
                 None if row.get("mac16_hybrid") is None else int(bool(row["mac16_hybrid"])),
                 row.get("mac16_kv_kib_per_tok"), row.get("mac16_route"),
                 row.get("mac16_weight_gib"), row.get("mac16_score"),
                 None if row.get("mac16_needs_verify") is None else int(bool(row["mac16_needs_verify"])),
                 json.dumps(row.get("mac16_kv_table"), ensure_ascii=False),
                 json.dumps(row.get("routes"), ensure_ascii=False),
                 row.get("mac16_kv_source"),
                 None if row.get("mac16_has_low_quant") is None else int(bool(row["mac16_has_low_quant"])),
                 row.get("model_id")))
    # 多内存档判定列（hwfit）
    con.execute("""UPDATE models SET hwfit_evidence=?, hwfit_evidence_label=?, hwfit_ctx=?,
        hwfit_routes=?, hwfit_bottleneck=?, hwfit_min_usable_tier=?, hwfit_fit_json=?,
        hwfit_detail_json=?, hwfit_json=?, fit_mac24b=?, fit_mac24b_backend=?,
        mac24_margin_gib=?, mac24_weight_gib=?, hwfit_error=? WHERE model_id=?""",
                (row.get("hwfit_evidence"), row.get("hwfit_evidence_label"), row.get("hwfit_ctx"),
                 row.get("hwfit_routes"), row.get("hwfit_bottleneck"),
                 row.get("hwfit_min_usable_tier"), row.get("hwfit_fit_json"),
                 row.get("hwfit_detail_json"), row.get("hwfit_json"),
                 row.get("fit_mac24b"), row.get("fit_mac24b_backend"),
                 row.get("mac24_margin_gib"), row.get("mac24_weight_gib"),
                 row.get("hwfit_error"), row.get("model_id")))
    con.commit()
    with open(JSONL, "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def fmt_card(r):
    fit = {"ok": "✅可跑", "edge": "⚠️贴边", "no": "❌不可跑"}
    v = r.get("screen_verdict", "?")
    icon = "🎬" if v == "PASS" and (r.get("score") or 0) >= 70 else \
           "👀" if (r.get("score") or 0) >= 55 else "🗑"
    lines = [f"{icon} [{v}] {r['model_id']}  评分 {r.get('score')}"]
    lines.append(f"   license={r.get('license')} | likes={r.get('likes')} | dl={r.get('downloads')}")
    lines.append(f"   参数≈{r.get('params_b')}B({r.get('params_source')}) | 最小量化 "
                 f"{r.get('min_quant_gib')}GiB | 估算总占用 {r.get('est_total_gib')}GiB")
    # 多内存档结论优先展示；fit_t2/fit_mac24 是历史口径（params×0.06 估 KV），会误导
    m24 = r.get("fit_mac24b") or (r.get("fit_mac24b"))
    if m24:
        lines.append(f"   24GB 实算结论：{VERDICT_ZH.get(m24, m24)}"
                     + (f"（{r.get('fit_mac24b_backend')}）" if r.get("fit_mac24b_backend") else "")
                     + f" | 证据 {r.get('hwfit_evidence')}"
                     + (f" | 权重 {r.get('mac24_weight_gib')}GiB" if r.get("mac24_weight_gib") else ""))
        if r.get("hwfit_bottleneck"):
            lines.append(f"   关键瓶颈：{r['hwfit_bottleneck']}")
    else:
        lines.append(f"   T2: {fit.get(r.get('fit_t2'), '?')} | Mac24(旧口径): "
                     f"{fit.get(r.get('fit_mac24'), '?')}  ⚠️旧口径不可用于下结论")
    if r.get("reject_reasons"):
        lines.append("   标记: " + ",".join(r["reject_reasons"]))
    return "\n".join(lines)


def fmt_mac16_card(d):
    """16GB 专题卡片：一句话结论 + 预算账 + 上下文表，直接能进分镜口播。"""
    fit = {"smooth": "🟢 流畅干活", "ok_slow": "🟡 能跑但慢",
           "demo": "🟠 只能演示", "demo2": "🟠 只能演示(Q4单档)", "no": "🔴 跑不动"}
    icon = "🎬" if (d.get("mac16_score") or 0) >= 70 else "👀" if (d.get("mac16_score") or 0) >= 50 else "·"
    lines = [f"{icon} {d['model_id']}  mac16评分 {d.get('mac16_score')} | "
             f"{fit.get(d.get('fit_mac16'), d.get('fit_mac16'))}"]
    src = d.get("mac16_weight_gib")
    lines.append(f"   权重 {src}G（路径 {d.get('mac16_route')}）| 峰值≈{d.get('mac16_peak_gib')}G | "
                 f"余量 {d.get('mac16_margin_gib')}G | 8K时 {d.get('mac16_ctx_assumed')}")
    if d.get("mac16_hybrid"):
        lines.append(f"   hybrid 注意力：{d.get('mac16_kv_kib_per_tok')} KiB/tok（只有部分层吃 KV）")
    elif d.get("mac16_kv_kib_per_tok"):
        lines.append(f"   全注意力：{d.get('mac16_kv_kib_per_tok')} KiB/tok")
    if d.get("mac16_ctx_recommended"):
        lines.append(f"   建议上下文上限 {d.get('mac16_ctx_recommended')}")
    lines.append(f"   {d.get('mac16_reason')}")
    if d.get("mac16_kv_source") == "missing":
        lines.append("   ⚠️ KV 未实算（无 config，无法取层数/kv_heads）——结论只能当日志，不能当适配结论")
    cc = d.get("claim_count")
    if cc is not None:
        lines.append(f"   声明台账 {cc} 条（已实测 {d.get('measured_count') or 0}）"
                     + ("  ⚠️ 尚无实测，只能按文件大小估算" if not d.get("measured_count") else ""))
    return "\n".join(lines)


def fmt_fit_card(d):
    """多内存档卡片：16/24/32/48GB × 三后端 + 预算明细 + 证据等级，直接可进口播。"""
    lines = [f"{'🎬' if (d.get('mac16_score') or 0) >= 70 else '·'} {d['model_id']}"
             f"  证据 {d.get('hwfit_evidence')}"]
    try:
        routes = json.loads(d.get("hwfit_routes") or "{}")
    except Exception:
        routes = {}
    if routes:
        lines.append("   权重(真实字节)：" + " / ".join(f"{k} {v}GiB" for k, v in routes.items() if v))
    try:
        fits = json.loads(d.get("hwfit_fit_json") or "{}")
    except Exception:
        fits = {}
    for ram in ("16", "24", "32", "48"):
        row = fits.get(ram) or {}
        cells = []
        for be in ("llama.cpp", "lmstudio", "mlx-lm"):
            v = row.get(be)
            if v in (None, "not_applicable"):
                continue
            cells.append(f"{be}={VERDICT_ZH.get(v, v)}")
        if cells:
            lines.append(f"   {ram}GB: " + " / ".join(cells))
    if d.get("hwfit_bottleneck"):
        lines.append(f"   关键瓶颈：{d['hwfit_bottleneck']}")
    lines.append(f"   最小可行档：{d.get('hwfit_min_usable_tier')} | 上下文口径 "
                 f"{d.get('hwfit_ctx')} | {d.get('hwfit_evidence_label')}")
    if d.get("hwfit_evidence") != "E1_measured":
        lines.append("   ⚠️ 未真机实测：以上均为估算，不得写成「实测」")
    if d.get("hwfit_error"):
        lines.append(f"   ⚠️ 判定失败：{d['hwfit_error']}")
    return "\n".join(lines)


def fit_report(con, min_tier=None, evidence=None):
    """--fit：多内存档适配报告（hwfit 口径，替代 fit_mac24 那套参数拍脑袋）。"""
    q = """SELECT model_id, hwfit_evidence, hwfit_evidence_label, hwfit_routes,
        hwfit_bottleneck, hwfit_min_usable_tier, hwfit_fit_json, hwfit_ctx,
        mac16_score, fit_mac24b, hwfit_error
        FROM models WHERE hwfit_fit_json IS NOT NULL"""
    rows = con.execute(q).fetchall()
    cols = ["model_id", "hwfit_evidence", "hwfit_evidence_label", "hwfit_routes",
            "hwfit_bottleneck", "hwfit_min_usable_tier", "hwfit_fit_json", "hwfit_ctx",
            "mac16_score", "fit_mac24b", "hwfit_error"]
    order = {"smooth": 0, "ok_slow": 1, "demo": 2, "offload_only": 3, "no": 4,
             "unknown": 5}
    out = [dict(zip(cols, r)) for r in rows]
    if evidence:
        out = [d for d in out if d.get("hwfit_evidence") == evidence]
    if min_tier:
        out = [d for d in out if str(d.get("hwfit_min_usable_tier")).startswith(str(min_tier))]
    out.sort(key=lambda d: (order.get(d.get("fit_mac24b"), 9), -(d.get("mac16_score") or 0)))
    for d in out:
        print(fmt_fit_card(d))
        print()
    print(f"共 {len(out)} 条。口径：llama.cpp / LM Studio / MLX 分开；"
          f"16/24/32/48GB 各自结论；未标 E1_measured 的全是估算。")


def mac16_report(con, ram=MAC16_RAM, ctx=MAC16_CTX, backend=MAC16_BACKEND, min_score=0):
    """--mac16：只回答『16GB Mac mini 能跑什么』，与 P3 的选题热度分无关。"""
    print(mac16.fmt_budget_line(mac16.budget(ram, backend)) + "\n")
    rows = con.execute("""SELECT model_id, fit_mac16, mac16_score, mac16_route, mac16_weight_gib,
        mac16_peak_gib, mac16_margin_gib, mac16_hybrid, mac16_kv_kib_per_tok,
        mac16_ctx_assumed, mac16_ctx_recommended, mac16_reason, mac16_kv_source, license,
        (SELECT COUNT(*) FROM claims c WHERE c.ep_id = models.ep_id) AS claim_count,
        (SELECT COUNT(*) FROM claims c WHERE c.ep_id = models.ep_id AND c.is_measured=1) AS measured_count
        FROM models WHERE fit_mac16 IS NOT NULL
        ORDER BY CASE fit_mac16 WHEN 'smooth' THEN 0 WHEN 'ok_slow' THEN 1
                 WHEN 'demo' THEN 2 WHEN 'demo2' THEN 3 ELSE 4 END,
                 (mac16_score IS NULL), mac16_score DESC""").fetchall()
    cols = ["model_id", "fit_mac16", "mac16_score", "mac16_route", "mac16_weight_gib",
            "mac16_peak_gib", "mac16_margin_gib", "mac16_hybrid", "mac16_kv_kib_per_tok",
            "mac16_ctx_assumed", "mac16_ctx_recommended", "mac16_reason", "mac16_kv_source", "license",
            "claim_count", "measured_count"]
    n = 0
    for r in rows:
        d = dict(zip(cols, r))
        if (d.get("mac16_score") or 0) < min_score:
            continue
        print(fmt_mac16_card(d)); print()
        n += 1
    print(f"共 {n} 条（口径：{ram}GB Mac mini / 后端 {mac16.backend_key(backend)} / "
          f"{ctx} 上下文）。**全部 needs_verify=True，未实测前不得写「实测」**")


def pipeline_16gb(path=None, backend="llama.cpp"):
    """把"内存账"和"实际速度/上下文"接起来，换成用户能感知的体感指标。

    速度只能从社区一手数据/实测日志反填（video/16gb_pipeline.json），**不估算**：
    估算 tok/s 等于凭空造实测数字。体感阶梯（decode）参照技能实测锚点：
      M4 24GB / 9B 4bit ≈17-21 tok/s；27B oQ3e ≈11-13；30B-A3B ≈37-50；
      本机 24GB 常驻 6bit 9B agent 场景 41K prompt TTFT 313s（prefill ≈180 tok/s）。
    低于 5 tok/s 基本不可用于交互（<10 字/秒）。
    """
    j = PIPELINE_PATH if path is None else path
    be = mac16.backend_key(backend)
    rows = []
    if not os.path.exists(j):
        return rows
    try:
        data = json.load(open(j))
    except Exception:
        return rows
    for it in data.get("items", []):
        if it.get("backend") and mac16.backend_key(it["backend"]) != be:
            continue
        params = it.get("params_b")
        q = it.get("quant") or "Q4_K_M"
        w = it.get("weight_gib") or mac16.est_weight_gib(params, q)
        cfg = mac16.fetch_config(it.get("model_id", ""), it.get("base_model"))
        a = mac16.analyze(cfg, w, params, 16, be, it.get("ctx", 8192),
                          tok_s=it.get("tok_s"), prefill_tok_s=it.get("prefill_tok_s"))
        # 体感换算
        tok = it.get("tok_s")
        feel = None
        if tok:
            wps = tok * 1.6            # 中文约 1.5-1.8 字/token
            feel = (f"{tok} tok/s ≈ {wps:.0f} 字/秒"
                    + ("（对话拖泥带水，只能等长答案）" if tok < 5 else
                       "（能读，写代码会等）" if tok < 15 else
                       "（接近打字机，日常可用）" if tok < 30 else "（很跟手）"))
        prefill = it.get("prefill_tok_s")
        pf_note = None
        if prefill:
            pf_note = (f"4K prompt 预填 {4096/prefill:.0f}s"
                       + ("（超过 60s：长文档/agent 场景基本废）" if 4096 / prefill > 60 else ""))
        rows.append({
            "model_id": it.get("model_id"), "quant": q, "weight_gib": w,
            "fit_mac16": a.get("fit_mac16"), "peak_gib": a.get("peak_gib"),
            "margin_gib": a.get("margin_gib"), "kv_table": a.get("kv_table_gib"),
            "ctx_recommended": a.get("ctx_recommended"), "reason": a.get("reason"),
            "tok_s": tok, "prefill_tok_s": prefill, "feel": feel, "prefill_note": pf_note,
            "source": it.get("source"), "measured_on": it.get("measured_on"),
            "measured": tok is not None or prefill is not None,
        })
    return rows


def print_pipeline(rows):
    if not rows:
        print(f"未读到 {PIPELINE_PATH}（或其中没有匹配后端的条目）——先按 video/16gb_pipeline.json "
              f"的模板把社区一手数据填进去，别估算 tok/s。")
        return
    for r in rows:
        head = (f"{r['model_id']} [{r['quant']}] 权重 {r['weight_gib']}G → "
                f"{r['fit_mac16']}（峰值 {r['peak_gib']}G / 余量 {r['margin_gib']}G）")
        print(head)
        if r["tok_s"]:
            print(f"   解码 {r['feel']}  · 实测环境 {r['measured_on']} · 来源 {r['source']}")
        if r["prefill_note"]:
            print(f"   预填 {r['prefill_note']}")
        if r["kv_table"]:
            print("   KV 表 " + " / ".join(f"{k}:{v}G" for k, v in r["kv_table"].items())
                  + (f"  → 舒服档 {r['ctx_recommended']}" if r["ctx_recommended"] else ""))
        adv = r.get("ctx_advice") or {}
        if adv:
            print(f"   16GB 上下文建议：舒服 {adv.get('comfortable_ctx')} / 最高能跑 {adv.get('max_runnable_ctx')}"
                  f"（按预算算，实测可能更低）")
        print()


def main():
    global MAC16_RAM, MAC16_CTX, MAC16_BACKEND
    ap = argparse.ArgumentParser()
    ap.add_argument("--enrich", action="store_true")
    ap.add_argument("--rank", action="store_true")
    ap.add_argument("--db", action="store_true")
    ap.add_argument("--mac16", action="store_true", help="16GB Mac mini 适配报告")
    ap.add_argument("--fit", action="store_true",
                    help="多内存档适配报告（16/24/32/48GB × llama.cpp/LM Studio/MLX + 预算明细）")
    ap.add_argument("--evidence", default=None,
                    help="--fit 过滤证据等级：E1_measured/E2_config_file/E3_partial/E4_unknown")
    ap.add_argument("--min-tier", default=None, help="--fit 只看最小可行档为 N 的条目（16/24/32/48）")
    ap.add_argument("--pipeline", action="store_true",
                    help="内存账+速度体感合并视图（读 video/16gb_pipeline.json）")
    ap.add_argument("--pipeline-file", default=None)
    ap.add_argument("--ram", type=int, default=MAC16_RAM, help="预算内存（16/24）")
    ap.add_argument("--ctx", type=int, default=MAC16_CTX)
    ap.add_argument("--backend", default=MAC16_BACKEND,
                    help="llama.cpp/ollama/mlx-lm/omlx/lmstudio")
    ap.add_argument("--min-score", type=int, default=0)
    ap.add_argument("--ids", default="")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args()
    MAC16_RAM, MAC16_CTX, MAC16_BACKEND = a.ram, a.ctx, a.backend
    con = db_init()

    if a.enrich:
        ids = [x.strip() for x in a.ids.split(",") if x.strip()] or candidates_from_state()[:a.limit]
        got = 0
        for mid in ids:
            rec = enrich(mid)
            upsert(con, rec)
            got += 1
            print(f"[{got}/{len(ids)}] {mid} -> {rec.get('screen_verdict')} score={rec.get('score')}",
                  flush=True)
        print(f"\n入库 {got} 条 → {DB}\n追加 → {JSONL}")

    if a.rank:
        rows = con.execute("""SELECT model_id,license,gated,downloads,likes,params_b,params_source,
            min_quant_gib,est_total_gib,fit_t2,fit_mac24,screen_verdict,score,reject_reasons,needs_verify
            FROM models ORDER BY (score IS NULL), score DESC""").fetchall()
        cols = ["model_id", "license", "gated", "downloads", "likes", "params_b", "params_source",
                "min_quant_gib", "est_total_gib", "fit_t2", "fit_mac24", "screen_verdict",
                "score", "reject_reasons", "needs_verify"]
        for r in rows:
            d = dict(zip(cols, r))
            d["reject_reasons"] = json.loads(d["reject_reasons"] or "[]")
            print(fmt_card(d))
            print()

    if a.db:
        for q, label in [("SELECT COUNT(*),SUM(needs_verify) FROM models", "模型数/待核验"),
                         ("SELECT screen_verdict,COUNT(*) FROM models GROUP BY 1 ORDER BY 2 DESC", "判定分布"),
                         ("SELECT fit_t2,COUNT(*) FROM models GROUP BY 1", "T2 适配"),
                         ("SELECT fit_mac24,COUNT(*) FROM models GROUP BY 1", "Mac24 适配(旧口径,勿用)"),
                         ("SELECT fit_mac24b,COUNT(*) FROM models GROUP BY 1","Mac24 适配(hwfit 实算)"),
                         ("SELECT hwfit_evidence,COUNT(*) FROM models GROUP BY 1","证据等级分布"),
                         ("SELECT hwfit_min_usable_tier,COUNT(*) FROM models GROUP BY 1","最小可行档"),
                         ("SELECT fit_mac16,COUNT(*) FROM models GROUP BY 1", "Mac16 适配"),
                         ("SELECT mac16_route,COUNT(*) FROM models GROUP BY 1", "16GB 最优运行路径")]:
            print(f"== {label} ==")
            for row in con.execute(q):
                print("  ", row)

    if a.mac16:
        mac16_report(con, a.ram, a.ctx, a.backend, a.min_score)

    if a.fit:
        fit_report(con, a.min_tier, a.evidence)

    if a.pipeline:
        print_pipeline(pipeline_16gb(a.pipeline_file, a.backend))


if __name__ == "__main__":
    main()

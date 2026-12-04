# -*- coding: utf-8 -*-
"""hwfit.py — 确定性硬件适配判定引擎（16 / 24 / 32 / 48GB Mac，MLX 与 llama.cpp / LM Studio 分开）

设计铁律（改之前先读）:
1. **禁止 `params_b × 系数` 判能不能跑**。参数量只用来做交叉核对，判定一律从真实文件字节出发：
   HF tree API 的每个权重文件字节 → 按量化档位聚合成分片完整的一套 → 那才是常驻权重。
2. **量化仓的 config.json 不可信**。实测 `mlx-community/Qwen4-35B-A3B-oQ3e-mtp`：
   base 仓 config 里 `mtp_num_hidden_layers=1`，量化仓 config 里这段被删了、也没写 `quantization`；
   `3bit-text` 反而声明了 `image_token_id` + `vision_config`（明明是纯文本包）。
   所以：结构超参 **必须来自 base_model 原仓的 config**，量化位宽 **从真实文件名/体积反推**。
3. **KV 只按 config 真算**，且要处理 config 里明写的特殊结构：
   `full_attention_interval`（Qwen4 MoE 每 4 层才 1 层 full_attention）、
   `layer_types`（hybrid 只有 full 层吃 KV）、`head_dim`、`num_key_value_heads`、
   MLA（`kv_lora_rank`/`qk_rope_head_dim`：只搬 latent + rope）。
   参数不全 → KV 标 unknown，**不许拿经验公式补**，结论自动降级为估算。
4. **运行时余量按后端的真实口子算**，不只算权重的倍数：
   llama.cpp 的 `--n-gpu-layers/-ot` offload 会把层留在 CPU、`-c/-b/-ub` 决定 prefill 峰值；
   MLX 走 Metal wired limit（≈0.75×RAM），超了就不是慢而是压缩/swap；
   LM Studio 是 Electron 壳 + 内部 llama.cpp server，比裸 llama.cpp 多 1.0-1.4GB。
5. **MLX 的隐形体量必须算进去**：Qwen4 有 n-gram 预测嵌入（`ngram_vocab_size_base=10M`，
   权重里可见 `model.ple.*`）、MTP 头（独立层，另一份 KV + 状态）、vision tower、
   `mamba_ssm_dtype=float32` 的 SSM 状态（fp32 不是 bf16）。
6. **SSD offload 是一条独立结论**，不是"能不能跑"的补丁：MoE 可以按需从 SSD 拉专家，
   但 24GB 机器的可用 wired 只有 ~18GB，权重 22.7GB 光 mmap 就超了 —— 那叫"跑不动"，
   不叫"慢"。SSD 结论只在"wired 装得下主体、热专家放内存"时成立。
7. **证据等级必须显式**，没真机实测就只能标估算：
   - `E1_measured`      本机 bench.json 实测（peak RSS / tok/s 真实读数）
   - `E2_config_file`   base config + 真实文件字节 + 真实量化文件名（本引擎默认上限）
   - `E3_partial`       缺量化档位或 KV 参数不全，只能用体积/经验档位
   - `E4_unknown`       连权重字节都拿不到 → 不允许给任何 ✅
   `needs_verify` 只有 E1 才是 False。
   - `E1_limited_budget_sim`  **有预算守门的实测**：在更大内存的机器上（如 24GB Mac mini）
     按 16GB 预算建账、只在预算内加载并记录真机读数。它比纯估算强（有真实 tok/s、
     真实 swap、真实内存压力），但**不等于 16GB 物理机**：分配器/压缩器看到的内存池
     仍是 24GB，所以不能标成 `E1_measured`，也不能说「16GB 真机实测」。
     需要 `budget_gate.py` 的闸门记录 + 真机读数同时存在。

用法（命令行）:
  python3 model_lib/hwfit.py Qwen/Qwen4-35B-A3B
  python3 model_lib/hwfit.py mlx-community/Qwen4-35B-A3B-3bit-text --json
  python3 model_lib/hwfit.py --batch mlx-community/Qwen4-35B-A3B-3bit-text,unsloth/Qwen4-35B-A3B-GGUF
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

HDR = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
GIB = 2 ** 30

# ---------------------------------------------------------------- 硬件档位
# 这是"一台真实 Mac"的内存账，不是营销数字。
#  - os      : macOS 桌面常驻（无 Chrome/无 IDE 的最省口径；开了 Chrome 再加 3-6G）
#  - session : agent / 终端 / 会话杂项
#  - safety  : 必须留白的部分。24GB 机器上压到 0 就意味着任何 GC 抖动都进 swap
TIERS = {
    16: dict(total=16.0, os=4.0, session=1.2, safety=1.2),
    24: dict(total=24.0, os=5.5, session=1.5, safety=1.5),
    32: dict(total=32.0, os=6.0, session=1.5, safety=2.0),
    48: dict(total=48.0, os=6.5, session=1.5, safety=2.5),
    64: dict(total=64.0, os=7.0, session=2.0, safety=3.0),
}
DEFAULT_TIERS = (16, 24, 32, 48)
METAL_WIRED_RATIO = 0.75          # Apple: Metal 建议工作集上限 ≈ 0.75 × RAM

# 运行时固定开销（非权重、非 KV、非反量化缓冲），单位 GiB
# 来源：mac-mini-local-models 技能实测 + 各后端自身行为
RUNTIME_FIXED = {
    "llama.cpp": (0.7, 1.4),   # 进程 + ComputeBuffer 基础；prefill 峰值另算
    "ollama":    (1.3, 2.2),
    "mlx-lm":    (0.9, 1.8),
    "omlx":      (1.3, 2.3),   # server + hot cache 256-512MB + 内存护栏
    "lmstudio":  (1.8, 3.0),   # Electron UI + 内含 llama.cpp server
    "comfyui":   (2.0, 4.0),
}
BACKEND_ALIASES = {
    "llamacpp": "llama.cpp", "llama": "llama.cpp", "llama-server": "llama.cpp",
    "llama.cpp": "llama.cpp", "gguf": "llama.cpp",
    "mlx": "mlx-lm", "mlx_lm": "mlx-lm", "mlx-lm.server": "mlx-lm", "mlx-vlm": "mlx-lm",
    "lm-studio": "lmstudio", "lm_studio": "lmstudio", "lmstudio": "lmstudio",
    "ollama.exe": "ollama",
}
# 同一个模型在不同后端上的评价档（MLX 与 llama.cpp 不共用结论）
BACKENDS = ("llama.cpp", "lmstudio", "mlx-lm")

# 上下文档：给用户的是"这几档分别要多少内存"，不是单独一个数
CTX_LADDER = (4096, 8192, 16384, 32768, 65536)

# 结论标签（顺序即严重度，从好到坏）
VERDICTS = ("smooth", "ok_slow", "demo", "offload_only", "no", "unknown")
EVIDENCE_LEVELS = ("E1_measured", "E1_limited_budget_sim", "E2_config_file",
                   "E3_partial", "E4_unknown")
# 可信度排序（越高越硬）；limited_budget_sim 夹在测量与估算之间
EVIDENCE_RANK = {"E4_unknown": 0, "E3_partial": 1, "E2_config_file": 2,
                 "E1_limited_budget_sim": 3, "E1_measured": 4}
VERDICT_ICON = {
    "smooth": "🟢 流畅干活",
    "ok_slow": "🟡 能跑但慢",
    "demo": "🟠 只能演示",
    "offload_only": "🟤 只能 SSD offload（体验级）",
    "no": "🔴 跑不动",
    "unknown": "❔ 无法判定",
}

EVIDENCE_LABEL = {
    "E1_measured": "实测",
    "E1_limited_budget_sim": "受限实测（大内存机按小预算守门，≠ 小内存物理机）",
    "E2_config_file": "估算（读真实文件字节 + 原仓 config）",
    "E3_partial": "估算（缺量化档位或 KV 参数，可信度低）",
    "E4_unknown": "不可用（拿不到权重字节）",
}


def backend_key(b: str | None) -> str:
    if not b:
        return "llama.cpp"
    b = str(b).strip().lower()
    if b in RUNTIME_FIXED:
        return b
    return BACKEND_ALIASES.get(b, "llama.cpp")


# ---------------------------------------------------------------- 权重体积（真实字节）
_F = re.compile(r"\.gguf$", re.I)
# GGUF 量化档位：带 UD- 前缀（unsloth dynamic）也要能认。
# ⚠️ 必须取**最长/最先出现**的匹配：`UD-Q4_K_M/X-UD-Q4_K_M-00001-of-00002.gguf`
# 里会出现 2 次，`finditer` 取最后一个会拿到 `Q4_K_M-00001`（错）；
# 而 `IQ4_NL` 这类名字里还有 `Q4_NL`，短匹配会把量化档位降级。
_GGUF_Q = re.compile(
    r"(UD-)?(IQ\d(?:_[A-Z0-9]+)*|Q\d(?:_[A-Z0-9]+)+|BF16|F16|F32|Q8_0|MXFP4)", re.I)
_AUX = ("imatrix", ".layout.", "tensor-types", "mmproj", "engram", "mtp-")
_MLX_Q = re.compile(r"[-_.](?:ud-)?(o?q?(\d+(?:\.\d+)?)bit|bf16|fp16|fp32|mxfp4)", re.I)


def weight_files(siblings):
    """把 HF tree/siblings 拆成 GGUF 与 safetensors 两组（含字节数）。"""
    gguf, st, aux = [], [], []
    for s in siblings or []:
        n = s.get("rfilename", "")
        sz = s.get("size") or 0
        low = n.lower()
        if _F.search(n):
            if any(a in low for a in _AUX) or sz < 0.05 * GIB:
                aux.append({"file": n, "gib": round(sz / GIB, 3)})
                continue
            # 取最早出现的最长匹配：`UD-Q4_K_M` 优先于 `Q4_K_M`，
            # `IQ4_NL` 优先于 `Q4_NL`（短匹配会把档位判错）
            cands = [(mm.start(), -len(mm.group(0)), mm.group(0))
                     for mm in _GGUF_Q.finditer(n)]
            q = (min(cands)[2].upper() if cands else "UNKNOWN")
            gguf.append({"file": n, "q": q, "gib": round(sz / GIB, 3),
                         "part": bool(re.search(r"\.part\d+of\d+$", n, re.I))})
        elif low.endswith(".safetensors"):
            st.append({"file": n, "gib": round(sz / GIB, 3)})
    return gguf, st, aux


def gguf_tiers(gguf_files):
    """按「一套完整分片」聚合 GGUF 档位，剔除残缺档位。

    坑（实战，2026-12 实测 unsloth/Qwen4-35B-A3B-GGUF）：
    - 分片命名有两种：`x-UD-Q4_K_M-00001-of-00002.gguf`（名字带档位和编号）
      和 `UD-Q4_K_M/...-00002-of-00002.gguf`（档位只在目录名里）。
      只用文件名去掉 `-0000X-of-0000Y` 做 key 会把第二片归到别的组里，
      导致"最小档位"只算到一半 —— 曾算出 10.73GiB，真实是 20.81GiB。
      正解：分组 key 用干净文件名，但**再按记录的量化名二次归并**。
    - 相对最大档位 <12% 视为残缺/校准文件。
    """
    groups = {}
    for f in gguf_files:
        # 分片归属：去掉所有 "分片编号" 痕迹后再做 key。
        # 两种命名都要覆盖：
        #   `X-UD-Q4_K_M-00001-of-00002.gguf`   → 去掉 `-00001-of-00002`
        #   `X-UD-Q4_K_M-00001.gguf`           → 去掉末尾 `-00001`
        #   `X.gguf.part1of2`                  → 去掉 `.part1of2`
        key_file = re.sub(r"\.part\d+of\d+$", "", f["file"], flags=re.I)
        key_file = re.sub(r"-\d{5}-of-\d{5}$", "", key_file, flags=re.I)
        key_file = re.sub(r"-\d{5}$", "", key_file, flags=re.I)
        key = (f["q"], key_file.lower())
        groups.setdefault(key, []).append(f)
    # 量化名相同、目录相同的组一律合并（防止分片后缀把一套权重拆成两套）
    merged = {}
    for (q, setname), items in groups.items():
        dirpart = setname.rsplit("/", 1)[0] if "/" in setname else ""
        merged.setdefault((q, dirpart), []).extend(items)
    groups = merged
    tiers = []
    for (q, setname), items in groups.items():
        total = round(sum(i["gib"] for i in items), 3)
        declared = 1
        for i in items:
            m = (re.search(r"-(\d{5})-of-(\d{5})", i["file"]) or
                 re.search(r"\.part(\d+)of(\d+)$", i["file"], re.I))
            if m:
                declared = max(declared, int(m.group(2)))
        tiers.append({"quant": q, "gib": total, "files": len(items),
                      "part_count": declared, "complete": len(items) >= declared,
                      "set": setname})
    if not tiers:
        return []
    mx = max(t["gib"] for t in tiers)
    kept = [t for t in tiers if t["gib"] >= mx * 0.12]
    # 同量化名多套（不同切法/分片漏归组）→ 合并求和后才是一套权重；取最完整的那套
    best = {}
    for t in kept:
        k = t["quant"]
        if k not in best or (t["complete"], t["gib"]) > (best[k]["complete"], best[k]["gib"]):
            best[k] = t
    return sorted(best.values(), key=lambda t: t["gib"])


def bits_from_mlx_name(mid_or_file: str) -> float | None:
    """从 MLX/GGUF 仓名或文件名抽位宽。

    覆盖：`4bit` / `Q4_K_M` / `IQ4_XS` / `oQ3e` / `UD-Q3_K_XL` / `bf16` / `Q8_0` / `MXFP4`。
    `oQ3e` 是 oMLX 的增强量化命名（oQ + 位宽 + e），**没有 "bit" 字样**，
    只按 "\\d+bit" 匹配会漏掉整个 oQ 系列 —— 实测 Qwen4 的 oQ3e/oQ4e/oQ6e 全部因此算错。
    """
    if not mid_or_file:
        return None
    low = str(mid_or_file).lower()
    if "bf16" in low or "f16" in low.replace("of16", ""):
        return 16.0
    if "fp16" in low:
        return 16.0
    if "fp32" in low:
        return 32.0
    if "mxfp4" in low:
        return 4.0
    m = re.search(r"(?:^|[-_.])(o?q?(\d+(?:\.\d+)?)bit)", low)
    if m:
        return float(m.group(2))
    m = re.search(r"oq(\d+(?:\.\d+)?)e?", low)          # oQ3e / oQ6e
    if m:
        return float(m.group(1))
    m = re.search(r"(?:^|[-_/.])iq(\d+(?:\.\d+)?)", low)  # IQ4_XS / IQ2_M / IQ2
    if m:
        return float(m.group(1))
    m = re.search(r"(?:^|[-_/.])(?:ud-)?q(\d+)(?:_[a-z0-9_]+)?(?:\.gguf|$)", low)  # Q4_K_M / UD-Q3_K_XL / Q8_0 / Q4
    if m:
        return float(m.group(1))
    m = re.search(r"(?:^|[-_.])(\d)bit", low)
    if m:
        return float(m.group(1))
    return None


# ---------------------------------------------------------------- config 解析
def text_cfg(cfg: dict) -> dict:
    """wrapper 模型的真实超参在 text_config；顶层可能没有 num_hidden_layers。"""
    if not isinstance(cfg, dict):
        return {}
    t = cfg.get("text_config")
    if isinstance(t, dict) and (t.get("num_hidden_layers") or t.get("hidden_size")):
        return t
    return cfg


def _full_attn_layers(t: dict) -> tuple[int, int, bool]:
    """返回 (full_attention 层数, 总层数, 是否 hybrid)。

    判定优先级（别改顺序，每个都有实测来源）：
    1. `layer_types` 非空 → 数 `full_attention`；其余是 linear/滑动窗口
    2. `full_attention_interval = N` → 每 N 层 1 层 full（Qwen4 MoE 实测 = 4，40 层 → 10）
    3. `local_layer_ids` 非空 → 总数 − local 数 = full 数（Inkling-2 实测：24 层里 4 层 full）
    4. 两者都没有 → 全部按 full 算（保守，宁可高估 KV）
    """
    L = t.get("num_hidden_layers") or 0
    lt = t.get("layer_types") or []
    if lt:
        nfull = sum(1 for x in lt if str(x).startswith("full"))
        if nfull == 0:
            nfull = L
        return nfull, L, nfull < L
    interval = t.get("full_attention_interval")
    if interval:
        nfull = max(1, -(-L // int(interval))) if L else 0
        return nfull, L, nfull < L
    local = t.get("local_layer_ids")
    if isinstance(local, list) and local:
        nfull = max(0, L - len(local))
        return nfull or L, L, nfull < L
    return L, L, False


def attn_kv_per_tok_bytes(cfg: dict) -> dict | None:
    """每 token 的 KV 字节数。参数不全返回 None（绝不拿经验公式补）。

    覆盖三种注意力：
    - 普通 MHA/GQA: 2 × kv_heads × head_dim × 2B
    - MLA（DeepSeek 系，有 kv_lora_rank）: (kv_lora_rank + qk_rope_head_dim) × 2B，
      每层一份 latent，不乘 2（K/V 已经压进 latent）
    - hybrid: 只算 full_attention 层
    """
    t = text_cfg(cfg)
    L = t.get("num_hidden_layers")
    nfull, L, hybrid = _full_attn_layers(t)
    hd = t.get("head_dim") or t.get("qk_nope_head_dim")
    kvh = t.get("num_key_value_heads") or t.get("num_attention_heads")
    if not hd and t.get("hidden_size") and t.get("num_attention_heads"):
        try:
            hd = t["hidden_size"] // t["num_attention_heads"]
        except Exception:
            hd = None
    lora = t.get("kv_lora_rank")
    rope = t.get("qk_rope_head_dim")
    if lora and rope and nfull:
        bpt = int((lora + rope) * 2) * nfull      # MLA: 每层一份 latent+rope
        kind = "mla"
    elif nfull and hd and kvh:
        bpt = 2 * int(nfull) * int(kvh) * int(hd) * 2
        kind = "gqa"
    else:
        return None
    return {"kv_bytes_per_tok": bpt, "full_layers": nfull, "layers": L,
            "hybrid": hybrid, "kind": kind,
            "kv_kib_per_tok": round(bpt / 1024, 2)}


def _ssm_state_bytes(t: dict) -> dict:
    """linear_attention（Mamba/DeltaNet 系）的常量状态：conv kernel + recurrent state。

    只有 hybrid 才有这块。注意 `mamba_ssm_dtype`：Qwen4 明写 float32，
    按 bf16 估会低估一半 —— 这类"隐形体量"正是 24GB 判定翻车的原因之一。
    **任何一条 return 都必须带 `total_gib`**：调用方按它累加，缺键会 TypeError，
    曾让 11 个非 LM 仓库（TTS/图像/embedding）在重算时整条崩掉。
    """
    L = t.get("num_hidden_layers") or 0
    nfull, _, hybrid = _full_attn_layers(t)
    if not hybrid:
        return {"conv_gib": 0.0, "recurrent_gib": 0.0, "total_gib": 0.0, "dtype": None}
    nlin = max(0, L - nfull)
    kh = t.get("linear_conv_kernel_dim") or t.get("conv_kernel") or 4
    nk = t.get("linear_num_key_heads")
    nv = t.get("linear_num_value_heads")
    kd = t.get("linear_key_head_dim")
    vd = t.get("linear_value_head_dim")
    dtype = str(t.get("mamba_ssm_dtype") or t.get("dtype") or "bfloat16").lower()
    esize = 4 if "32" in dtype else 2
    if not (nk and nv and kd and vd):
        return {"conv_gib": 0.0, "recurrent_gib": 0.0, "total_gib": 0.0,
                "dtype": dtype, "note": "缺 linear_* 头参数，状态未实算"}
    conv = nlin * (nk * kd + nv * vd + nk * kd) * int(kh) * esize
    rec = nlin * nk * kd * vd * esize
    return {"conv_gib": round(conv / GIB, 3), "recurrent_gib": round(rec / GIB, 3),
            "total_gib": round((conv + rec) / GIB, 3), "dtype": dtype,
            "linear_layers": nlin,
            "note": ("SSM 状态按 %s 算（不是 bf16！）" % dtype) if esize == 4 else None}


def ngram_embed_bytes(cfg: dict, quant_bits: float | None = 4.0) -> dict:
    """n-gram 预测嵌入（Qwen4 系 `ngram_vocab_size_base` + 权重里的 `*.ple.*`）。

    这是**真实存在的大块**：vocab 10M × embed_dim 2048，bf16 约 38GB、4bit 约 10GB。
    只按"参数量"或"文件里有就够"判会完全漏掉它 —— Qwen4 量化包里 `model.ple.*`
    张量占了相当比例体积，所以要单独列出来、看它被量化到了几位。
    """
    t = text_cfg(cfg)
    base = t.get("ngram_vocab_size_base") or 0
    dim = t.get("ple_embed_dim") or t.get("hidden_size") or 0
    if not base or not dim:
        return {"gib": 0.0, "present": False}
    bits = quant_bits if quant_bits else 16.0
    # 量化嵌入：bits 位 + group scale/bias（每 group_size 个一个，近似 +2*bits/64）
    per_elem_bits = bits + (2 * 16 / 64 if bits < 16 else 0)
    raw = base * dim * per_elem_bits / 8
    return {"gib": round(raw / GIB, 2), "present": True,
            "vocab": base, "dim": dim, "bits": bits,
            "bf16_gib": round(base * dim * 2 / GIB, 2)}


def mtp_overhead(cfg: dict) -> dict:
    """MTP / 推测解码头：独立层，要另一份权重 + 自己的 KV。

    坑：量化仓 config 里 `mtp` 段常被删除（实测 Qwen4 oQ3e-mtp 仓就没有），
    所以必须回 base_model 原仓看；同时权重里有没有 `mtp.*` 张量是第二判据。
    """
    t = text_cfg(cfg)
    n = t.get("mtp_num_hidden_layers") or 0
    mtp = t.get("mtp") if isinstance(t.get("mtp"), dict) else {}
    n = n or mtp.get("num_hidden_layers") or 0
    if not n:
        return {"layers": 0, "weight_gib": 0.0, "kv_kib_per_tok": 0.0, "total_gib": 0.0,
                "present": False}
    hd = mtp.get("attention_head_dim") or t.get("head_dim") or 128
    kvh = mtp.get("num_key_value_heads") or t.get("num_key_value_heads") or 8
    kv_kib = round(2 * int(n) * int(kvh) * int(hd) * 2 / 1024, 2)
    # MTP 头一般是 1-3 层同尺寸层，权重按 ~0.1-0.4 GiB 量级估（按 8 专家 512 中间维实测）
    w = 0.35 * n
    return {"layers": int(n), "weight_gib": round(w, 2), "kv_kib_per_tok": kv_kib,
            "total_gib": round(w, 2), "present": True,
            "note": "MTP 额外占权重 + 自己一份 KV；接受率再高也要先装得下"}


def vision_bytes(cfg: dict) -> dict:
    """vision tower 体量（有 vision_config / 权重里有 vision_tower.* 才算）。

    坑：`-text` 纯文本包也可能带着 `vision_config`（实测 Qwen4-3bit-text 就有），
    所以这里只给"如果加载完整 VLM 要多少"，是否真的加载由量子权重文件决定。
    """
    v = cfg.get("vision_config") if isinstance(cfg.get("vision_config"), dict) else None
    if not v:
        return {"gib": 0.0, "present": False}
    depth = v.get("depth") or v.get("num_hidden_layers") or 0
    hid = v.get("hidden_size") or 0
    inter = v.get("intermediate_size") or hid * 4
    # transformer block ≈ 4 × h² + 2 × h × inter，bf16（视觉塔一般**不做**低比特量化）
    params = depth * (4 * hid * hid + 2 * hid * inter) * 2
    return {"gib": round(params / GIB, 2), "present": True, "depth": depth,
            "hidden": hid, "note": "视觉塔通常保持 bf16，不随语言模型一起降到 3-4bit"}


# ---------------------------------------------------------------- 预算
def budget(ram_gb: int, backend: str = "llama.cpp", drop_session: bool = False,
           dequant_buffer_mult: float = 1.0) -> dict:
    """一台真实 Mac 能拿出多少给"权重 + KV + 状态"。

    ⚠️ 这里算的是**低值（worst case，运行时取高开销）**，报给用户用这个；
    `avail_hi` 只用于说明区间，不能拿它下"可跑"结论。
    """
    be = backend_key(backend)
    t = TIERS.get(ram_gb)
    if not t:
        raise ValueError(f"未知内存档位 {ram_gb}，支持 {sorted(TIERS)}")
    lo, hi = RUNTIME_FIXED[be]
    session = 0.0 if drop_session else t["session"]
    fixed = (t["os"], session, lo, hi, t["safety"])
    avail_lo = t["total"] - t["os"] - session - hi - t["safety"]
    avail_hi = t["total"] - t["os"] - session - lo - t["safety"]
    wired = round(t["total"] * METAL_WIRED_RATIO, 2)
    return {
        "ram_gb": ram_gb, "backend": be,
        "total": t["total"], "os_resident": t["os"], "session": round(session, 2),
        "runtime_range": (lo, hi), "runtime_fixed": round((lo + hi) / 2, 2),
        "safety": t["safety"],
        "avail_weights_kv_lo": round(avail_lo, 2),   # ← 判定用这个
        "avail_weights_kv_hi": round(avail_hi, 2),
        "metal_wired_hint": wired,
        "avail_capped_by_wired": round(min(avail_lo, wired), 2),
        "components": {"os": t["os"], "session": round(session, 2),
                       "runtime_lo": lo, "runtime_hi": hi, "safety": t["safety"]},
    }


# ---------------------------------------------------------------- 判定
def _grade_by_margin(margin: float, wired_headroom: float,
                     offload_possible: bool = False) -> tuple[str, str]:
    """纯内存余量 + wired 余量 → 结论。

    `wired_headroom` = wired 上限 − 必需驻留量（权重+KV+状态）。
    `offload_possible` = 权重本身进得了 wired（只差运行期那部分）→ 还能走 SSD offload。
    权重本身就超 wired 时 offload 也救不了，直接 no —— 这两种"no"必须区分开，
    否则会出现"结论 no 但 SSD 说明写着不需要 offload"的自相矛盾。
    """
    if wired_headroom < 0 and not offload_possible:
        return "no", (f"权重本身超过 Metal wired 上限 {-wired_headroom:.1f}GiB："
                      f"不是慢而是压缩/swap，会 OOM 或掉到个位数 tok/s")
    if margin < 0:
        if offload_possible:
            return "offload_only", (f"必需驻留量超可用预算 {-margin:.1f}GiB，"
                                    f"但权重能进 wired —— 只剩 SSD offload 体验级路线")
        return "no", f"权重+KV 超出可用预算 {-margin:.1f}GiB"
    if wired_headroom < 0:
        return "no", (f"超 Metal wired 上限 {-wired_headroom:.1f}GiB："
                      f"不是慢而是压缩/swap，会 OOM 或掉到个位数 tok/s")
    if margin < 1.0:
        return "demo", "余量 <1GiB：只能单轮短上下文演示，任何抖动就 OOM"
    if margin < 2.0:
        return "demo", "余量 1-2GiB：短上下文演示，做不了正经活"
    if margin < 4.0:
        return "ok_slow", "余量 2-4GiB：能跑，长上下文/多任务要小心"
    return "smooth", "余量 ≥4GiB"


def fit_one(ram_gb: int, backend: str, weights_gib: float | None,
            kv_gib: float, state_gib: float = 0.0, extra_gib: float = 0.0,
            drop_session: bool = False, offload_policy: str | None = None) -> dict:
    """单机档 × 单后端的适配结论（含预算明细）。"""
    b = budget(ram_gb, backend, drop_session)
    if weights_gib is None:
        return {"ram_gb": ram_gb, "backend": b["backend"], "verdict": "unknown",
                "reason": "拿不到真实权重字节", "budget": b, "needs_verify": True,
                "evidence": "E4_unknown"}
    body = weights_gib + kv_gib + state_gib + extra_gib
    peak_lo = body + b["runtime_range"][0]
    peak_hi = body + b["runtime_range"][1]
    margin = round(b["avail_weights_kv_lo"] - body, 2)
    # 硬闸门用"必需驻留"（wired 部分 = 权重+KV+状态，运行时其余部分可换页），
    # 不用 peak_hi —— 否则运行时开销被算两遍（预算已扣过一次）。
    must_resident = weights_gib + kv_gib + state_gib
    wired = b["metal_wired_hint"]
    wired_headroom = round(wired - must_resident, 2)
    # offload 只在"权重进得了 wired、差的是运行期那部分"时成立
    offload_possible = weights_gib <= wired
    verdict, reason = _grade_by_margin(margin, wired_headroom, offload_possible)

    # SSD offload 是独立路线：MoE 专家按需从 SSD 拉，主体仍要进 wired
    off = None
    if weights_gib > 0:
        if must_resident <= wired:
            off = {"feasible": True, "level": "not_needed",
                   "note": "必需驻留量在 wired 内，不需要 offload 就能全量驻留"}
        elif weights_gib <= wired:
            off = {"feasible": True, "level": "expert_offload",
                   "note": (f"权重 {weights_gib:.1f}GiB 能进 wired({wired}GiB)，"
                            f"超的是运行期 KV/状态/运行时；MoE 可把冷专家放 SSD、热专家留内存，"
                            f"代价是首次命中慢 + SSD 磨损，速度通常掉 2-5 倍")}
        else:
            off = {"feasible": False, "level": "not_even_offload",
                   "note": (f"权重 {weights_gib:.1f}GiB > Metal wired 上限 {wired}GiB，"
                            f"光 mmap 常驻就超了 —— 这不是'慢'，是跑不动")}

    return {
        "ram_gb": ram_gb, "backend": b["backend"], "verdict": verdict,
        "verdict_text": VERDICT_ICON.get(verdict, verdict),
        "reason": reason, "budget": b,
        "must_resident_gib": round(must_resident, 2),
        "peak_gib_worst": round(peak_hi, 2), "peak_gib_best": round(peak_lo, 2),
        "margin_gib": margin, "wired_headroom_gib": wired_headroom,
        "ssd_offload": off, "needs_verify": True,
    }


# ---------------------------------------------------------------- 顶层入口
def analyze_model(mid: str, model_json: dict | None = None, config: dict | None = None,
                  base_config: dict | None = None, ctx: int = 8192,
                  tok_s: float | None = None, peak_rss_gib: float | None = None,
                  measured_backend: str | None = None,
                  budget_limited_sim: dict | None = None) -> dict:
    """完整判定：一个模型 → 各内存档 × 各后端的结论 + 完整预算明细。

    参数
    ----
    mid          : HF 模型 id
    model_json   : `GET /api/models/{mid}?blobs=true` 的返回（真实文件字节来源）
    config       : 该仓自己的 config.json（可能被量化工具删字段，仅作补充）
    base_config  : base_model 原仓的 config.json（**结构超参的唯一可信来源**）
    tok_s / peak_rss_gib : 有真机实测才传；传了证据等级才可能升到 E1
    budget_limited_sim  : 有实测读数、但**是在更大内存的机器上按小预算守门**跑的时候传
                          `{"gate": {...}, "host_ram_gb": 24, "budget_ram_gb": 16}`。
                          证据等级记 `E1_limited_budget_sim`（比估算强，但不是小内存物理机）。
                          同时传 tok_s/peak_rss 和本参数时，以本参数为准（更保守）。
    """
    cfg_self = config or {}
    cfg_base = base_config if isinstance(base_config, dict) and base_config else {}
    # 结构超参优先用 base；base 缺的字段用本仓补
    cfg_struct = dict(cfg_base) if cfg_base else {}
    if not text_cfg(cfg_struct) or not (text_cfg(cfg_struct).get("num_hidden_layers")):
        cfg_struct = cfg_self
        cfg_source = "self"
    else:
        cfg_source = "base_model"

    d = model_json or {}
    card = d.get("cardData") or {}
    sib = d.get("siblings") or []
    gguf, st, aux = weight_files(sib)
    tiers = gguf_tiers(gguf)
    st_gib = round(sum(f["gib"] for f in st), 3)
    low = mid.lower()

    base_id = card.get("base_model")
    if isinstance(base_id, list):
        base_id = base_id[0] if base_id else None
    if isinstance(base_id, str):
        base_id = base_id.replace("base_model:quantized:", "").replace("base_model:", "")
    else:
        for t in (d.get("tags") or []):
            if t.startswith("base_model:"):
                base_id = t.split(":", 1)[-1].replace("quantized:", "")
                break

    # ---- 每条运行路径的"最小可加载权重"
    routes = {}
    if tiers:
        mn = tiers[0]
        routes["gguf"] = {"gib": mn["gib"], "quant": mn["quant"],
                          "complete": mn["complete"], "tiers": tiers[:10],
                          "backends": ["llama.cpp", "lmstudio", "ollama"],
                          "source": "hf_tree_bytes"}
    # MLX 路径：有 safetensors 就能用 mlx-lm convert 转成 MLX 权重跑。
    # ⚠️ 不能只看仓名含 "mlx"：`Qwen/Qwen4-35B-A3B` 本体是 bf16 safetensors，
    # 判"没有 MLX 路径"会让用户看到"无法判定"，实际是"转一下就能跑（但 105.8GiB 转完也装不下）"。
    is_mlx = bool(st)
    if is_mlx:
        bits = bits_from_mlx_name(mid) or (cfg_self.get("quantization") or {}).get("bits") \
            or (cfg_self.get("quantization_config") or {}).get("bits")
        if not bits and st_gib:
            # 没有量化声明：按 bf16 全量（16 bit/参数）算
            bits = 16.0
        routes["mlx"] = {"gib": st_gib, "bits": bits, "files": len(st),
                         "backends": ["mlx-lm", "omlx"], "source": "hf_tree_bytes",
                         "converted": ("mlx" not in low),
                         "note": ("MLX 仓一个仓一个档位，st_gib 就是这套权重的真实字节"
                                  if not ("mlx" not in low) else
                                  "原生 safetensors，需 mlx-lm convert 后才能用 MLX 跑；体积按原样算")}
    if not routes and st:
        routes["safetensors"] = {"gib": st_gib or None, "backends": ["transformers"],
                                 "source": "hf_tree_bytes" if st_gib else "missing",
                                 "note": "原生 safetensors，无 MLX/GGUF 产物；transformers 路线只做参考"}

    # ---- KV / 状态 / 隐形体量
    kv = attn_kv_per_tok_bytes(cfg_struct) if cfg_struct else None
    ssm = _ssm_state_bytes(text_cfg(cfg_struct)) if cfg_struct else {"total_gib": 0.0}
    mlx_bits = (routes.get("mlx") or {}).get("bits")
    gguf_bits = bits_from_mlx_name((routes.get("gguf") or {}).get("quant") or "")
    ngram = ngram_embed_bytes(cfg_struct, mlx_bits or gguf_bits) if cfg_struct else \
        {"gib": 0.0, "present": False}
    mtp = mtp_overhead(cfg_struct) if cfg_struct else {"present": False, "weight_gib": 0.0,
                                                       "kv_kib_per_tok": 0.0}
    vis = vision_bytes(cfg_struct) if cfg_struct else {"present": False, "gib": 0.0}
    has_mtp_tensor = bool(mtp.get("present")) or "mtp" in low
    has_vision_tensor = False
    if st:
        # 有 vision 权重文件的间接证据：文件名/仓名
        has_vision_tensor = any(k in low for k in ("-vl", "vision", "vl-")) or bool(
            re.search(r"[-_.]vl[-_.]", low))

    ctx_table = {}
    if kv:
        for c in CTX_LADDER:
            ctx_table[c] = round(kv["kv_bytes_per_tok"] * c / GIB, 3)

    # ---- 每档 × 每后端
    # 收集该模型能跑的后端：没有 GGUF 路径就不该给 llama.cpp 结论（反之亦然），
    # 否则会出现"24GB llama.cpp 流畅"这种拿着 MLX 权重瞎判的结论。
    avail_backends = []
    for be in BACKENDS:
        route = "gguf" if be in ("llama.cpp", "lmstudio", "ollama") else "mlx"
        if route in routes and routes[route].get("gib"):
            avail_backends.append(be)
    per_tier = {}
    for ram in DEFAULT_TIERS:
        per_tier[ram] = {}
        for be in BACKENDS:
            route = "gguf" if be in ("llama.cpp", "lmstudio", "ollama") else "mlx"
            if be not in avail_backends:
                per_tier[ram][be] = {
                    "ram_gb": ram, "backend": be, "verdict": "not_applicable",
                    "verdict_text": "—", "reason": f"该模型没有 {route} 权重路径",
                    "needs_verify": True}
                continue
            w = routes[route]["gib"]
            kvn = ctx_table.get(ctx) if ctx_table else None
            # 权重自带的隐形体量：ngram 嵌入已含在 safetensors 字节里（不重复加），
            # 但 MTP 头若在另一份文件（如 `mtp/` 目录、或量化仓删了 MTP）就要另算
            extra = 0.0
            extra_parts = []
            if route == "gguf":
                # GGUF 的 mmproj（视觉投影）是独立文件，加载时才进内存
                mm = next((a["gib"] for a in aux if "mmproj" in a["file"].lower()
                           and any(k in a["file"].lower() for k in ("bf16", "f16", "q8"))), 0.0)
                if mm:
                    extra += mm
                    extra_parts.append(f"mmproj {mm:.2f}GiB")
                mt = next((a["gib"] for a in aux if re.search(r"(^|/)mtp/", a["file"].lower())
                           or "mtp-" in a["file"].lower()), 0.0)
                if mt:
                    extra += mt
                    extra_parts.append(f"MTP 头 {mt:.2f}GiB")
                # GGUF 的 engram/embedding 文件（Qwen4 的 n-gram 表）同样是独立文件
                en = next((a["gib"] for a in aux
                           if "engram" in a["file"].lower() and "q4" in a["file"].lower()), 0.0)
                if en:
                    extra += en
                    extra_parts.append(f"engram(ngram 表) {en:.2f}GiB")
            # 每个 route 用自己的量化位宽重算 n-gram 嵌入体量（MLX 3bit vs GGUF IQ3 差很多）
            nb = (routes[route].get("bits") if route == "mlx"
                  else bits_from_mlx_name(routes[route].get("quant") or ""))
            ng = ngram_embed_bytes(cfg_struct, nb) if cfg_struct else {"gib": 0.0}
            state = float((ssm.get("total_gib") if isinstance(ssm, dict) else 0) or 0.0)
            if has_mtp_tensor:
                state += (mtp.get("kv_kib_per_tok") or 0) * ctx / 1024 / 1024
            m = fit_one(ram, be, w, float(kvn or 0.0), state, extra)
            m["ctx_assumed"] = ctx
            m["kv_gib"] = kvn
            m["state_gib"] = round(state, 3)
            m["extra_gib"] = round(extra, 2)
            m["extra_parts"] = extra_parts
            m["weight_gib"] = w
            m["ngram_gib"] = ng.get("gib", 0.0)
            m["ngram_note"] = ("n-gram 嵌入已含在权重字节里" if route == "mlx"
                               else "GGUF 的 n-gram/engram 表是独立文件，见 extra")
            # 缺 KV 参数时只算了权重，必须封顶：不许出现 smooth/ok_slow
            if kv is None and m["verdict"] in ("smooth", "ok_slow"):
                m["verdict"] = "demo"
                m["reason"] = (m["reason"] + "；⚠️ 缺 KV 参数（config 取不到），"
                               "只能按权重粗判，上限压到「只能演示」")
            per_tier[ram][be] = m

    # ---- 证据等级
    weights_known = bool(routes) and all(r.get("gib") for r in routes.values() if r.get("gib"))
    have_weights = any(r.get("gib") for r in routes.values())
    if budget_limited_sim and (tok_s is not None or peak_rss_gib is not None
                               or budget_limited_sim.get("tok_s") is not None):
        evidence = "E1_limited_budget_sim"
    elif tok_s is not None or peak_rss_gib is not None:
        evidence = "E1_measured"
    elif not have_weights:
        evidence = "E4_unknown"
    elif not cfg_struct or not kv:
        evidence = "E3_partial"
    elif not cfg_base:
        evidence = "E3_partial"
    else:
        evidence = "E2_config_file"

    # ---- 一句话总结：挑"最小可行档"和"关键瓶颈"
    summary = _summarize(per_tier, routes, cfg_struct, kv, ssm, ngram, mtp, vis, ctx, evidence)

    return {
        "model_id": mid, "base_model": base_id, "ctx_assumed": ctx,
        "routes": routes,
        "config_source": cfg_source if cfg_struct else "missing",
        "architectures": (cfg_struct.get("architectures") or [None])[0] if cfg_struct else None,
        "weight_gib": {k: v.get("gib") for k, v in routes.items()},
        "kv": kv, "kv_table_gib": ctx_table or None,
        "ssm_state": ssm, "ngram_embed": ngram, "mtp": mtp, "vision": vis,
        "aux_files": aux,
        "fit": per_tier,
        "evidence": evidence, "evidence_label": EVIDENCE_LABEL[evidence],
        "needs_verify": evidence != "E1_measured",
        "summary": summary,
        "measured": {"tok_s": tok_s, "peak_rss_gib": peak_rss_gib,
                     "backend": measured_backend} if (tok_s or peak_rss_gib) else None,
        "budget_limited_sim": budget_limited_sim or None,
    }


def _summarize(per_tier, routes, cfg, kv, ssm, ngram, mtp, vis, ctx, evidence) -> dict:
    """给推送文案用的结构化结论：三档结论 + 证据等级 + 关键瓶颈。"""
    out = {"ctx": ctx, "tiers": {}, "bottleneck": None, "min_usable_tier": None}
    best_route = None
    if routes:
        best_route = min(((k, v) for k, v in routes.items() if v.get("gib")),
                         key=lambda kv_: kv_[1]["gib"], default=(None, None))[0]
    out["route"] = best_route
    for ram in DEFAULT_TIERS:
        row = {}
        for be in BACKENDS:
            m = per_tier[ram].get(be) or {}
            row[be] = m.get("verdict")
        out["tiers"][ram] = row

    # 最小可用档：任一后端达到 ok_slow 及以上
    for ram in sorted(DEFAULT_TIERS):
        if any(v in ("smooth", "ok_slow") for v in out["tiers"][ram].values()):
            out["min_usable_tier"] = ram
            break
    if out["min_usable_tier"] is None:
        for ram in sorted(DEFAULT_TIERS):
            if any(v == "offload_only" for v in out["tiers"][ram].values()):
                out["min_usable_tier"] = f"{ram}(offload)"

    # 瓶颈：挑最"意外"的那一块 —— 权重 > 隐形体量 > KV > 状态
    w = (routes.get(best_route) or {}).get("gib") if best_route else None
    bits = []
    if w:
        bits.append(f"权重 {w:.1f}GiB")
    if ngram.get("present"):
        bits.append(f"n-gram 嵌入 ~{ngram['gib']:.1f}GiB@{ngram.get('bits')}bit（MLX 已含在权重字节里）")
    if vis.get("present") and vis.get("gib"):
        bits.append(f"视觉塔 ~{vis['gib']:.1f}GiB(bf16,另算)")
    if mtp.get("present"):
        bits.append(f"MTP {mtp['layers']} 层(+{mtp['kv_kib_per_tok']}KiB/tok KV)")
    if kv:
        bits.append(f"KV {kv['kv_kib_per_tok']}KiB/tok→@{ctx} {(kv['kv_bytes_per_tok']*ctx/GIB):.2f}GiB")
    if ssm.get("total_gib"):
        bits.append(f"SSM 状态 {ssm['total_gib']:.2f}GiB({ssm.get('dtype')})")
    out["bottleneck"] = "；".join(bits) if bits else None
    return out


# ---------------------------------------------------------------- 推送文案
def fmt_push_line(res: dict, max_tiers=3) -> list:
    """监控推送用的多行文案：每档结论 + 证据等级 + 关键瓶颈。禁止"24GB可跑"这种无明细结论。"""
    s = res.get("summary") or {}
    ev = res.get("evidence", "E4_unknown")
    lines = []
    parts = []
    for ram in DEFAULT_TIERS[:max_tiers]:
        row = (s.get("tiers") or {}).get(ram) or {}
        # 该档取最好的一个后端（用户关心"有没有办法跑"）
        order = ("smooth", "ok_slow", "demo", "offload_only", "no", "not_applicable", "unknown")
        pick, pick_be = "unknown", None
        for cand in order:
            for be, v in row.items():
                if v == cand and cand not in ("not_applicable", "unknown"):
                    pick, pick_be = v, be
                    break
            if pick_be:
                break
        if pick_be is None:
            continue
        icon = {"smooth": "🟢", "ok_slow": "🟡", "demo": "🟠",
                "offload_only": "🟤", "no": "🔴"}.get(pick, "❔")
        tag = {"smooth": "流畅", "ok_slow": "能跑但慢", "demo": "仅演示",
               "offload_only": "仅SSD offload", "no": "跑不动"}.get(pick, pick)
        b = pick_be.replace("lmstudio", "LM Studio")
        parts.append(f"{ram}GB {icon}{tag}({b})")
    if parts:
        lines.append("  Mac结论：" + " · ".join(parts))
    lines.append(f"  证据等级：{ev}（{EVIDENCE_LABEL[ev]}）"
                 + ("，⚠️未真机实测" if res.get("needs_verify") else ""))
    if ev == "E1_limited_budget_sim":
        lines.append("  ⚠️ 受限实测：读数来自大内存机上的预算守门，不等于小内存物理机")
    elif res.get("needs_verify"):
        lines.append("  ⚠️ 未真机实测：本条只有内存账，没有本机读数")
    if s.get("bottleneck"):
        lines.append(f"  关键瓶颈：{s['bottleneck']}")
    if s.get("min_usable_tier"):
        lines.append(f"  最小可行档：{s['min_usable_tier']}")
    return lines


# ---------------------------------------------------------------- HF 抓取
def _get_json(url: str, timeout: int = 30):
    """返回 (data, err)。**429 必须区分出来**：它是"这次问不到"，不是"这个模型没数据"。
    混在一起会让限流期间的模型被永久标成 E4（无结论），看起来像"跑不动"，其实是没查到。
    """
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HDR),
                                    timeout=timeout) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        if e.code == 429:
            return None, "rate_limited"
        if e.code == 404:
            return None, "not_found"
        return None, f"http_{e.code}"
    except Exception as e:
        return None, type(e).__name__


def fetch_model(mid: str, timeout: int = 30) -> dict | None:
    """`/api/models/{mid}?blobs=true` —— 真实文件字节的唯一来源。"""
    return _get_json(f"https://huggingface.co/api/models/{mid}?blobs=true", timeout)[0]


def fetch_config(mid: str, timeout: int = 20) -> dict | None:
    return _get_json(f"https://huggingface.co/{mid}/raw/main/config.json", timeout)[0]


def resolve_base_id(model_json: dict, mid: str = "") -> str | None:
    """量化仓的 base_model：cardData.base_model → tags 里的 base_model:* → 猜作者仓。

    GGUF/MLX 量化仓**通常没有 config.json**，不回退就只能靠猜 —— 这是老实现最大的漏洞。
    """
    d = model_json or {}
    bm = (d.get("cardData") or {}).get("base_model")
    if isinstance(bm, list):
        bm = bm[0] if bm else None
    if isinstance(bm, str) and "/" in bm:
        return bm.replace("base_model:quantized:", "").replace("base_model:", "").strip()
    for t in d.get("tags") or []:
        if isinstance(t, str) and t.startswith("base_model:") and "/" in t:
            return t.split(":", 1)[-1].replace("quantized:", "").strip()
    return None


def analyze_hf(mid: str, ctx: int = 8192, model_json: dict | None = None,
               timeout: int = 30) -> dict:
    """一站式：抓 HF 元数据 → 回退 base config → 判定。"""
    if model_json is not None:
        d = model_json
    else:
        d, err = _get_json(f"https://huggingface.co/api/models/{mid}?blobs=true", timeout)
        if err == "rate_limited":
            # 限流 ≠ 没数据：给 retry 标记，让调用方稍后重试，别把它当结论
            return {"model_id": mid, "error": "rate_limited", "retry": True,
                    "evidence": "E4_unknown", "needs_verify": True, "fit": {},
                    "summary": {"tiers": {}}}
    if not d:
        return {"model_id": mid, "error": "HF API 不可用", "evidence": "E4_unknown",
                "needs_verify": True, "fit": {}, "summary": {"tiers": {}}}
    cfg_self = fetch_config(mid, timeout)
    base_id = resolve_base_id(d, mid)
    cfg_base = fetch_config(base_id, timeout) if base_id else None
    return analyze_model(mid, model_json=d, config=cfg_self, base_config=cfg_base, ctx=ctx)


# ---------------------------------------------------------------- CLI
def _fmt_detail(res: dict) -> str:
    out = [f"== {res['model_id']}  [{res.get('evidence')} {EVIDENCE_LABEL.get(res.get('evidence'),'')}]"]
    out.append(f"   config 来源: {res.get('config_source')} | base: {res.get('base_model')} | arch: {res.get('architectures')}")
    w = res.get("weight_gib") or {}
    out.append("   权重(真实字节): " + " / ".join(f"{k} {v}GiB" for k, v in w.items() if v))
    kv = res.get("kv")
    if kv:
        out.append(f"   KV: {kv['kv_kib_per_tok']} KiB/tok ({kv['kind']}, full {kv['full_layers']}/{kv['layers']} 层"
                   + (", hybrid" if kv["hybrid"] else "") + ")")
    if res.get("kv_table_gib"):
        out.append("   KV 表: " + " / ".join(f"{k}:{v}G" for k, v in res["kv_table_gib"].items()))
    for name, key in (("SSM 状态", "ssm_state"), ("n-gram 嵌入", "ngram_embed"),
                      ("MTP", "mtp"), ("视觉塔", "vision")):
        v = res.get(key) or {}
        if v.get("present") or v.get("total_gib") or v.get("gib"):
            out.append(f"   {name}: " + json.dumps({k: x for k, x in v.items() if x is not None},
                                                   ensure_ascii=False))
    out.append("   " + "-" * 76)
    for ram, row in (res.get("fit") or {}).items():
        for be, m in row.items():
            if m.get("verdict") in (None, "not_applicable"):
                continue
            b = m.get("budget") or {}
            out.append(f"   {ram}GB / {be:10s} {VERDICT_ICON.get(m['verdict'], m['verdict']):22s}"
                       f" 峰值 {m.get('peak_gib_worst')}G 余量 {m.get('margin_gib')}G "
                       f"wired余 {m.get('wired_headroom_gib')}G")
            if b:
                out.append(f"       预算: OS {b['os_resident']} + 杂项 {b['session']} + 运行时 "
                           f"{b['runtime_range'][0]}-{b['runtime_range'][1]} + 安全 {b['safety']} "
                           f"→ 权重+KV 可用 {b['avail_weights_kv_lo']}G (wired {b['metal_wired_hint']}G)")
            out.append(f"       → {m.get('reason')}"
                       + (f" | SSD: {m['ssd_offload']['note']}" if m.get("ssd_offload") else ""))
    out.append("   " + "-" * 76)
    out.extend(fmt_push_line(res))
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    ctx = 8192
    for a in sys.argv[1:]:
        if a.startswith("--ctx="):
            ctx = int(a.split("=", 1)[1])
    batch = None
    for a in sys.argv[1:]:
        if a.startswith("--batch"):
            batch = a.split("=", 1)[1] if "=" in a else None
    ids = ([x for x in (batch or "").split(",") if x] or args or ["Qwen/Qwen4-35B-A3B"])
    results = []
    for mid in ids:
        r = analyze_hf(mid.strip(), ctx=ctx)
        results.append(r)
        if not as_json:
            print(_fmt_detail(r))
            print()
    if as_json:
        print(json.dumps(results if len(results) > 1 else results[0],
                         ensure_ascii=False, indent=1))

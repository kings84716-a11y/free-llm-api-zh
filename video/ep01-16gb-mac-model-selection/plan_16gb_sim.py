#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""plan_16gb_sim.py — 在 24GB Mac mini 上按「16GB 预算」守门做真机测试

为什么不是"把机器改成 16GB"
--------------------------
macOS 没有 cgroups，`ulimit -v/-m` 在 Apple Silicon 上直接被内核拒绝（EINVAL），
`setrlimit(RLIMIT_AS)` 同理。也就是说**没有任何系统级手段能把一台 24GB Mac
变成 16GB Mac**。能做的只有三件事：

  1) **预算守门**（加载前）：用 budget_gate.py 的数字决定"准不准装"，
     超限直接拒绝加载，并在画面/日志里留下拒绝原因；
  2) **真机观测**（加载后）：实时记录进程 RSS、swap、内存压力等级、tok/s，
     用"压力变黄 + swap 上涨"判断这次守门是否守住了；
  3) **压力验证**（可选）：`memory_pressure -S -l warn` 人工制造 warn 级压力，
     只做"反应模拟"，**不能**当成 16GB 真机证据。

⚠️ 表述纪律
-----------
- 允许：「24GB 机器按 16GB 预算测试」「预算内实测」「受限实测」
- 禁止：「16GB 真机实测」「模拟出一台 16GB Mac」（做不到，别吹）
- 证据等级：`E1_limited_budget_sim`，不是 `E1_measured`

子命令
------
    python3 plan_16gb_sim.py collect   --out evidence/16gb_sim/baseline.json
        量基线（系统常驻 / 日常 App 常驻 / 机型锚点），作为预算表的左半部分

    python3 plan_16gb_sim.py gate --baseline evidence/16gb_sim/baseline.json [--all]
        对候选逐个过 16GB 预算闸门（超限 = 不加载 + 打印拒绝原因）

    python3 plan_16gb_sim.py run --model ./models/Qwen3-4B-Q4_K_M.gguf --ctx 8192 \
        --baseline evidence/16gb_sim/baseline.json --ledger evidence/16gb_sim/runs.jsonl
        守门 → 加载 → 采样 → 写一条 run 记录（含 tokens/s、首 token、swap、压力）

    python3 plan_16gb_sim.py pressure-test --seconds 20
        制造 20 秒 warn 级压力并记录读数（**仅反应模拟**，标签 reaction_sim）

    python3 plan_16gb_sim.py check --ledger evidence/16gb_sim/runs.jsonl
        校验已有 run 记录的完整性；缺列的记录不允许当证据用

设计约束（别改）
---------------
- 只读系统状态，不改任何系统设置；不 sudo；不碰 Metal wired limit。
- 每次 run 都必须带闸门记录（gate.code），闸门是 denied 的**不许**加载。
- 采样失败要留痕：没采到的列写 null 并标 incomplete，不许事后补一个漂亮数字。
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(BASE, "model_lib"))

GIB = 2 ** 30
EVIDENCE_LEVEL = "E1_limited_budget_sim"       # 本文件产出的证据等级
HOST_NOTE = "host_is_larger_than_budget"

# 日常 App 的匹配（brew 版终端里 Chrome/微信的进程名）
DAILY_APP_PATTERNS = ("Google Chrome", "WeChat", "Code Helper", "Cursor",
                      "Docker", "Slack", "Microsoft Edge", "Safari", "Notion",
                      "Feishu", "Lark", "Obsidian", "Arc")


# ---------------------------------------------------------------- 系统读数
def sh(cmd: list[str], timeout: int = 15) -> str:
    """只跑只读命令；失败返回空串并留痕。"""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else ""
    except Exception:
        return ""


def is_macos() -> bool:
    return sys.platform == "darwin"


def hw_anchor() -> dict:
    out = sh(["sysctl", "-n", "hw.memsize", "hw.model"])
    parts = out.split()
    mem = int(parts[0]) if parts and parts[0].isdigit() else None
    model = parts[1] if len(parts) > 1 else None
    return {"hw_memsize_bytes": mem, "hw_memsize_gib": round(mem / GIB, 2) if mem else None,
            "hw_model": model, "os": platform.platform()}


def vm_stat() -> dict:
    """vm_stat 解析成 GiB / 计数。页大小从 Page size 行取，不写死 16384。"""
    raw = sh(["vm_stat"])
    d = {}
    m = re.search(r"page size of (\d+) bytes", raw)
    psize = int(m.group(1)) if m else 16384
    for line in raw.splitlines():
        mm = re.match(r'"?([^":]+)"?:\s+(\d+)\.', line.strip())
        if mm:
            d[mm.group(1).strip()] = int(mm.group(2))
    g = lambda k: round(d.get(k, 0) * psize / GIB, 3)  # noqa: E731
    return {
        "page_size": psize,
        "free_gib": g("Pages free"),
        "active_gib": g("Pages active"),
        "inactive_gib": g("Pages inactive"),
        "wired_gib": g("Pages wired down"),
        "compressed_gib": g("Pages occupied by compressor"),
        "swapins": d.get("Swapins", 0),
        "swapouts": d.get("Swapouts", 0),
        "raw": raw,
    }


def vm_swap_used_gib() -> float | None:
    """sysctl vm.swapusage → used X MiB/GiB。"""
    raw = sh(["sysctl", "-n", "vm.swapusage"])
    m = re.search(r"used\s*=\s*([\d.]+)([MG])", raw)
    if not m:
        return None
    v = float(m.group(1))
    return round(v / 1024, 3) if m.group(2) == "G" else round(v / 1024, 3)


def pressure_level() -> int | None:
    """1=normal 2=warn 4=critical（Activity Monitor 绿/黄/红）。"""
    raw = sh(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"]).strip()
    return int(raw) if raw.isdigit() else None


def pressure_free_pct() -> float | None:
    raw = sh(["memory_pressure"], timeout=20)
    m = re.search(r"System-wide memory free percentage:\s*(\d+)%", raw)
    return float(m.group(1)) if m else None


def rss_gib_of(pattern: str) -> list[dict]:
    """按 comm 匹配进程，返回 {pid, rss_gib, comm}（RSS 只作参考，换页看 swap 增量）。"""
    raw = sh(["ps", "-axo", "pid=,rss=,comm="])
    out = []
    for line in raw.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue
        pid, rss, comm = parts
        if re.search(pattern, comm, re.I):
            out.append({"pid": int(pid), "rss_gib": round(int(rss) / 1048576, 3), "comm": comm})
    return sorted(out, key=lambda x: -x["rss_gib"])


def daily_apps_rss_gib() -> tuple[float, list]:
    total, rows = 0.0, []
    for p in DAILY_APP_PATTERNS:
        for it in rss_gib_of(re.escape(p) if " " in p else p):
            total += it["rss_gib"]
            rows.append({"app": p, **it})
    return round(total, 3), rows


# ---------------------------------------------------------------- collect
def cmd_collect(a):
    anchor = hw_anchor()
    vm = vm_stat()
    swap_used = vm_swap_used_gib()
    apps_gib, apps = daily_apps_rss_gib()
    # 系统常驻：wired + compressor 里属于系统的部分无法精确拆分，
    # 这里给的是"当前整机已用 − 日常App"的保守口径，标注为近似
    used_approx = None
    if anchor["hw_memsize_gib"]:
        used_approx = round(anchor["hw_memsize_gib"] - vm["free_gib"] - vm["inactive_gib"], 3)
    baseline = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "host": anchor,
        "vm_stat": {k: v for k, v in vm.items() if k != "raw"},
        "swap_used_gib": swap_used,
        "pressure_level": pressure_level(),
        "pressure_free_pct": pressure_free_pct(),
        "daily_apps_gib": apps_gib,
        "daily_apps_rows": apps[:30],
        # ⚠️ os_gib 用「整机已用 − 日常App」近似；Apple 不单独暴露"系统常驻"，
        # 想更准就把日常 App 全部退出后再量一次，用差值交叉核对。
        "os_gib": round(max(0.0, (used_approx or 0) - apps_gib), 2) if used_approx else None,
        "session_gib": 1.2,
        "note": ("collect 实测基线：os_gib = (总内存 − free − inactive) − 日常App 近似值；"
                 "heavy 负载下稳定后量两次取值一致再用"),
        "method": "plan_16gb_sim.py collect",
        "readonly": True,
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(baseline, f, ensure_ascii=False, indent=1)
    print(json.dumps(baseline, ensure_ascii=False, indent=1))
    if not is_macos():
        print("⚠️ 非 macOS 主机：以上读数仅作流程演练，不能当 Mac 基线", file=sys.stderr)


# ---------------------------------------------------------------- gate
def cmd_gate(a):
    sys.path.insert(0, HERE)
    import budget_gate as bg
    baseline = bg.load_baseline(a.baseline, a.daily)
    table = json.load(open(a.table, encoding="utf-8"))
    plan = bg.plan_from_table(table, baseline, a.backend)
    # --all：两档都展示；默认只展示 8K + 被拒绝的
    rows = []
    for m in plan["models"]:
        row = {"model_id": m["model_id"], "label": m["label"],
               "quant": m["quant"], "weight_gib": m["weight_gib"]}
        for ctx in ("8192", "32768"):
            g = m["gates"][ctx]
            row[f"ctx_{ctx}"] = {"admit": g["admit"], "code": g["code"],
                                 "reason": g.get("reason"), "kv_gib": g["kv_gib"]}
        rows.append(row)
    out = {"backend": plan["backend"], "budget_8192": plan["ctx"]["8192"],
           "budget_32768": plan["ctx"]["32768"], "rows": rows,
           "note": "预算闸门=E2 估算；放行后仍需 run 记录真机读数才是 E1_limited_budget_sim"}
    print(json.dumps(out, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- run
def sample_once(proc_pattern: str) -> dict:
    vm = vm_stat()
    return {
        "t": round(time.time(), 2),
        "rss_gib": (rss_gib_of(proc_pattern) or [{}])[0].get("rss_gib"),
        "swap_used_gib": vm_swap_used_gib(),
        "swapouts": vm["swapouts"],
        "swapins": vm["swapins"],
        "compressed_gib": vm["compressed_gib"],
        "free_gib": vm["free_gib"],
        "pressure_level": pressure_level(),
    }


def cmd_run(a):
    import budget_gate as bg
    baseline = bg.load_baseline(a.baseline, a.daily)
    warn_unmeasured = not baseline.get("measured")
    if shutil.which("llama-bench") is None and a.bench_cmd is None and a.load_only is False:
        print("找不到 llama-bench；用 --load-only 只做加载观测，或 --bench-cmd 指定命令",
              file=sys.stderr)

    # 1) 闸门（每个上下文都过一遍，任何一个超限就拒绝）
    ctxs = [int(x) for x in a.ctx.split(",")]
    gates = {}
    for ctx in ctxs:
        bud = bg.compute(ctx, a.backend, baseline, a.safety)
        if a.file:
            w = bg.local_file_weights(a.file, a.kv_kib, ctx)
        else:
            w = bg.resolve_weights(a.model, None, None, ctx)
        g = bg.gate(w.get("weight_gib"), w.get("kv_gib", 0.0), w.get("state_gib", 0.0),
                    w.get("extra_gib", 0.0), bud, a.backend)
        gates[ctx] = {"budget": bud, "weights": w, "gate": g}
    denied = [(c, g) for c, g in gates.items() if not g["gate"]["admit"]]
    record = {
        "run_id": uuid.uuid4().hex[:12],
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "evidence_level": EVIDENCE_LEVEL,
        "evidence_limits": [HOST_NOTE, "not_a_16gb_physical_machine"],
        "host": hw_anchor(),
        "budget_ram_gb": bg.BUDGET_RAM_GB,
        "backend": a.backend,
        "model": a.model or a.file,
        "baseline_source": baseline.get("source"),
        "baseline_measured": bool(baseline.get("measured")),
        "evidence_limits": [HOST_NOTE, "not_a_16gb_physical_machine"]
                         + ([] if baseline.get("measured") else ["baseline_unmeasured"]),
        "gates": {str(k): {"admit": v["gate"]["admit"], "code": v["gate"]["code"],
                           "reason": v["gate"].get("reason"),
                           "weight_cap_gib": v["budget"]["weight_cap_gib"],
                           "metal_wired_gib": v["budget"]["metal_wired_gib"]}
                  for k, v in gates.items()},
        "accepted_ctx": [c for c in ctxs if gates[c]["gate"]["admit"]],
        "rejected_ctx": {str(c): g["gate"]["reason"] for c, g in denied},
    }
    if denied:
        print("⛔ 预算闸门拒绝：", file=sys.stderr)
        for c, g in denied:
            print(f"   ctx={c}: [{g['gate']['code']}] {g['gate']['reason']}", file=sys.stderr)
        record["status"] = "refused_by_budget_gate"
        _append(a.ledger, record)
        print(json.dumps(record, ensure_ascii=False, indent=1))
        return 2

    if not is_macos():
        record["status"] = "not_macos_no_measurement"
        record["note"] = "非 macOS 主机：只跑通闸门逻辑，没有真机读数，不得当证据"
        _append(a.ledger, record)
        print(json.dumps(record, ensure_ascii=False, indent=1))
        return 3

    # 2) 只放行最小上下文那档做真实加载（8K 优先）
    ctx = min(record["accepted_ctx"])
    samples = []
    cmd = None
    if a.bench_cmd:
        cmd = a.bench_cmd.split()
    elif shutil.which("llama-bench"):
        cmd = ["llama-bench", "-m", os.path.expanduser(a.file or a.model),
               "-p", str(a.prompt), "-n", str(a.gen), "-ngl", "99", "-r", "1"]
        if a.ctx:
            cmd += ["-c", str(ctx)]
    else:
        record["status"] = "no_runner"
        record["note"] = "既没 --bench-cmd 也没 llama-bench；未加载"
        _append(a.ledger, record)
        print(json.dumps(record, ensure_ascii=False, indent=1))
        return 4

    pattern = a.proc_pattern
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out_lines = []
    first_tok_at = None
    while proc.poll() is None:
        s = sample_once(pattern)
        samples.append(s)
        if first_tok_at is None and s.get("rss_gib"):
            pass
        time.sleep(a.interval)
        if time.time() - t0 > a.timeout:
            proc.send_signal(signal.SIGTERM)
            record["timed_out"] = True
            break
    try:
        stdout, _ = proc.communicate(timeout=30)
        out_lines = (stdout or "").splitlines()
    except Exception:
        out_lines = []

    # 3) 从 llama-bench 输出抠 tg / pp（community 格式：| model | 3.40 ± ... |）
    tg, pp = None, None
    for line in out_lines:
        nums = re.findall(r"\|\s*([\d.]+)\s*±", line)
        if "tg" in line and nums:
            tg = float(nums[-1])
        if "pp" in line and nums:
            pp = float(nums[-1])
    first_tok_ms = None
    for line in out_lines:
        m = re.search(r"(?:first token|TTFT)[^0-9]*([\d.]+)\s*ms", line, re.I)
        if m:
            first_tok_ms = float(m.group(1))
            break

    peak = max([s["rss_gib"] or 0 for s in samples], default=None)
    swap_series = [s["swap_used_gib"] for s in samples if s["swap_used_gib"] is not None]
    swap_delta = round(swap_series[-1] - swap_series[0], 3) if len(swap_series) >= 2 else None
    max_pressure = max([s["pressure_level"] or 0 for s in samples], default=None) or None
    record.update({
        "status": "done" if (tg or pp) else "ran_no_speed_readout",
        "ctx_loaded": ctx,
        "duration_sec": round(time.time() - t0, 1),
        "samples": samples,
        "sample_count": len(samples),
        "peak_rss_gib": peak,
        "tok_s": tg,
        "prompt_tok_s": pp,
        "first_token_ms": first_tok_ms,
        "swap_delta_gib": swap_delta,
        "max_pressure_level": max_pressure,
        "swap_series": swap_series,
        "std_out_tail": out_lines[-25:],
        "judgement": _judge(peak, swap_delta, max_pressure, tg, gates[ctx]),
    })
    if tg is None:
        record["incomplete"] = ["tok_s 未采到（llama-bench 没输出 tg 行或未跑完）"]
    _append(a.ledger, record)
    print(json.dumps(record, ensure_ascii=False, indent=1))


def _judge(peak, swap_delta, pressure, tg, gate_rec) -> dict:
    """只给"守门是否有效"的判定，不给"能不能当主力"的结论 —— 后者要人看画面。"""
    out = {"gate_ok": bool((gate_rec or {}).get("gate", {}).get("admit")),
           "swapped": (swap_delta or 0) > 0.2,
           "pressure_hit": (pressure or 1) > 1}
    if not out["gate_ok"]:
        out["label"] = "should_not_have_loaded"
    elif out["pressure_hit"]:
        out["label"] = "gate_too_loose"     # 预算内却仍进 warn → 预算参数要收紧
    elif out["swapped"]:
        out["label"] = "gate_too_loose"
    else:
        out["label"] = "gate_held"
    out["note"] = ("gate_held 只说明「按这套预算放行后这台机器没进压力/没换页」，"
                   "不等于 16GB 物理机也一样；预算参数变化需重测")
    return out


def _append(path: str, rec: dict):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- pressure test
def cmd_pressure(a):
    """`memory_pressure -S -l warn -s N`：人工制造 warn 级压力。

    这是 **reaction sim**：只验证"压力出现时系统/后端会怎样反应"，
    完全不改变内存池大小，**不能**作为 16GB 缺内存的证据。
    """
    if not is_macos():
        print("非 macOS：跳过（pressure-test 只在真 Mac 上有意义）", file=sys.stderr)
        return 3
    if shutil.which("memory_pressure") is None:
        print("找不到 /usr/bin/memory_pressure", file=sys.stderr)
        return 4
    before = sample_once(a.proc_pattern)
    t0 = time.time()
    proc = subprocess.Popen(["memory_pressure", "-S", "-l", a.level, "-s", str(a.seconds)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    samples = []
    while proc.poll() is None and time.time() - t0 < a.seconds + 5:
        samples.append(sample_once(a.proc_pattern))
        time.sleep(1)
    proc.wait()
    after = sample_once(a.proc_pattern)
    rec = {"run_id": uuid.uuid4().hex[:12], "kind": "pressure_reaction_sim",
           "evidence_limits": ["reaction_sim_only", "does_not_shrink_memory_pool", HOST_NOTE],
           "level": a.level, "seconds": a.seconds,
           "before": before, "after": after, "samples": samples,
           "note": "只证明系统/推理进程对 warn 压力的反应，不构成 16GB 缺内存证据",
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    _append(a.ledger, rec)
    print(json.dumps(rec, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- check
REQUIRED_RUN_FIELDS = ("run_id", "evidence_level", "host", "budget_ram_gb", "gates",
                       "accepted_ctx", "baseline_source", "baseline_measured")


def cmd_check(a):
    ok, bad = [], []
    for line in open(a.ledger, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            bad.append({"error": "bad_json", "line": line[:80]})
            continue
        missing = [k for k in REQUIRED_RUN_FIELDS if k not in rec]
        # 非 macOS 演练记录：闸门逻辑有效，但读数不是证据 → 单列，不许混进 usable
        if rec.get("status") == "not_macos_no_measurement":
            entry = {"run_id": rec.get("run_id"), "model": rec.get("model"),
                     "why": "非 macOS 演练：只验证闸门逻辑，无真机读数"}
            (bad if missing else ok).append(entry if missing else {**entry, "kind": "dry_run"})
            continue
        if rec.get("evidence_level") == EVIDENCE_LEVEL:
            if rec.get("status") == "done":
                if rec.get("tok_s") is None and rec.get("prompt_tok_s") is None:
                    missing.append("tok_s")
                if rec.get("peak_rss_gib") is None:
                    missing.append("peak_rss_gib")
                if rec.get("swap_delta_gib") is None:
                    missing.append("swap_delta_gib")
                if rec.get("max_pressure_level") is None:
                    missing.append("max_pressure_level")
            if not rec.get("evidence_limits"):
                missing.append("evidence_limits")
        if missing:
            bad.append({"run_id": rec.get("run_id"), "missing": missing})
        else:
            ok.append({"run_id": rec.get("run_id"), "status": rec.get("status"),
                       "evidence_level": rec.get("evidence_level"),
                       "model": rec.get("model"), "ctx": rec.get("ctx_loaded"),
                       "tok_s": rec.get("tok_s"),
                       "baseline_measured": rec.get("baseline_measured")})
    print(json.dumps({"usable": ok, "unusable": bad,
                      "rule": "缺任何必填列 → 不允许当证据；"
                              "refused_by_budget_gate 记录本身是有效证据（证明守门生效）；"
                              "kind=dry_run 只是流程演练"},
                     ensure_ascii=False, indent=1))
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description="24GB 机器按 16GB 预算守门的真机测试")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("collect", help="量基线")
    p.add_argument("--out", default=os.path.join(HERE, "evidence", "16gb_sim", "baseline.json"))
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("gate", help="候选逐个过 16GB 预算闸门")
    p.add_argument("--table", default=os.path.join(HERE, "evidence", "fit_table.json"))
    p.add_argument("--baseline")
    p.add_argument("--backend", default="llama.cpp")
    p.add_argument("--daily", default="heavy", choices=("heavy", "light", "none"))
    p.add_argument("--all", action="store_true")
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("run", help="守门→加载→采样→记账")
    p.add_argument("--model", help="HF id 或本地 GGUF 路径")
    p.add_argument("--file", help="本地 GGUF（按真实字节，更准）")
    p.add_argument("--kv-kib", type=float, help="--file 时必给：每 token KV（KiB）")
    p.add_argument("--ctx", default="8192,32768", help="逗号分隔，默认 8K/32K")
    p.add_argument("--backend", default="llama.cpp")
    p.add_argument("--baseline")
    p.add_argument("--daily", default="heavy", choices=("heavy", "light", "none"))
    p.add_argument("--safety", type=float, default=1.2)
    p.add_argument("--ledger", default=os.path.join(HERE, "evidence", "16gb_sim", "runs.jsonl"))
    p.add_argument("--bench-cmd", help="自定义加载命令（优先于 llama-bench）")
    p.add_argument("--proc-pattern", default=r"llama-bench|llama-server|llama-cli|llama",
                   help="采样时匹配的进程名（正则）")
    p.add_argument("--prompt", type=int, default=512)
    p.add_argument("--gen", type=int, default=128)
    p.add_argument("--interval", type=float, default=0.5)
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--load-only", action="store_true", help="只加载不 benchmark（无 llama-bench 时）")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("pressure-test", help="warn 级压力反应模拟（非证据）")
    p.add_argument("--level", default="warn", choices=("warn", "critical"))
    p.add_argument("--seconds", type=int, default=20)
    p.add_argument("--proc-pattern", default=r"llama")
    p.add_argument("--ledger", default=os.path.join(HERE, "evidence", "16gb_sim", "runs.jsonl"))
    p.set_defaults(func=cmd_pressure)

    p = sub.add_parser("check", help="校验 run 记录完整性")
    p.add_argument("--ledger", default=os.path.join(HERE, "evidence", "16gb_sim", "runs.jsonl"))
    p.set_defaults(func=cmd_check)

    a = ap.parse_args()
    sys.exit(a.func(a) or 0)


if __name__ == "__main__":
    main()

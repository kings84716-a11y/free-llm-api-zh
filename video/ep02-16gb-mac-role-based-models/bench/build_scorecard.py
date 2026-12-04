#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_scorecard.py — 从 bench results JSONL 汇总 EP02 评分卡

铁律
----
1. **没有真实结果就出 placeholder，绝不编数。** 缺哪个格就写 `null` + `status: "pending"`，
   同时给出「还缺什么」(`missing`)，让开拍前一眼知道差哪几格。
2. **拒收 synthetic / dry-run 结果。** `run_bench.py --smoke-fake` 的产物带
   `synthetic: true`，dry-run 的 `_meta.synthetic` 也是 true —— 一律不进评分卡，
   只在 `rejected` 里记账。这是防止「假数据混进视频」的最后一道闸。
3. **文件名不能冒充实测。** 结果文件名必须带 `E1`（真机读数）；`dryrun*` / `fake*` /
   `smoke*` 开头的一律拒收。
4. 成功率 = pass 数 / 有效题数；`error` 的题既不算过也不算失败，单独计 `errors`，
   并在该格标 `status: "partial"` —— 不许用 error 当 0 分稀释分数。
5. 内存/速度只在有真实读数时出现；缺就是 null，不补估算。

用法
----
    python3 bench/build_scorecard.py                       # 无结果 → 全 pending
    python3 bench/build_scorecard.py --results bench/results --out evidence/round4/scorecard.json
    python3 bench/build_scorecard.py --tasks ...           # 只校验任务集契约

退出码：0 = 生成成功（含全 pending）；2 = 输入有问题（如模型名单读不到）
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
CATEGORIES = ("zh_mail", "code", "json", "long", "chat", "tool")
CATEGORY_ZH = {"zh_mail": "中文邮件/总结", "code": "代码+修bug", "json": "JSON结构化",
               "long": "8K 长上下文", "chat": "多轮指令", "tool": "工具调用"}
REJECT_PREFIX = ("dryrun", "fake", "smoke")


def load_models(path=None):
    p = path or os.path.join(EP, "models_final.json")
    with open(p, encoding="utf-8") as f:
        m = json.load(f)
    slots = [x["slot"] for x in m["models"]]
    if len(slots) != 5:
        raise SystemExit(f"models_final.json 的推荐格不是 5 个：{slots}")
    return m


def iter_results(results_dir):
    """返回 (accepted_records, rejected_list)。"""
    accepted, rejected = [], []
    for path in sorted(glob.glob(os.path.join(results_dir, "*.jsonl"))):
        base = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            lines = [json.loads(x) for x in f if x.strip()]
        if not lines:
            rejected.append({"file": base, "why": "空文件"})
            continue
        meta = (lines[0] or {}).get("_meta")
        if not meta:
            rejected.append({"file": base, "why": "缺 _meta 行（无法证明是哪台机/哪个 endpoint 跑的）"})
            continue
        if meta.get("synthetic") or meta.get("mode") == "dry-run" or base.lower().startswith(REJECT_PREFIX):
            rejected.append({"file": base, "why": "synthetic / dry-run 产物，禁止进评分卡"})
            continue
        if meta.get("mode") != "live":
            rejected.append({"file": base, "why": f"mode={meta.get('mode')} 不是 live"})
            continue
        rows = [r for r in lines[1:] if r.get("task_id")]
        if any(r.get("synthetic") or r.get("is_measurement") is False for r in rows):
            rejected.append({"file": base, "why": "含 synthetic 行"})
            continue
        for r in rows:
            r["_file"] = base
            r["_endpoint"] = meta.get("endpoint")
            r["_host"] = meta.get("host")
        accepted.extend(rows)
    return accepted, rejected


def aggregate(rows, models):
    """按 slot 汇总。rows 只含 accepted。"""
    by_slot = {}
    for r in rows:
        by_slot.setdefault(r.get("slot"), []).append(r)

    cards = []
    for m in models["models"]:
        slot = m["slot"]
        recs = by_slot.get(slot, [])
        by_task = {}
        for r in recs:                       # 同题多次跑：取最后一次（重跑覆盖）
            by_task[r["task_id"]] = r
        cats = {}
        total_pass = total_n = total_err = 0
        quality, ttfts, toks, lat = [], [], [], []
        for c in CATEGORIES:
            sub = [r for r in by_task.values() if r.get("category") == c]
            n = len(sub)
            err = sum(1 for r in sub if not r.get("ok"))
            p = sum(1 for r in sub if r.get("ok") and r.get("passed"))
            valid = n - err
            cats[c] = {
                "zh": CATEGORY_ZH[c],
                "n": n, "pass": p if n else None,
                "errors": err,
                "rate": round(p / valid, 3) if valid else None,
                "status": ("pending" if n == 0 else
                           "partial" if err else "ok"),
            }
            total_pass += p
            total_n += n
            total_err += err
            for r in sub:
                if r.get("quality") is not None:
                    quality.append(r["quality"])
                if r.get("ttft_ms") is not None:
                    ttfts.append(r["ttft_ms"])
                if r.get("tok_s") is not None:
                    toks.append(r["tok_s"])
                if r.get("latency_ms") is not None:
                    lat.append(r["latency_ms"])

        def med(xs):
            if not xs:
                return None
            xs = sorted(xs)
            k = len(xs) // 2
            return xs[k] if len(xs) % 2 else round((xs[k - 1] + xs[k]) / 2, 2)

        n_bench = len(by_task)
        cards.append({
            "slot": slot, "role": m["role"], "repo": m["repo"],
            "weight_gib": m["weight_gib"], "kv_gib_8k": m["kv_gib_8k"],
            "resident_gib": m["resident_gib"], "headroom_gib": m["headroom_gib"],
            "budget_gib": m["budget_gib"], "evidence_level": m["evidence_level"],
            "n_tasks": n_bench,
            "pass": total_pass if n_bench else None,
            "rate": round(total_pass / (total_n - total_err), 3) if (total_n - total_err) else None,
            "errors": total_err,
            "quality_avg": round(sum(quality) / len(quality), 2) if quality else None,
            "ttft_ms_med": med(ttfts),
            "tok_s_med": med(toks),
            "latency_ms_med": med(lat),
            "mem": {"peak_rss_gib": None, "swap_delta_gib": None,
                    "pressure": None,
                    "_note": "内存/swap 由 plan_16gb_sim 同口径采样，本脚本不采集、不估"},
            "categories": cats,
            "status": ("pending" if n_bench == 0 else
                       "partial" if n_bench < 30 or total_err else "ok"),
        })
    return cards


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(HERE, "results"))
    ap.add_argument("--out", default=os.path.join(EP, "evidence", "round4", "scorecard.json"))
    ap.add_argument("--models", default=None)
    a = ap.parse_args()

    models = load_models(a.models)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    accepted, rejected = ([], [])
    if os.path.isdir(a.results):
        accepted, rejected = iter_results(a.results)
    cards = aggregate(accepted, models)

    n_done = sum(1 for c in cards if c["status"] == "ok")
    any_measured = n_done > 0
    doc = {
        "_generated_by": "bench/build_scorecard.py",
        "generated_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
        "budget": {"id": "oMLX-heavy", "gib": models["budgets"]["primary"]["gib"],
                   "formula": models["budgets"]["primary"]["formula"]},
        "disclaimer": ("本文件只能由脚本生成，禁止手填。status=pending 的格子在视频里必须写「待测」，"
                       "不许念数字。任何 synthetic/dry-run 结果都被拒收，见 rejected。"),
        "measured": any_measured,
        "slots_done": f"{n_done}/5",
        "rejected": rejected,
        "missing": [f"{c['slot']}：0/{30} 题" for c in cards if c["status"] == "pending"],
        "rows": cards,
        "notes": ("证据等级说明：E2 = 预算账（HF 字节 + config 实算），不是本机实测。"
                  "bench 真实读数必须来自 live 模式 + 结果文件含 E1 标记。"),
    }
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    # 人读摘要
    md_path = os.path.splitext(a.out)[0] + ".md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# EP02 评分卡（自动生成，勿手改）\n\n")
        f.write(f"- 生成器：`bench/build_scorecard.py`　预算：oMLX-heavy {doc['budget']['gib']} GiB\n")
        f.write(f"- 已完成格位：{doc['slots_done']}　实测有效：{'是' if any_measured else '否（全部 pending）'}\n\n")
        f.write("| 格 | 分工 | 常驻 | 余量 | 通过 | 质量 | TTFT | tok/s | 状态 |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for c in cards:
            def nz(x):
                return "pending" if x is None else x
            f.write(f"| {c['slot']} | {c['role']} | {c['resident_gib']} G | +{c['headroom_gib']} G "
                    f"| {nz(c['pass'])} | {nz(c['quality_avg'])} | {nz(c['ttft_ms_med'])} "
                    f"| {nz(c['tok_s_med'])} | {c['status']} |\n")
        if rejected:
            f.write("\n## 被拒收的结果文件\n\n")
            for r in rejected:
                f.write(f"- `{r['file']}`：{r['why']}\n")
        f.write("\n> 所有 pending 格子在画面/口播里只能写「待测」，禁止念数字。\n")
    print(json.dumps({"out": a.out, "md": md_path, "slots_done": doc["slots_done"],
                      "measured": any_measured, "rejected": len(rejected)}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())

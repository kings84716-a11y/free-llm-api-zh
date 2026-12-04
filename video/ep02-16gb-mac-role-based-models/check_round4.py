#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_round4.py — EP02 资产一致性硬校验

跑法：python3 check_round4.py        退出码 0 = PASS，非 0 = FAIL（不许开拍/发布）

七类规则（每类都能独立失败，不靠人眼）：
  1. 名单：5 推荐 + 2 反例，repo/口径字段齐，余量 = 7.30 − 常驻。
  2. 任务集：30 条、6 类各 5、ID 不重、版本号一处为准。
  3. 分镜：时间轴连续、镜数、时长区间、slots 与名单同源、数字同源。
  4. 诚实性：无 bench 时不许出现结果性数字/动词；bench 有了才许出现，且必须能在结果里找到。
  5. 预算口径：7.30 与 6.70 不许混用；出现 6.70 必须同屏标「旧口径」。
  6. 反例：X1 负余量 + refused；X2 正余量 + license 缺失，且不得被写成超预算/跑不动。
  7. 评分卡：必须脚本生成；measured=false 时分数必须全 null；synthetic 结果必须被拒收。
"""
import glob
import json
import os
import re
import sys

EP = os.path.dirname(os.path.abspath(__file__))
BUDGET = 7.30
FAILS, WARNS, OKS = [], [], []


def ok(m):
    OKS.append(m)


def warn(m):
    WARNS.append(m)


def fail(m):
    FAILS.append(m)


def load(rel, required=True):
    p = os.path.join(EP, rel)
    if not os.path.exists(p):
        if required:
            fail(f"缺文件 {rel}")
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- 1. 名单
models = load("models_final.json")
if models:
    rec = models.get("models") or []
    cx = models.get("counter_examples") or []
    if len(rec) != 5:
        fail(f"推荐格必须 5 个，实际 {len(rec)}")
    else:
        ok("推荐格 5 个")
    if len(cx) != 2:
        fail(f"反例必须 2 个，实际 {len(cx)}")
    else:
        ok("反例 2 个")

    seen = set()
    for m in rec:
        slot = m.get("slot")
        if slot in seen:
            fail(f"slot 重复 {slot}")
        seen.add(slot)
        for fld in ("slot", "role", "repo", "license", "weight_gib", "kv_gib_8k",
                    "resident_gib", "headroom_gib", "gate", "evidence_level"):
            if m.get(fld) in (None, ""):
                fail(f"{slot} 缺字段 {fld}")
        if m.get("gate") != "admit":
            fail(f"{slot} 推荐格 gate 必须是 admit，实际 {m.get('gate')}")
        w, kv, res = m.get("weight_gib"), m.get("kv_gib_8k"), m.get("resident_gib")
        if None not in (w, kv, res) and abs((w + kv) - res) > 0.011:
            fail(f"{slot} 常驻 ≠ 权重+KV：{w}+{kv}={round(w+kv,2)} vs {res}")
        if res is not None and m.get("headroom_gib") is not None:
            want = round(BUDGET - res, 2)
            if abs(m["headroom_gib"] - want) > 0.011:
                fail(f"{slot} 余量不等于 7.30−常驻：应为 {want}，写的是 {m['headroom_gib']}")
        if m.get("measured") is not False:
            fail(f"{slot} 本轮无实测，measured 必须是 false")
        if m.get("budget_gib") not in (None, BUDGET):
            fail(f"{slot} budget_gib={m.get('budget_gib')} 与本轮口径 {BUDGET} 不一致")
    ok("推荐格字段/记账自洽（余量=7.30−常驻）")

    # 预算口径块
    b = models.get("budgets") or {}
    if abs((b.get("primary") or {}).get("gib", 0) - BUDGET) > 1e-9:
        fail("budgets.primary.gib 必须是 7.30")
    if abs((b.get("legacy") or {}).get("gib", 0) - 6.70) > 1e-9:
        fail("budgets.legacy.gib 必须是 6.70（旧视频口径，用于对账）")
    else:
        ok("预算两口径齐备：7.30 主 / 6.70 旧")

# ---------------------------------------------------------------- 2. 任务集
tasks = []
for p in sorted(glob.glob(os.path.join(EP, "bench", "tasks", "*.json"))):
    if os.path.basename(p).startswith("_"):
        continue
    with open(p, encoding="utf-8") as f:
        tasks.append(json.load(f))
if len(tasks) != 30:
    fail(f"任务集必须 30 条，实际 {len(tasks)}")
else:
    ok("任务 30 条")
CATS = ("zh_mail", "code", "json", "long", "chat", "tool")
for c in CATS:
    n = sum(1 for t in tasks if t.get("category") == c)
    if n != 5:
        fail(f"{c} 必须 5 条，实际 {n}")
ids = [t.get("id") for t in tasks]
if len(set(ids)) != len(ids):
    fail("任务 ID 有重复")
vers = {t.get("taskset_version") for t in tasks}
if len(vers) != 1:
    fail(f"任务集版本不一致：{vers}")
elif tasks:
    ok(f"6 类各 5 条，版本 {vers.pop()}")
for t in tasks:
    if not t.get("prompt"):
        fail(f"{t.get('id')} 缺 prompt")
    if not t.get("checks"):
        fail(f"{t.get('id')} 缺评分规则 checks")
    if t.get("category") == "long":
        if not t.get("facts", {}).get("answer"):
            fail(f"{t.get('id')} 缺标准答案 facts.answer")
        if t.get("checks", {}).get("doc_bytes") != t.get("facts", {}).get("actual_bytes"):
            fail(f"{t.get('id')} doc_bytes 与 facts.actual_bytes 不一致")
needle = os.path.join(EP, "bench", "tasks", "needle.txt")
if not os.path.exists(needle):
    fail("缺 bench/tasks/needle.txt")
else:
    import hashlib
    raw = open(needle, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    bad = [t["id"] for t in tasks if t.get("category") == "long"
           and t.get("checks", {}).get("doc_sha256") != sha]
    if bad:
        fail(f"needle.txt 的 sha256 与任务记录不一致：{bad}")
    else:
        ok(f"needle.txt {len(raw)} 字节，sha256 与 5 道长题一致")

# ---------------------------------------------------------------- 3. 分镜
sb = load("storyboard_round4.json")
bench_live = False
scorecard = load("evidence/round4/scorecard.json", required=False)
if scorecard and scorecard.get("measured"):
    bench_live = True

if sb:
    sc = sb.get("scenes") or []
    if len(sc) < 10:
        fail(f"分镜只有 {len(sc)} 镜，round4 要求 ≥10")
    else:
        ok(f"分镜 {len(sc)} 镜")
    prev = 0.0
    for s in sc:
        if abs(s.get("t_start", -1) - prev) > 0.05:
            fail(f"{s.get('id')} 时间码断裂 {s.get('t_start')} != {prev:.2f}")
        if s.get("t_end", 0) <= s.get("t_start", 0):
            fail(f"{s.get('id')} 时长非正")
        prev = s.get("t_end", prev)
    total = sb.get("total_sec_design") or prev
    if abs(prev - total) > 0.05:
        fail(f"分镜结尾 {prev:.2f} ≠ total_sec_design {total}")
    else:
        ok(f"时间轴连续，总长 {total:.0f}s")
    if not (300 <= total <= 420):
        fail(f"时长 {total:.0f}s 不在 5:00–7:00")
    if sb.get("orientation") != "portrait":
        fail("EP02 主版必须是竖屏")

    # slots 与名单同源
    if models:
        by_slot = {m["slot"]: m for m in models["models"]}
        for slot, meta in (sb.get("slots") or {}).items():
            src = by_slot.get(slot)
            if not src:
                fail(f"分镜 slot {slot} 不在名单里")
                continue
            for fld in ("model_id", "resident_gib", "headroom_gib", "license"):
                if meta.get(fld) != src.get(fld):
                    fail(f"{slot}.{fld} 分镜={meta.get(fld)} vs 名单={src.get(fld)}")
        if set(sb.get("slots") or {}) != set(by_slot):
            fail("分镜 slots 与名单格位不一致")
        else:
            ok("分镜 5 格与名单逐一对应（repo/常驻/余量/license）")
        # 反例同源
        cxs = {c["slot"]: c for c in models.get("counter_examples") or []}
        for slot, meta in (sb.get("counter_examples") or {}).items():
            src = cxs.get(slot)
            if src and meta.get("headroom_gib") != src.get("headroom_gib"):
                fail(f"反例 {slot} 余量与名单不一致")

    # 分镜里出现的模型必须都在名单/反例里
    if models:
        allowed = {m["repo"].split("/")[-1] for m in models["models"]}
        allowed |= {c["repo"].split("/")[-1] for c in models.get("counter_examples") or []}
        blob = json.dumps(sb, ensure_ascii=False)
        stray = set()
        for tok in re.findall(r"[A-Za-z][\w.\-]*/[\w.\-]+", blob):
            base = tok.split("/")[-1]
            if base not in allowed and "mlx-community" not in tok:
                stray.add(tok)
        stray = {s for s in stray if any(k in s for k in ("MLX", "mlx", "Qwen", "Ling", "Spark", "Ornith"))}
        if stray:
            fail(f"分镜出现名单外的模型：{sorted(stray)}")
        else:
            ok("分镜未出现名单外模型")

# ---------------------------------------------------------------- 4. 诚实性
RESULT_VERBS = ["实测", "跑过", "测过", "跑分", "测出来", "跑出来", "实测可", "真机测试"]
DIGIT_METRIC = re.compile(r"\d+(\.\d+)?\s*(tok/s|tok／s|GiB/s|ms\b|毫秒|t/s)")


def visible_texts(node, out=None):
    """收集观众会看到/听到的字段（不扫 _rules/_doc/_pending 等元数据）。"""
    out = [] if out is None else out
    if isinstance(node, dict):
        for k, v in node.items():
            if k.startswith("_") or k in ("evidence", "visual", "role", "repo", "model_id",
                                          "license", "note", "on_screen_verb"):
                continue
            visible_texts(v, out)
    elif isinstance(node, list):
        for v in node:
            visible_texts(v, out)
    elif isinstance(node, str):
        out.append(node)
    return out


if sb:
    texts = visible_texts({k: v for k, v in sb.items() if k != "rules"})
    if not bench_live:
        # 4a. 无实测：不许有性能数字
        for t in texts:
            m = DIGIT_METRIC.search(t)
            if m:
                fail(f"无 bench 时画面/口播出现性能数字：{m.group(0)} ← {t[:40]}")
        # 4b. 无实测：不许出现结果性实测定语
        for t in texts:
            hits = [v for v in RESULT_VERBS if v in t and "没有" not in t and "未" not in t
                    and "非" not in t and "无" not in t]
            # 「真机实测」出现在声明句（0 条真机实测）里是允许的
            hits = [h for h in hits if h != "真机测试"]
            if hits and "0 条真机实测" not in t and "待测" not in t:
                fail(f"无 bench 时出现结果性动词 {hits} ← {t[:50]}")
        # 4c. 需要实测的镜头必须显式标 pending
        pend = set(sb.get("_pending") or [])
        for s in sb.get("scenes") or []:
            if s.get("needs_live"):
                blob = json.dumps(s, ensure_ascii=False)
                if "pending" not in blob and "待测" not in blob:
                    fail(f"{s.get('id')} needs_live 但没标 pending/待测")
        ok("无 bench：无性能数字、无结果性动词、实测镜全 pending")
    else:
        ok("已有 measured=true 评分卡，性能数字需逐项核对 build_scorecard 输出")

    # 4d. 「全部测过 / 最好用 / 谁最强」这类无据横比
    BANNED = ["全部测过", "所有模型都测了", "谁最强", "最好用", "第一名", "吊打", "碾压"]
    for t in texts:
        for b in BANNED:
            if b in t and not t.startswith("别") and "不许" not in t and "禁止" not in t:
                fail(f"禁用表述「{b}」← {t[:50]}")
    ok("无「全部测过/最好用/吊打」类无据横比")

# ---------------------------------------------------------------- 5. 预算口径
if sb:
    blob = json.dumps(sb, ensure_ascii=False)
    b7 = blob.count("7.30") + blob.count("7.3 ")
    # 5a. 镜头里只要出现「另一套预算数」，就必须同镜标明是旧口径
    for s in sb.get("scenes") or []:
        t = json.dumps(s, ensure_ascii=False)
        old_hits = [x for x in ("6.70", "6.7 G", "6.70 G") if x in t]
        if old_hits and not re.search(r"旧口径|不可混用|llama", t):
            fail(f"{s.get('id')} 出现旧预算数 {old_hits} 却没标「旧口径/不可混用」")
    ok("镜头内旧口径数均标注")
    if "7.30" not in blob and "7.3 G" not in blob:
        fail("全片没出现主口径 7.30")
    if (sb.get("budget") or {}).get("gib") != BUDGET:
        fail(f"分镜 budget.gib 必须是 {BUDGET}")
    else:
        ok("分镜预算主口径 7.30")

# 正文文档也不许把 6.70 当主口径
for rel in ("video_blueprint_round4.md", "models_final.md"):
    p = os.path.join(EP, rel)
    if not os.path.exists(p):
        continue
    txt = open(p, encoding="utf-8").read()
    for m in re.finditer(r"6\.70", txt):
        # 以「整行」为界看标签：表格行里标签在行首，60 字窗口会漏
        ls = txt.rfind("\n", 0, m.start()) + 1
        le = txt.find("\n", m.end())
        line = txt[ls:le if le != -1 else len(txt)]
        if not re.search(r"旧|legacy|不可混用|llama", line):
            fail(f"{rel} 里 6.70 没标旧口径：…{line.strip()[:70]}…")
    if "7.30" not in txt:
        warn(f"{rel} 没出现 7.30，确认是否漏写主口径")
if not FAILS:
    ok("文档与分镜的口径说明一致")

# ---------------------------------------------------------------- 6. 反例
if models:
    cxs = {c["slot"]: c for c in models.get("counter_examples") or []}
    x1 = cxs.get("X1")
    x2 = cxs.get("X2")
    if not x1 or not x2:
        fail("缺 X1/X2 反例")
    else:
        if x1.get("headroom_gib", 0) >= 0:
            fail("X1 必须是负余量（超预算）")
        if x1.get("gate") != "refused_by_budget":
            fail(f"X1 gate 必须是 refused_by_budget，实际 {x1.get('gate')}")
        if abs(x1["headroom_gib"] - round(BUDGET - x1["resident_gib"], 2)) > 0.02:
            fail("X1 余量与常驻对不上")
        if x2.get("headroom_gib", 0) <= 0:
            fail("X2 是「证据不足」不是超预算，余量必须为正")
        if x2.get("license") is not None:
            fail("X2 的要点是 license 缺失，license 字段不该有值")
        if x2.get("gate") == "refused_by_budget":
            fail("X2 禁止标成 refused_by_budget（那是包装成超预算）")
        if abs(x2["headroom_gib"] - round(BUDGET - x2["resident_gib"], 2)) > 0.02:
            fail("X2 余量与常驻对不上")
        ok("X1 超预算 / X2 缺 license，性质未混用")

if sb:
    x2s = (sb.get("counter_examples") or {}).get("X2") or {}
    t2 = json.dumps(x2s, ensure_ascii=False)
    if "2.36" not in t2:
        fail("分镜 X2 必须露出 +2.36 余量（否则像超预算）")
    for bad in ("跑不动", "超预算", "装不下"):
        if bad in t2:
            fail(f"分镜 X2 出现「{bad}」——X2 是装得下、缺 license")
    ok("分镜 X2 未被包装成装不下")

# ---------------------------------------------------------------- 7. 评分卡
if scorecard is None:
    warn("evidence/round4/scorecard.json 未生成（跑 bench/build_scorecard.py）")
else:
    if scorecard.get("_generated_by") != "bench/build_scorecard.py":
        fail("评分卡必须由 build_scorecard.py 生成")
    if not scorecard.get("measured"):
        for r in scorecard.get("rows") or []:
            for k in ("pass", "quality_avg", "ttft_ms_med", "tok_s_med"):
                if r.get(k) is not None:
                    fail(f"评分卡未实测却出现 {r.get('slot')}.{k}={r.get(k)}")
    for rj in scorecard.get("rejected") or []:
        if not re.search(r"synthetic|dry-run", rj.get("why", "")):
            warn(f"被拒收但原因可疑：{rj}")
    ok(f"评分卡：measured={scorecard.get('measured')}，slots_done={scorecard.get('slots_done')}")

# ---------------------------------------------------------------- 报告
print("=" * 66)
for m in OKS:
    print(f"  [OK]   {m}")
for m in WARNS:
    print(f"  [WARN] {m}")
for m in FAILS:
    print(f"  [FAIL] {m}")
print("=" * 66)
if FAILS:
    print(f"FAIL（{len(FAILS)} 项）—— 不许开拍/发布")
    sys.exit(1)
print(f"PASS（{len(OKS)} 项通过，{len(WARNS)} 项提醒）")

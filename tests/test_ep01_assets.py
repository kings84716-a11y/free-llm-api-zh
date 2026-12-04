#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 产出物一致性测试 —— 锁死「24GB 拍摄机按 16GB 预算守门」这条红线。

跑法:
    python3 tests/test_ep01_assets.py

覆盖:
 1. decision_tree.json 结构完整：36 分支 × 每分支 5 用途 × 候选结论齐全
 2. primary_tier == 16；16 档 = target_audience，24 档 = creator_host（不再是对照机）
 3. 所有判定结果必须落在 hwfit.VERDICTS 内，未知值一律报错
 4. 证据等级只许 E1_limited_budget_sim / E2 / E3（**不许出现 E1_measured**：没有 16GB 物理机）
 5. 决策树必须自带 budget_gate_16 / host_budget_sim_plan，口径是「预算 16、wired 12」
 6. storyboard 的 shot_status 只允许 to_build / needs_live；needs_live 必须能在素材清单找到
 7. 全片时长在 4–6 分钟之间；时间码连续不断裂
 8. 旁白里出现 tok/s 之类速度时，必须同场景带 evidence
 9. **全片不得出现「16GB 实测」类表述**；24GB 场景必须是「全余量」口径
10. 素材清单必须有 G1 闸门 / G2 预算内 / G3 24GB 全余量 / D 16GB 物理机缺口 + release_gate
11. guide / publish_kit / README 必须写清预算公式、受限实测与红线
12. 权重标签与字节必须一致（不再出现「Q4_K_M 却是 Q2 字节」这类错配）
"""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "video", "ep01-16gb-mac-model-selection")
sys.path.insert(0, os.path.join(ROOT, "model_lib"))
import hwfit  # noqa: E402

USES = ("chat_writing", "coding", "vision", "reasoning", "offline_privacy")
RAMS, CTXS = (16, 24, 32, 48), (4096, 8192, 32768)
BACKENDS = ("llama.cpp", "lmstudio", "mlx-lm")
LIVE_GROUPS = ("group_g1_budget_gate", "group_g2_measured_in_budget",
               "group_g3_24gb_full_headroom", "group_d_16gb_physical_gaps")

# 明确禁止的表述：把 24GB 机的守门结果说成 16GB 物理机实测
FORBIDDEN_CLAIMS = ("16GB 真机实测", "16GB实测", "16G 实测", "屏蔽成 16GB",
                    "模拟出 16GB", "假装 16GB", "把内存改成 16GB")


def _assertive_claims(text):
    """找出**断言式**的「16GB 实测」用法；否定式（不得说「…」、不是「…」、
    禁止、不等于）不算违规 —— 那些恰恰是我们要求写进去的红线说明。"""
    hits = []
    for phrase in FORBIDDEN_CLAIMS:
        for m in re.finditer(re.escape(phrase), text):
            ctx = text[max(0, m.start() - 48):m.start()]
            if re.search(r"(不得|不许|禁止|不要|不是|非|≠|不等于|别|避免|而不是|"
                         r"严禁|杜绝|勿|永不|绝不|仍为|尚无|暂无|没有|0 条|无|"
                         r"非|改口|升级为|才能|才可以|补齐后)", ctx[24:]) \
                    and not re.search(r"(我们|本期|这台|实测结果称|实测证明)", ctx[24:]):
                continue          # 否定 / "0 条" 语境
            if ctx.count("「") > ctx.count("」"):
                continue          # 引号内引用（禁止句里常写成「16GB 真机实测」）
            if re.match(r"(⇒|→)\s*$", ctx.strip()):
                continue
            hits.append(phrase)
    return hits


def load(name):
    with open(os.path.join(EP, name), encoding="utf-8") as f:
        return json.load(f) if name.endswith(".json") else f.read()


class TestDecisionTree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = load("evidence/decision_tree.json")

    def test_branch_coverage(self):
        seen = {(b["if"]["ram_gb"], b["if"]["ctx"], b["if"]["backend"]) for b in self.t["branches"]}
        want = {(r, c, be) for r in RAMS for c in CTXS for be in BACKENDS}
        self.assertEqual(seen, want, "决策树必须覆盖 4内存×3上下文×3后端")
        self.assertEqual(len(self.t["branches"]), 36)

    def test_every_branch_has_all_use_cases(self):
        for b in self.t["branches"]:
            for u in USES:
                self.assertIn(u, b["by_use_case"], f"{b['id']} 缺用途 {u}")
                self.assertIn("candidates", b["by_use_case"][u])

    def test_verdicts_are_valid(self):
        allowed = set(hwfit.VERDICTS) | {"not_applicable"}
        for b in self.t["branches"]:
            for m in b["all_models"]:
                self.assertIn(m["verdict"], allowed, f"{b['id']} 非法判定 {m['verdict']}")

    def test_no_physical_16gb_claim(self):
        """本期没有 16GB 物理机：任何 E1_measured 标注都是造假。"""
        for b in self.t["branches"]:
            for m in b["all_models"]:
                self.assertNotEqual(m["evidence"], "E1_measured",
                                    f"{b['id']}/{m['label']} 标了 E1_measured，但没有 16GB 物理机")
                self.assertIn(m["evidence"], set(hwfit.EVIDENCE_LEVELS),
                              f"{b['id']}/{m['label']} 证据等级不在白名单")
                self.assertTrue(m["needs_verify"], f"{b['id']}/{m['label']} 缺 needs_verify")

    def test_tier_roles(self):
        self.assertEqual(self.t["primary_tier"], 16, "第一期必须以 16GB 为决策基准")
        r16 = self.t["tier_roles"]["16"]
        r24 = self.t["tier_roles"]["24"]
        self.assertEqual(r16["role"], "target_audience")
        self.assertEqual(r24["role"], "creator_host", "24GB 不再是对照机，是拍摄机 + 预算试验台")
        self.assertIn("预算", r24["why"])
        self.assertIn("limited_budget_sim", json.dumps(r16, ensure_ascii=False))

    def test_budget_gate_block(self):
        bg = self.t["budget_gate_16"]
        self.assertIn("权重上限", bg["formula"])
        self.assertIn("12", bg["wired_gate"])       # 0.75×16
        # 只允许把 18 作为「错误示范」出现；正确公式必须是 0.75×16
        self.assertIn("0.75×16", bg["wired_gate"])
        self.assertNotIn("0.75×24", bg["wired_gate"].replace("按 24 算的 18GiB", ""))
        self.assertIn("E1_limited_budget_sim", bg["evidence_grades"])

    def test_host_budget_sim_plan(self):
        p = self.t["host_budget_sim_plan"]
        self.assertEqual(p["evidence_level"], "E1_limited_budget_sim")
        steps = " ".join(s["do"] for s in p["steps"])
        for need in ("collect", "gate", "run", "check"):
            self.assertIn(need, steps, f"测试流程缺 {need}")
        self.assertTrue(p["not_allowed"])

    def test_16gb_core_conclusions(self):
        """锁死 16GB/8K/llama.cpp 的核心结论，改模型要显式更新测试和稿子。"""
        b = next(x for x in self.t["branches"]
                 if x["if"] == {"ram_gb": 16, "ctx": 8192, "backend": "llama.cpp"})
        v = {m["label"]: m for m in b["all_models"]}
        self.assertEqual(v["4B Q4_K_M"]["verdict"], "smooth")
        self.assertEqual(v["8B Q4_K_M"]["verdict"], "ok_slow")
        self.assertAlmostEqual(v["4B Q4_K_M"]["margin_gib"], 4.75, places=2)
        # 14B/27B 的常用档在 16GB 上要么超预算、要么余量 <1GiB（装得下但不能当主力）
        self.assertIn(v["14B Q3_K_M"]["verdict"], ("demo", "offload_only", "no"))
        self.assertLess(v["14B Q3_K_M"]["margin_gib"], 1.0)
        self.assertIn(v["27B UD-IQ3_XXS"]["verdict"], ("offload_only", "no"))

    def test_label_matches_weight_bytes(self):
        """标签写 Q4_K_M，权重就不能是 Q2 的字节（历史上错配过）。"""
        for b in self.t["branches"]:
            for m in b["all_models"]:
                self.assertTrue(m["label"].endswith(m["quant"]),
                                f"{m['label']} 与 quant={m['quant']} 不一致")
                self.assertGreater(m["weight_gib"] or 0, 0.1, f"{m['label']} 权重缺失")

    def test_upgrade_delta_is_ledger_and_measured_differently(self):
        u = self.t["upgrade_delta_16_vs_24"]
        self.assertEqual(u["ctx"], 8192)
        self.assertEqual(u["backend"], "llama.cpp")
        self.assertIn("E2", u["evidence_16"])
        self.assertIn("limited_budget_sim", u["evidence_16"])
        self.assertIn("24GB", u["evidence_24"])
        for r in u["rows"]:
            self.assertEqual(r["upgraded"], r["v16"] != r["v24"])
        self.assertIn("27B UD-IQ3_XXS", u["upgraded_models"])

    def test_speed_sources_are_c_level(self):
        sr = self.t["speed_reference"]
        self.assertIn("社区", sr["label"])
        for s in sr["items"]:
            self.assertIsNotNone(s["tok_s"])
            hit = self.t["sources"].get(s["id"])
            self.assertIsNotNone(hit, f"{s['id']} 没有 URL 出处")
            self.assertTrue(hit["url"].startswith("http"))


class TestStoryboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sb = load("storyboard_vertical.json")
        cls.live = load("live_shot_list.json")

    def test_duration_in_range(self):
        total = self.sb["total_sec_measured"]
        self.assertGreaterEqual(total, 240, "少于 4 分钟")
        self.assertLessEqual(total, 360, "超过 6 分钟")

    def test_timeline_contiguous(self):
        prev = 0.0
        for s in self.sb["scenes"]:
            self.assertAlmostEqual(s["t_start"], prev, places=1, msg=f"{s['id']} 时间码断裂")
            self.assertGreater(s["t_end"], s["t_start"])
            prev = s["t_end"]
        self.assertAlmostEqual(prev, self.sb["total_sec_measured"], places=1)

    def test_shot_status_valid(self):
        for s in self.sb["scenes"]:
            self.assertIn(s["shot_status"], ("to_build", "needs_live"), s["id"])
            self.assertTrue(s["narration"].strip(), s["id"])

    def test_needs_live_traceable(self):
        have = set()
        for g in LIVE_GROUPS:
            for it in self.live[g]["items"]:
                for part in re.split(r"[/,]", it["scene"]):
                    have.add(part.strip())
        for s in self.sb["scenes"]:
            if s["shot_status"] == "needs_live":
                self.assertIn(s["id"], have,
                              f"{s['id']} 标 needs_live 但素材清单里找不到对应条目")

    def test_speed_mentions_have_evidence(self):
        pat = re.compile(r"token|每秒|tok/s")
        for s in self.sb["scenes"]:
            if pat.search(s["narration"]):
                self.assertTrue(s.get("evidence"), f"{s['id']} 提到速度但 evidence 为空")

    def test_no_forbidden_claims_anywhere(self):
        """全片（分镜/旁白/素材/发布包/指南/README）不许出现**断言式**的「16GB 实测」表述。"""
        blobs = {"storyboard": json.dumps(self.sb, ensure_ascii=False),
                 "live_shot_list": json.dumps(self.live, ensure_ascii=False),
                 "narration": load("narration_script.md"),
                 "publish_kit": load("publish_kit.md"),
                 "README": load("README.md"),
                 "guide": load("model_picker_guide.md")}
        for name, blob in blobs.items():
            hits = _assertive_claims(blob)
            self.assertFalse(hits, f"{name} 出现断言式禁止表述：{set(hits)}")

    def test_no_fake_measured_claim(self):
        """16GB 段落不许出现「我实测」类表述。"""
        for s in self.sb["scenes"]:
            if s.get("tier") == "16":
                for bad in ("我实测", "我在这台机器上测", "本机实测"):
                    self.assertNotIn(bad, s["narration"],
                                     f"{s['id']} 声称本机实测，但 16GB 没有 E1 数据")

    def test_info_bar_has_both_ram_numbers(self):
        blob = json.dumps(self.sb["info_bar"], ensure_ascii=False)
        self.assertIn("24GB", blob, "信息条必须写物理内存")
        self.assertIn("16GB", blob, "信息条必须写预算档")

    def test_24gb_scene_is_full_headroom(self):
        s = next(x for x in self.sb["scenes"] if x["id"] == "s14b_24gb_reference")
        self.assertEqual(s["tier"], "24")
        self.assertIn("二十四", s["narration"])
        self.assertIn("别照抄", s["narration"])
        self.assertIn("全余量", s["narration"])

    def test_hook_states_budget_approach(self):
        s = next(x for x in self.sb["scenes"] if x["id"] == "s01_hook")
        self.assertIn("十六", s["narration"])
        self.assertIn("当成十六", s["narration"])

    def test_budget_gate_scenes_present(self):
        ids = {s["id"] for s in self.sb["scenes"]}
        for need in ("s09_demo_intro", "s10_demo_table", "s11_demo_reject"):
            self.assertIn(need, ids, f"缺预算闸门场景 {need}")


class TestLiveShotList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = load("live_shot_list.json")

    def test_groups_by_evidence_role(self):
        """素材清单按证据角色分组：G1 闸门 / G2 预算内 / G3 24GB 全余量 / D 16GB 缺口。"""
        self.assertIn("16GB", self.live["group_g1_budget_gate"]["label"])
        self.assertIn("预算", self.live["group_g2_measured_in_budget"]["label"])
        self.assertIn("24GB", self.live["group_g3_24gb_full_headroom"]["label"])
        d = self.live["group_d_16gb_physical_gaps"]
        self.assertIn("16GB", d["label"])
        self.assertIn("MISSING", json.dumps(d, ensure_ascii=False))

    def test_g1_has_reject_item(self):
        titles = " ".join(i["title"] for i in self.live["group_g1_budget_gate"]["items"])
        self.assertIn("拒绝", titles, "G1 组必须有「闸门拒绝加载」的素材")

    def test_g3_explicitly_not_16gb(self):
        g3 = self.live["group_g3_24gb_full_headroom"]
        self.assertIn("不是 16GB", g3["label"] + " " + g3["note"])
        for it in g3["items"]:
            self.assertIn("24GB", json.dumps(it, ensure_ascii=False))

    def test_release_gate_exists(self):
        gate = self.live["release_gate"]
        self.assertTrue(gate["conditions"])
        joined = " ".join(gate["forbidden"])
        for needle in ("16GB", "24GB", "压力模拟"):
            self.assertIn(needle, joined, f"release_gate.forbidden 缺 {needle}")
        self.assertIn("闸门拒绝", " ".join(gate["conditions"]))

    def test_every_item_has_evidence_label(self):
        for g in LIVE_GROUPS:
            for it in self.live[g]["items"]:
                self.assertTrue(it.get("evidence"), f"{it['id']} 缺证据等级")

    def test_evidence_levels_declared(self):
        lv = self.live["_evidence_levels"]
        for k in ("E1_measured", "E1_limited_budget_sim", "E2_config_file"):
            self.assertIn(k, lv)


class TestGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = load("model_picker_guide.md")
        cls.kit = load("publish_kit.md")
        cls.readme = load("README.md")

    def test_has_five_steps(self):
        for n in ("第 1 步", "第 2 步", "第 3 步", "第 4 步", "第 5 步"):
            self.assertIn(n, self.md)

    def test_has_checklist(self):
        self.assertIn("检查清单", self.md)
        self.assertIn("sysctl -n hw.memsize", self.md)
        self.assertIn("memory_pressure", self.md)
        self.assertIn("budget_gate.py", self.md)

    def test_tier_policy_present(self):
        self.assertIn("目标观众", self.md)
        self.assertIn("拍摄机", self.md)
        self.assertIn("拍摄机", self.readme)

    def test_budget_formula_present(self):
        for para in (self.md, self.readme):
            self.assertIn("权重上限", para)
            self.assertRegex(para, r"6\.70|6\.7 GiB")

    def test_cannot_do_is_honest(self):
        """必须写清 macOS 不能硬性限制进程内存。"""
        for doc in (self.md, self.readme):
            self.assertIn("cgroups", doc)
            self.assertIn("ulimit", doc)

    def test_evidence_levels_documented(self):
        self.assertIn("E1_limited_budget_sim", self.md)
        self.assertIn("E1_limited_budget_sim", self.readme)
        self.assertIn("受限实测", self.kit)

    def test_publish_kit_no_fake_measured(self):
        hits = _assertive_claims(self.kit)
        self.assertFalse(hits, f"发布包出现断言式禁止表述：{hits}")
        self.assertIn("受限实测", self.kit)

    def test_no_unsourced_speed(self):
        r"""出现具体速度数字（tok/s 前带数值）的行必须同行有出处标记。"""
        pat = re.compile(r"\d+(?:\.\d+)?\s*(?:-|–|~)?\s*\d*\s*tok/s")
        for line in self.md.splitlines():
            if pat.search(line) and line.startswith("|"):
                self.assertRegex(line, r"C\d|Z\d|社区|估算|判定|来源|—",
                                 f"无出处的速度行: {line[:60]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

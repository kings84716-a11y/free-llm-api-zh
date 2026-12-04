#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 产出物一致性测试 —— 锁死「16GB 是基准、24GB 只是对照」这条红线。

跑法:
    python3 tests/test_ep01_assets.py

覆盖:
 1. decision_tree.json 结构完整：36 分支 × 每分支 5 用途 × 候选结论齐全
 2. primary_tier == 16；16GB 被标为 target_audience，24GB 被标为 creator_reference
 3. 所有判定结果必须落在 hwfit.VERDICTS 内，未知值一律报错
 4. 每个候选都带证据等级 + needs_verify，且**不允许出现 E1**（还没有 16GB 真机数据）
 5. storyboard 的 shot_status 只允许 to_build / needs_live；needs_live 必须能在素材清单找到
 6. 全片时长在 4–6 分钟之间；时间码连续不断裂
 7. 旁白里出现 tok/s 之类速度时，必须同场景带 evidence；带「实测」字样必须带出处
 8. 24GB 场景必须显式标 24；16GB 场景不得出现「24GB 实测」式表述
 9. 素材清单 A 组标 24GB、B 组标 16GB 缺口，且 release_gate 红线存在
10. model_picker_guide.md 存在 5 步 + 检查清单，且不出现被禁的「实测」误用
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

    def test_no_e1_without_measurement(self):
        """本期 16GB 无真机数据：任何 E1 标注都是造假。"""
        for b in self.t["branches"]:
            for m in b["all_models"]:
                self.assertNotEqual(m["evidence"], "E1_measured",
                                    f"{b['id']}/{m['label']} 标了 E1，但没有 bench 记录")
                self.assertTrue(m["needs_verify"], f"{b['id']}/{m['label']} 缺 needs_verify")

    def test_tier_roles(self):
        self.assertEqual(self.t["primary_tier"], 16, "第一期必须以 16GB 为决策基准")
        self.assertEqual(self.t["tier_roles"]["16"]["role"], "target_audience")
        self.assertEqual(self.t["tier_roles"]["24"]["role"], "creator_reference")

    def test_16gb_core_conclusions(self):
        """锁死 16GB/8K/llama.cpp 的核心结论，改了模型要显式更新测试和稿子。"""
        b = next(x for x in self.t["branches"]
                 if x["if"] == {"ram_gb": 16, "ctx": 8192, "backend": "llama.cpp"})
        v = {m["label"]: m["verdict"] for m in b["all_models"]}
        self.assertEqual(v.get("4B Q4_K_M"), "smooth")
        self.assertEqual(v.get("8B Q4_K_M"), "ok_slow")
        self.assertEqual(v.get("27B UD-IQ3_XXS"), "demo")
        # 余量必须在合理区间，防止预算口径被悄悄改
        m4 = next(m for m in b["all_models"] if m["label"] == "4B Q4_K_M")
        self.assertAlmostEqual(m4["margin_gib"], 4.75, places=2)

    def test_upgrade_delta_is_real(self):
        """16→24GB 跃迁表必须只统计真实发生的档位变化。"""
        u = self.t["upgrade_delta_16_vs_24"]
        self.assertEqual(u["ctx"], 8192)
        self.assertEqual(u["backend"], "llama.cpp")
        for r in u["rows"]:
            self.assertEqual(r["upgraded"], r["v16"] != r["v24"])
            self.assertIn("E2", r["evidence_16"])
        self.assertIn("27B UD-IQ3_XXS", u["upgraded_models"])

    def test_speed_sources_are_c_level(self):
        sr = self.t["speed_reference"]
        self.assertIn("社区", sr["label"])
        for s in sr["items"]:
            self.assertIsNotNone(s["tok_s"])
        # 每条速度都能追到 URL
        for s in sr["items"]:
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
            self.assertAlmostEqual(s["t_start"], prev, places=1,
                                   msg=f"{s['id']} 时间码断裂")
            self.assertGreater(s["t_end"], s["t_start"])
            prev = s["t_end"]
        self.assertAlmostEqual(prev, self.sb["total_sec_measured"], places=1)

    def test_shot_status_valid(self):
        for s in self.sb["scenes"]:
            self.assertIn(s["shot_status"], ("to_build", "needs_live"), s["id"])
            self.assertTrue(s["narration"].strip(), s["id"])

    def test_needs_live_traceable(self):
        have = set()
        for g in ("group_a_24gb_shootable", "group_b_16gb_gaps"):
            for it in self.live[g]["items"]:
                for part in re.split(r"[/,]", it["scene"]):
                    have.add(part.strip())
        for s in self.sb["scenes"]:
            if s["shot_status"] == "needs_live":
                self.assertIn(s["id"], have,
                              f"{s['id']} 标 needs_live 但素材清单里找不到对应条目")

    def test_speed_mentions_have_evidence(self):
        """任何含 token/每秒 的旁白都必须带出处字段。"""
        pat = re.compile(r"token|每秒|tok/s")
        for s in self.sb["scenes"]:
            if pat.search(s["narration"]):
                self.assertTrue(s.get("evidence"),
                                f"{s['id']} 提到速度但 evidence 为空")

    def test_no_fake_measured_claim(self):
        """16GB 段落不许出现「我实测」类表述。"""
        for s in self.sb["scenes"]:
            if s.get("tier") == "16":
                for bad in ("我实测", "我在这台机器上测", "本机实测"):
                    self.assertNotIn(bad, s["narration"],
                                     f"{s['id']} 声称本机实测，但 16GB 没有 E1 数据")

    def test_24gb_scene_is_labeled(self):
        s = next(x for x in self.sb["scenes"] if x["id"] == "s14b_24gb_reference")
        self.assertEqual(s["tier"], "24")
        self.assertIn("二十四", s["narration"])
        self.assertIn("别照抄", s["narration"])

    def test_hook_mentions_16gb_baseline(self):
        s = next(x for x in self.sb["scenes"] if x["id"] == "s01_hook")
        self.assertIn("十六", s["narration"])


class TestLiveShotList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.live = load("live_shot_list.json")

    def test_groups_split_by_tier(self):
        a = self.live["group_a_24gb_shootable"]
        b = self.live["group_b_16gb_gaps"]
        self.assertIn("24GB", a["label"])
        self.assertIn("16GB", b["label"])
        self.assertEqual(b["status"], "MISSING")

    def test_release_gate_exists(self):
        gate = self.live["release_gate"]
        self.assertTrue(gate["conditions"])
        joined = " ".join(gate["forbidden"])
        self.assertIn("24GB", joined)
        self.assertIn("16GB", joined)

    def test_every_item_has_evidence_label(self):
        for it in self.live["group_a_24gb_shootable"]["items"]:
            self.assertIn("evidence", it, f"{it['id']} 缺证据等级")
            self.assertIn("24", str(it["evidence"]) + it["id"])


class TestGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md = load("model_picker_guide.md")

    def test_has_five_steps(self):
        for n in ("第 1 步", "第 2 步", "第 3 步", "第 4 步", "第 5 步"):
            self.assertIn(n, self.md)

    def test_has_checklist(self):
        self.assertIn("检查清单", self.md)
        self.assertIn("sysctl -n hw.memsize", self.md)
        self.assertIn("memory_pressure", self.md)

    def test_tier_policy_present(self):
        self.assertIn("目标观众", self.md)
        self.assertIn("创作者实测机", self.md)

    def test_no_unsourced_speed(self):
        r"""出现具体速度数字（tok/s 前带数值）的行必须同行有出处标记。"""
        pat = re.compile(r"\d+(?:\.\d+)?\s*(?:-|–|~)?\s*\d*\s*tok/s")
        for line in self.md.splitlines():
            if pat.search(line) and line.startswith("|"):
                self.assertRegex(line, r"C\d|Z\d|社区|估算|判定|来源|—",
                                 f"无出处的速度行: {line[:60]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

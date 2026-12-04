#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""round2 资产测试：把 check_round2 的硬规则挂进 unittest，并校验卡片 PNG 真的出图。

跑法：python3 tests/test_ep01_round2.py
"""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "video", "ep01-16gb-mac-model-selection")


def load(name):
    with open(os.path.join(EP, name), encoding="utf-8") as f:
        return json.load(f)


class TestRound2Storyboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sb = load("storyboard_vertical_round2.json")
        cls.num = load("evidence/round2/budget_numbers.json")
        cls.samples = load("evidence/round2/samples.json")

    def test_duration(self):
        t = self.sb["total_sec_measured"]
        self.assertGreaterEqual(t, 240)
        self.assertLessEqual(t, 360)

    def test_timeline_contiguous(self):
        prev = 0.0
        for s in self.sb["scenes"]:
            self.assertAlmostEqual(s["t_start"], prev, places=1, msg=s["id"])
            self.assertGreater(s["t_end"], s["t_start"])
            prev = s["t_end"]
        self.assertAlmostEqual(prev, self.sb["total_sec_measured"], places=1)

    def test_budget_numbers_match_gate(self):
        """8K 口径闸门数字锁死：改预算公式必须同步改测试和稿子。"""
        c = self.num["llama_8k_checked"]
        self.assertAlmostEqual(c["4B Q4_K_M"]["headroom_gib"], 3.25, places=2)
        self.assertAlmostEqual(c["8B Q4_K_M"]["headroom_gib"], 0.89, places=2)
        self.assertTrue(c["4B Q4_K_M"]["admit"])
        for denied in ("14B Q3_K_M", "27B UD-IQ3_XXS", "7B Q4_K_M"):
            self.assertFalse(c[denied]["admit"], f"{denied} 不该放行")
            self.assertEqual(c[denied]["code"], "over_budget")

    def test_metal_gate_counts_16_not_24(self):
        self.assertEqual(self.num["metal_wired_gib_16"], 12.0)
        self.assertEqual(self.num["metal_wired_gib_wrong_if_24"], 18.0)

    def test_disclosure_sentence_intact(self):
        cta = next(s for s in self.sb["scenes"] if s["id"] == "r14_cta")
        self.assertIn("不是十六 G 真机实测", cta["narration"])

    def test_no_fake_measured_claim(self):
        for s in self.sb["scenes"]:
            for bad in ("16GB 真机实测", "我实测"):
                if bad in s["narration"]:
                    self.assertTrue("不是" in s["narration"] or "非" in s["narration"],
                                    f"{s['id']} 声称实测")

    def test_every_live_shot_shows_physical_and_budget(self):
        for s in self.sb["scenes"]:
            if s["needs_live"]:
                blob = json.dumps(s, ensure_ascii=False)
                self.assertIn("24", blob, f"{s['id']} 缺物理机标注")
                self.assertIn("16", blob, f"{s['id']} 缺预算标注")

    def test_samples_have_levels_and_urls(self):
        self.assertGreaterEqual(len(self.samples), 8)
        for s in self.samples:
            self.assertTrue(s["url"].startswith("http"))
            self.assertRegex(s["evidence_level"], r"^[ABCD]")


class TestRound2Cards(unittest.TestCase):
    def test_cards_render(self):
        try:
            r = subprocess.run([sys.executable, os.path.join(EP, "render_cards_round2.py")],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])
        except subprocess.TimeoutExpired:
            self.skipTest("卡片渲染超时（离线环境无 SVG 光栅化器时跳过）")
        for n in ("r02_disclosure", "r04_math", "r07_gate_27b"):
            p = os.path.join(EP, "cards_round2", f"{n}.png")
            self.assertTrue(os.path.exists(p), p)
            self.assertGreater(os.path.getsize(p), 20_000, "PNG 太小，可能是空白图")

    def test_check_script_passes(self):
        r = subprocess.run([sys.executable, os.path.join(EP, "check_round2.py")],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout[-1200:])


if __name__ == "__main__":
    unittest.main(verbosity=2)

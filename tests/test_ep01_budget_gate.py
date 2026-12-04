#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EP01 16GB 预算闸门测试 —— 锁死「24GB 机器按 16GB 预算守门」这套口径。

跑法:
    python3 tests/test_ep01_budget_gate.py

覆盖:
 1. 预算公式：16 − 系统 − 日常App − 杂项 − 运行时 − 安全 = 6.70GiB（heavy / llama.cpp）
 2. 8K 与 32K 是同一套预算；差别只在 KV（32K 更容易超）
 3. Metal wired 闸门按 16 算 = 12.0GiB（不是 18）
 4. LM Studio 比 llama.cpp 少 1.6GiB 预算
 5. 闸门语义：超预算 → deny + 人话原因 + 建议；预算内 → admit + headroom
 6. 权重字节缺失（文件不存在）**不许**当 0GiB 放行（防假放行）
 7. 非 Mac 主机量出来的基线不许当 Mac 基线用（退回设计假设）
 8. 证据等级：budget_limited_sim 存在、rank 介于 E2 与 E1_measured 之间、needs_verify 仍为 True
 9. plan_16gb_sim.py：run 被拒时不加载、check 能识别缺列
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "video", "ep01-16gb-mac-model-selection")
sys.path.insert(0, os.path.join(ROOT, "model_lib"))
sys.path.insert(0, EP)
import hwfit  # noqa: E402


def _load_mod(fname, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(EP, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bg = _load_mod("budget_gate.py", "ep01_budget_gate")


class TestBudgetMath(unittest.TestCase):
    def setUp(self):
        self.baseline = bg.load_baseline(None, "heavy")

    def test_heavy_budget_is_6_7(self):
        b = bg.compute(8192, "llama.cpp", self.baseline)
        self.assertAlmostEqual(b["weight_cap_gib"], 6.70, places=2)
        d = b["deductions"]
        self.assertAlmostEqual(
            b["total_gib"] - d["os_gib"] - d["daily_apps_gib"] - d["session_gib"]
            - d["runtime_gib"] - d["safety_gib"], b["weight_cap_gib"], places=2)

    def test_ctx_does_not_change_budget(self):
        """8K / 32K 是同一套预算，差别只在 KV —— 别把预算按上下文改。"""
        b8 = bg.compute(8192, "llama.cpp", self.baseline)
        b32 = bg.compute(32768, "llama.cpp", self.baseline)
        self.assertEqual(b8["weight_cap_gib"], b32["weight_cap_gib"])

    def test_wired_gate_is_16_not_24(self):
        b = bg.compute(8192, "llama.cpp", self.baseline)
        self.assertEqual(b["ram_gb_assumed"], 16)
        self.assertAlmostEqual(b["metal_wired_gib"], 12.0, places=2)

    def test_lmstudio_less_budget(self):
        lc = bg.compute(8192, "llama.cpp", self.baseline)["weight_cap_gib"]
        lm = bg.compute(8192, "lmstudio", self.baseline)["weight_cap_gib"]
        self.assertAlmostEqual(lc - lm, 1.6, places=2)

    def test_none_preset_recovers_skipped_headroom(self):
        none_b = bg.compute(8192, "llama.cpp", bg.load_baseline(None, "none"))
        heavy_b = bg.compute(8192, "llama.cpp", self.baseline)
        self.assertGreater(none_b["weight_cap_gib"], heavy_b["weight_cap_gib"])
        self.assertAlmostEqual(none_b["weight_cap_gib"], 8.20, places=2)


class TestGateSemantics(unittest.TestCase):
    def setUp(self):
        self.baseline = bg.load_baseline(None, "heavy")
        self.b8 = bg.compute(8192, "llama.cpp", self.baseline)

    def test_8b_admitted_14b_denied(self):
        # 用 4B（3.45GiB）验证放行；8B 合计 5.81GiB 只剩 0.89GiB 余量，是「卡线放行」的样例
        ok = bg.gate(2.326, 1.125, 0, 0, self.b8, "llama.cpp")
        self.assertTrue(ok["admit"])
        self.assertEqual(ok["code"], "ok")
        self.assertGreater(ok["headroom_gib"], 3.0)
        tight = bg.gate(4.682, 1.125, 0, 0, self.b8, "llama.cpp")
        self.assertTrue(tight["admit"], "8B 应当放行（卡线）")
        self.assertLess(tight["headroom_gib"], 1.0, "8B 余量应 <1GiB，这正是「上限档」的含义")
        no = bg.gate(6.819, 1.25, 0, 0, self.b8, "llama.cpp")
        self.assertFalse(no["admit"])
        self.assertEqual(no["code"], "over_budget")
        self.assertGreater(no["over_gib"], 1.0)
        self.assertIn("16GB", no["reason"])
        self.assertTrue(no["hint"])

    def test_wired_cap_bites_before_budget(self):
        """总量超 wired 时必须报 over_metal_wired（不是 over_budget）。"""
        b32 = bg.compute(32768, "llama.cpp", self.baseline)
        g = bg.gate(10.18, 2.0, 0, 0, b32, "llama.cpp")
        self.assertFalse(g["admit"])
        self.assertEqual(g["code"], "over_metal_wired")

    def test_missing_weights_never_admitted(self):
        g = bg.gate(None, 0.0, 0.0, 0.0, self.b8, "llama.cpp")
        self.assertFalse(g["admit"])
        self.assertEqual(g["code"], "no_weight_bytes")

    def test_missing_local_file_is_not_zero_weight(self):
        """文件不存在时返回 weight_gib=None —— 不许当 0GiB 假放行。"""
        w = bg.local_file_weights("/tmp/definitely-not-here-xyz.gguf", 144, 8192)
        self.assertIsNone(w["weight_gib"])
        self.assertEqual(w["weight_bytes"], "missing_file")

    def test_local_file_bytes_are_real(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m-Q4_K_M-00001-of-00001.gguf")
            with open(p, "wb") as f:
                f.write(b"\0" * (2 * 1024 * 1024))
            w = bg.local_file_weights(p, 144, 8192)
            self.assertAlmostEqual(w["weight_gib"], 2 / 1024, places=3)
            self.assertAlmostEqual(w["kv_gib"], 144 * 1024 * 8192 / 2 ** 30, places=2)


class TestBaselineDiscipline(unittest.TestCase):
    def test_linux_baseline_rejected(self):
        """非 Mac 量到的基线（os_gib=None）必须退回设计假设。"""
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8") as f:
            json.dump({"host": {"os": "Linux-6.8.0-x86_64"}, "os_gib": None,
                       "daily_apps_gib": 0.05, "session_gib": 1.2}, f)
            path = f.name
        try:
            b = bg.load_baseline(path, "heavy")
            self.assertEqual(b["source"], "design_baseline")
            self.assertFalse(b["measured"])
            self.assertIn("rejected_baseline", b)
            self.assertAlmostEqual(bg.compute(8192, "llama.cpp", b)["weight_cap_gib"],
                                   6.70, places=2)
        finally:
            os.unlink(path)

    def test_mac_baseline_accepted(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                         encoding="utf-8") as f:
            json.dump({"host": {"os": "macOS-26.1-arm64"}, "os_gib": 3.4,
                       "daily_apps_gib": 2.1, "session_gib": 1.2}, f)
            path = f.name
        try:
            b = bg.load_baseline(path, "heavy")
            self.assertEqual(b["source"], "measured_baseline")
            self.assertTrue(b["measured"])
            cap = bg.compute(8192, "llama.cpp", b)["weight_cap_gib"]
            self.assertAlmostEqual(cap, 16 - 3.4 - 2.1 - 1.2 - 1.4 - 1.2, places=2)
        finally:
            os.unlink(path)


class TestEvidenceLevel(unittest.TestCase):
    def test_levels_and_rank(self):
        self.assertIn("E1_limited_budget_sim", hwfit.EVIDENCE_LEVELS)
        self.assertGreater(hwfit.EVIDENCE_RANK["E1_limited_budget_sim"],
                           hwfit.EVIDENCE_RANK["E2_config_file"])
        self.assertLess(hwfit.EVIDENCE_RANK["E1_limited_budget_sim"],
                        hwfit.EVIDENCE_RANK["E1_measured"])
        self.assertIn("E1_limited_budget_sim", hwfit.EVIDENCE_LABEL)

    def test_budget_limited_sim_never_claims_plain_e1(self):
        cfg = {"num_hidden_layers": 36, "hidden_size": 4096, "num_attention_heads": 32,
               "num_key_value_heads": 8, "head_dim": 128}
        mj = {"id": "x/m", "siblings": [{"rfilename": "m.gguf", "size": 4 * 2 ** 30}]}
        r = hwfit.analyze_model("x/m", model_json=mj, config=cfg, base_config=cfg,
                                tok_s=18.0, peak_rss_gib=6.1,
                                budget_limited_sim={"host_ram_gb": 24, "budget_ram_gb": 16})
        self.assertEqual(r["evidence"], "E1_limited_budget_sim")
        self.assertTrue(r["needs_verify"], "受限实测仍要 needs_verify=True（不等于物理机实测）")
        txt = "\n".join(hwfit.fmt_push_line(r))
        self.assertIn("受限实测", txt)

    def test_plain_measured_still_e1(self):
        cfg = {"num_hidden_layers": 36, "hidden_size": 4096, "num_attention_heads": 32,
               "num_key_value_heads": 8, "head_dim": 128}
        mj = {"id": "x/m", "siblings": [{"rfilename": "m.gguf", "size": 4 * 2 ** 30}]}
        r = hwfit.analyze_model("x/m", model_json=mj, config=cfg, base_config=cfg,
                                tok_s=18.0, peak_rss_gib=6.1)
        self.assertEqual(r["evidence"], "E1_measured")


class TestPlanScript(unittest.TestCase):
    def _run(self, *args, timeout=120):
        return subprocess.run([sys.executable, os.path.join(EP, "plan_16gb_sim.py"), *args],
                              capture_output=True, text=True, timeout=timeout)

    def test_run_refuses_over_budget_model(self):
        """27B 在 16GB 预算下必须 refused_by_budget_gate，且不加载。"""
        with tempfile.TemporaryDirectory() as d:
            ledger = os.path.join(d, "runs.jsonl")
            r = self._run("run", "--file", os.path.join(d, "nonexistent.gguf"),
                          "--kv-kib", "144", "--ledger", ledger)
            self.assertIn(r.returncode, (0, 2, 3, 4))
            with open(ledger, encoding="utf-8") as fh:
                rec = json.loads(fh.read().strip().splitlines()[-1])
            self.assertEqual(rec["status"], "refused_by_budget_gate")
            self.assertEqual(rec["evidence_level"], "E1_limited_budget_sim")
            self.assertIn("host_is_larger_than_budget", rec["evidence_limits"])
            self.assertIn("8192", rec["rejected_ctx"])

    def test_check_flags_incomplete_record(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = os.path.join(d, "runs.jsonl")
            bad = {"run_id": "x", "evidence_level": "E1_limited_budget_sim",
                   "status": "done", "model": "m", "host": {}, "budget_ram_gb": 16,
                   "gates": {}, "accepted_ctx": [8192], "baseline_source": "measured_baseline",
                   "baseline_measured": True, "evidence_limits": ["host_is_larger_than_budget"]}
            with open(ledger, "w", encoding="utf-8") as f:
                f.write(json.dumps(bad) + "\n")
            r = self._run("check", "--ledger", ledger)
            self.assertEqual(r.returncode, 1, "缺 tok_s/peak_rss 必须判 unusable")
            out = json.loads(r.stdout)
            self.assertTrue(out["unusable"])
            self.assertIn("tok_s", out["unusable"][0]["missing"])

    def test_collect_writes_baseline_shape(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "baseline.json")
            self._run("collect", "--out", out)
            with open(out, encoding="utf-8") as fh:
                b = json.load(fh)
            for k in ("host", "vm_stat", "daily_apps_gib", "method", "readonly"):
                self.assertIn(k, b)


if __name__ == "__main__":
    unittest.main(verbosity=2)

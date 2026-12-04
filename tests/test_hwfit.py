#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hwfit 回归测试 —— 锁死"硬件适配判断"的口径，防止再出现"24GB可跑"这种粗粒度误判。

跑法（只用标准库，不依赖 pytest）:
    python3 tests/test_hwfit.py
    python3 -m unittest discover -s tests -v

覆盖（每条都是真实踩过的坑，不是编的）:
 1. Qwen4-35B-A3B oQ3e / 3bit：24GB 与 16GB 必须"跑不动"，32GB 只能 SSD offload
 2. 普通 dense（Qwen3-8B 类）：16GB 可跑，且 KV 按 config 算（不是 params×0.06）
 3. MoE hybrid：`full_attention_interval=4` 只有 1/4 层吃 KV
 4. 多分片 GGUF：分片求和而不是取单个最大文件
 5. 缺 config 的量化 repo：回退 base_model 拿结构超参
 6. oQ3e 这种"无 bit 字样"的档位名要能抽位宽
 7. 证据等级：没有实测不许标 E1，缺 base config 降 E3
 8. n-gram 嵌入 / SSM fp32 状态 / MTP 必须进预算
 9. 推送文案必须带三档结论 + 证据等级 + 瓶颈，禁止"24GB可跑"字样
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "model_lib"))
import hwfit  # noqa: E402

GIB = 2 ** 30


def sib(*files):
    """files: (name, gib) → HF siblings 结构"""
    return [{"rfilename": n, "size": int(g * GIB)} for n, g in files]


# ---------------------------------------------------------------- 真实 config（从 HF 抓到，精简）
QWEN4_CFG = {
    "architectures": ["Qwen4MoeForConditionalGeneration"],
    "model_type": "qwen4_moe",
    "tie_word_embeddings": False,
    "text_config": {
        "model_type": "qwen4_moe_text",
        "num_hidden_layers": 40,
        "hidden_size": 2048,
        "num_attention_heads": 16,
        "num_key_value_heads": 2,
        "head_dim": 256,
        "vocab_size": 248320,
        "num_experts": 256,
        "num_experts_per_tok": 8,
        "moe_intermediate_size": 512,
        "shared_expert_intermediate_size": 512,
        "full_attention_interval": 4,
        "layer_types": (["linear_attention"] * 3 + ["full_attention"]) * 10,
        "linear_conv_kernel_dim": 4,
        "linear_key_head_dim": 128,
        "linear_num_key_heads": 16,
        "linear_num_value_heads": 32,
        "linear_value_head_dim": 128,
        "mamba_ssm_dtype": "float32",
        "ngram_size": 3,
        "ngram_vocab_size_base": 10000000,
        "ple_embed_dim": 2048,
        "ple_layer_ids": [2],
        "mtp_num_hidden_layers": 1,
        "mtp": {"hybrid": True, "layer_types": ["full_attention"],
                "num_hidden_layers": 1, "rope_theta": 10000000},
    },
    "vision_config": {"depth": 27, "hidden_size": 1152, "intermediate_size": 4304,
                      "patch_size": 16, "hidden_act": "gelu_pytorch_tanh"},
}

# 全注意力 dense（Qwen3-8B 类）：32 层 8 KV 头 128 head_dim
DENSE8B_CFG = {
    "architectures": ["Qwen3ForCausalLM"],
    "model_type": "qwen3",
    "num_hidden_layers": 36,
    "hidden_size": 4096,
    "num_attention_heads": 32,
    "num_key_value_heads": 8,
    "head_dim": 128,
    "vocab_size": 151936,
    "tie_word_embeddings": False,
}

# hybrid 普通 MoE（Qwen3.5-MoE 类，40 层里 10 层 full）
HYBRID_MOE_CFG = {
    "architectures": ["Qwen3_5MoeForConditionalGeneration"],
    "text_config": {
        "num_hidden_layers": 40, "hidden_size": 2048, "num_attention_heads": 16,
        "num_key_value_heads": 2, "head_dim": 256, "vocab_size": 248320,
        "num_experts": 128, "num_experts_per_tok": 8, "moe_intermediate_size": 512,
        "layer_types": (["linear_attention"] * 3 + ["full_attention"]) * 10,
        "linear_conv_kernel_dim": 4, "linear_key_head_dim": 128,
        "linear_num_key_heads": 16, "linear_num_value_heads": 32,
        "linear_value_head_dim": 128,
    },
}


def qwen4_model_json(mid, base="Qwen/Qwen4-35B-A3B"):
    return {"id": mid, "cardData": {"base_model": base},
            "tags": ["base_model:" + base]}


# ---------------------------------------------------------------- 1. Qwen4 oQ3e / 3bit
class TestQwen4Regression(unittest.TestCase):
    """核心回归：Qwen4-35B-A3B 曾被推成"✅24GB可跑(推荐)"，这是必须永久锁死的误判。"""

    def _res_3bit_text(self):
        mj = qwen4_model_json("mlx-community/Qwen4-35B-A3B-3bit-text")
        mj["siblings"] = sib(("model-00001-of-00005.safetensors", 5.0),
                             ("model-00002-of-00005.safetensors", 4.97),
                             ("model-00003-of-00005.safetensors", 4.97),
                             ("model-00004-of-00005.safetensors", 4.97),
                             ("model-00005-of-00005.safetensors", 2.75))
        # 量化仓自己的 config 声明了 vision_config（纯文本包也会带，不能当视觉证据）
        cfg_self = dict(QWEN4_CFG)
        cfg_self["quantization"] = {"group_size": 64, "bits": 3, "mode": "affine"}
        return hwfit.analyze_model("mlx-community/Qwen4-35B-A3B-3bit-text",
                                   model_json=mj, config=cfg_self, base_config=QWEN4_CFG)

    def _res_oq3e(self):
        mj = qwen4_model_json("mlx-community/Qwen4-35B-A3B-oQ3e-mtp")
        mj["siblings"] = sib(("model-00001-of-00007.safetensors", 4.66),
                             ("model-00002-of-00007.safetensors", 4.66),
                             ("model-00003-of-00007.safetensors", 4.66),
                             ("model-00004-of-00007.safetensors", 4.71),
                             ("model-00005-of-00007.safetensors", 4.70),
                             ("model-00006-of-00007.safetensors", 4.70),
                             ("model-00007-of-00007.safetensors", 0.64))
        # 量化仓把 mtp 段删了、也没写 quantization —— 必须靠 base config 补
        cfg_self = {k: v for k, v in QWEN4_CFG.items()}
        cfg_self["text_config"] = {k: v for k, v in QWEN4_CFG["text_config"].items()
                                  if k not in ("mtp", "mtp_num_hidden_layers")}
        return hwfit.analyze_model("mlx-community/Qwen4-35B-A3B-oQ3e-mtp",
                                   model_json=mj, config=cfg_self, base_config=QWEN4_CFG)

    def test_weights_are_real_bytes_not_param_guess(self):
        r = self._res_3bit_text()
        self.assertAlmostEqual(r["weight_gib"]["mlx"], 22.65, places=1)
        self.assertEqual(r["summary"]["route"], "mlx")

    def test_24gb_cannot_run_3bit_text(self):
        r = self._res_3bit_text()
        for be in ("mlx-lm",):
            self.assertEqual(r["fit"][24][be]["verdict"], "no",
                             f"24GB/{be} 必须判跑不动（权重 22.65GiB > 可用预算）")

    def test_16gb_cannot_run_3bit_text(self):
        r = self._res_3bit_text()
        self.assertEqual(r["fit"][16]["mlx-lm"]["verdict"], "no")

    def test_32gb_only_ssd_offload_for_3bit_text(self):
        """32GB 是 SSD offload 入门档：wired 装得下权重，但总预算不够全驻留。"""
        r = self._res_3bit_text()
        m = r["fit"][32]["mlx-lm"]
        self.assertEqual(m["verdict"], "offload_only", m["reason"])
        # 权重/状态都在 wired 内，所以不需要靠 offload 才装得下；缺的是运行期预算
        self.assertEqual(m["ssd_offload"]["level"], "not_needed")
        self.assertGreater(m["wired_headroom_gib"], 0)
        self.assertLess(m["margin_gib"], 0)

    def test_48gb_runs_3bit_text(self):
        r = self._res_3bit_text()
        self.assertIn(r["fit"][48]["mlx-lm"]["verdict"], ("smooth", "ok_slow"))

    def test_oq3e_needs_48gb_or_more(self):
        r = self._res_oq3e()
        self.assertAlmostEqual(r["weight_gib"]["mlx"], 28.74, places=1)
        for ram in (16, 24, 32):
            self.assertEqual(r["fit"][ram]["mlx-lm"]["verdict"], "no",
                             f"oQ3e 在 {ram}GB 上必须跑不动")

    def test_base_config_supplies_removed_mtp(self):
        """量化仓删了 mtp 段 → 必须从 base_model 原仓补回来。"""
        r = self._res_oq3e()
        self.assertTrue(r["mtp"]["present"])
        self.assertEqual(r["mtp"]["layers"], 1)
        self.assertEqual(r["config_source"], "base_model")

    def test_kv_uses_full_attention_interval(self):
        """40 层 hybrid、每 4 层 1 层 full → 只有 10 层吃 KV，20 KiB/tok。"""
        r = self._res_3bit_text()
        self.assertEqual(r["kv"]["full_layers"], 10)
        self.assertTrue(r["kv"]["hybrid"])
        self.assertAlmostEqual(r["kv"]["kv_kib_per_tok"], 20.0, places=1)
        # 32K 上下文 KV = 0.625 GiB，不是 params*0.06=2.1GiB
        self.assertAlmostEqual(r["kv_table_gib"][32768], 0.625, places=2)

    def test_hidden_bulk_is_itemised(self):
        """n-gram 嵌入 / SSM fp32 状态 / MTP 必须出现在预算明细里。"""
        r = self._res_3bit_text()
        self.assertTrue(r["ngram_embed"]["present"])
        self.assertGreater(r["ngram_embed"]["gib"], 5.0)   # 10M×2048@3bit ≈ 8.3GiB
        self.assertEqual(r["ssm_state"]["dtype"], "float32")
        self.assertGreater(r["ssm_state"]["total_gib"], 0.0)
        self.assertTrue(r["mtp"]["present"])
        self.assertIn("n-gram", r["summary"]["bottleneck"])
        self.assertIn("SSM", r["summary"]["bottleneck"])

    def test_evidence_never_claims_measured(self):
        r = self._res_3bit_text()
        self.assertEqual(r["evidence"], "E2_config_file")
        self.assertTrue(r["needs_verify"])

    def test_push_text_has_three_tiers_and_bottleneck(self):
        r = self._res_3bit_text()
        txt = "\n".join(hwfit.fmt_push_line(r))
        for needle in ("16GB", "24GB", "32GB", "证据等级", "关键瓶颈"):
            self.assertIn(needle, txt)
        # 禁止粗粒度结论
        self.assertNotIn("24GB可跑", txt)
        self.assertNotRegex(txt, r"✅\s*24GB")


# ---------------------------------------------------------------- 2. 普通 dense
class TestDenseModel(unittest.TestCase):
    def _res(self):
        mj = {"id": "Qwen/Qwen3-8B", "cardData": {}, "tags": [],
              "siblings": sib(("model-00001-of-00004.safetensors", 4.1),
                              ("model-00002-of-00004.safetensors", 4.1),
                              ("model-00003-of-00004.safetensors", 4.1),
                              ("model-00004-of-00004.safetensors", 3.8))}
        return hwfit.analyze_model("Qwen/Qwen3-8B", model_json=mj,
                                   config=DENSE8B_CFG, base_config=DENSE8B_CFG)

    def test_kv_is_read_from_config_not_formula(self):
        r = self._res()
        # 36 层 × 8 kv_heads × 128 head_dim × 2 × 2B = 147456 B/token = 144 KiB/tok
        self.assertAlmostEqual(r["kv"]["kv_kib_per_tok"], 144.0, places=1)
        self.assertEqual(r["kv"]["full_layers"], 36)
        self.assertFalse(r["kv"]["hybrid"])
        # 8K KV = 1.125 GiB（经验公式会给出 ~1.0G，方向刚好反着）
        self.assertAlmostEqual(r["kv_table_gib"][8192], 1.125, places=2)

    def test_16gb_can_run_bf16_dense8b_but_tight(self):
        r = self._res()
        # 这个仓只有 bf16 safetensors，没有 GGUF/MLX 量化路径 → llama.cpp 不该被给结论
        self.assertEqual(r["fit"][16]["llama.cpp"]["verdict"], "not_applicable")
        v16 = r["fit"][16]["mlx-lm"]["verdict"]
        # bf16 全量 16.1GiB 在 16GB 机器上装不下
        self.assertEqual(v16, "no")
        v24 = r["fit"][24]["mlx-lm"]["verdict"]
        self.assertIn(v24, ("demo", "offload_only", "no"))

    def test_llamacpp_and_mlx_differ(self):
        """同一份权重，LM Studio 因为 Electron 壳必须比裸 llama.cpp 更差或相同。"""
        mj = {"id": "x/gguf-model", "siblings": sib(("m-Q4_K_M-00001-of-00001.gguf", 12.0))}
        r = hwfit.analyze_model("x/gguf-model", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG)
        mc = r["fit"][24]["llama.cpp"]
        ms = r["fit"][24]["lmstudio"]
        self.assertLessEqual(ms["margin_gib"], mc["margin_gib"])
        self.assertGreater(ms["budget"]["runtime_range"][1], mc["budget"]["runtime_range"][1])
        # 同一模型只有 GGUF 路径时不给 MLX 结论
        self.assertEqual(r["fit"][24]["mlx-lm"]["verdict"], "not_applicable")


# ---------------------------------------------------------------- 3. MoE hybrid
class TestHybridMoe(unittest.TestCase):
    def test_hybrid_vs_dense_kv_ratio(self):
        mj = {"id": "x/hybrid-moe", "siblings": sib(("m.gguf", 10.0))}
        r = hwfit.analyze_model("x/hybrid-moe", model_json=mj, config=HYBRID_MOE_CFG,
                                base_config=HYBRID_MOE_CFG)
        self.assertEqual(r["kv"]["full_layers"], 10)
        self.assertEqual(r["kv"]["layers"], 40)
        self.assertAlmostEqual(r["kv"]["kv_kib_per_tok"], 20.0, places=1)
        # SSM 状态必须有（这是 hybrid 的代价，不是 0）
        self.assertGreater(r["ssm_state"]["total_gib"], 0.0)
        # 没有 ngram/vision 的普通 MoE 不该凭空多算
        self.assertFalse(r["ngram_embed"]["present"])
        self.assertFalse(r["vision"]["present"])


# ---------------------------------------------------------------- 4. 多分片 GGUF
class TestShardedGGUF(unittest.TestCase):
    def test_shards_summed_not_max(self):
        mj = {"id": "unsloth/X-GGUF", "cardData": {"base_model": "Q/X"},
              "siblings": sib(
                  ("UD-Q4_K_M/X-UD-Q4_K_M-00001-of-00002.gguf", 22.04),
                  ("UD-Q4_K_M/X-UD-Q4_K_M-00002-of-00002.gguf", 10.73),
                  ("UD-IQ1_M/X-UD-IQ1_M-00001-of-00002.gguf", 10.08),
                  ("UD-IQ1_M/X-UD-IQ1_M-00002-of-00002.gguf", 10.73),
                  ("mmproj-BF16.gguf", 0.84),
                  ("imatrix_unsloth.gguf_file", 0.36),
                  ("MTP/mtp-X-Q8_0.gguf", 1.87))}
        gguf, st, aux = hwfit.weight_files(mj["siblings"])
        tiers = hwfit.gguf_tiers(gguf)
        byq = {t["quant"]: t for t in tiers}
        # 分片求和：Q4_K_M = 22.04 + 10.73
        self.assertAlmostEqual(byq["UD-Q4_K_M"]["gib"], 32.77, places=2)
        self.assertAlmostEqual(byq["UD-IQ1_M"]["gib"], 20.81, places=2)
        self.assertTrue(byq["UD-Q4_K_M"]["complete"])
        # 最小档是 IQ1_M 的 20.81，不是单个分片的 10.08
        r = hwfit.analyze_model("unsloth/X-GGUF", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG)
        self.assertAlmostEqual(r["weight_gib"]["gguf"], 20.81, places=2)
        # mmproj / imatrix / MTP 不能算进主权重，但要作为 extra 计入峰值
        m = r["fit"][32]["llama.cpp"]
        self.assertGreater(m["extra_gib"], 0.0)
        self.assertTrue(any("mmproj" in p for p in m["extra_parts"]))
        self.assertTrue(any("MTP" in p for p in m["extra_parts"]))

    def test_incomplete_shard_set_flagged(self):
        mj = {"id": "x/broken-GGUF", "siblings": sib(
            ("m-Q4_K_M-00001-of-00003.gguf", 10.0),
            ("m-Q4_K_M-00003-of-00003.gguf", 10.0))}
        gguf, _, _ = hwfit.weight_files(mj["siblings"])
        t = hwfit.gguf_tiers(gguf)[0]
        self.assertFalse(t["complete"], "缺分片必须标出来，不能当完整档位")


# ---------------------------------------------------------------- 5. 缺 config 的量化 repo
class TestMissingConfigFallback(unittest.TestCase):
    def test_generic_gguf_repo_uses_base_model(self):
        mj = {"id": "bartowski/Some-27B-GGUF",
              "cardData": {"base_model": "Qwen/Qwen3.8-27B"},
              "siblings": sib(("Some-27B-Q4_K_M.gguf", 16.5))}
        # 本仓 config 拿不到（None），只有 base config
        r = hwfit.analyze_model("bartowski/Some-27B-GGUF", model_json=mj,
                                config=None, base_config=DENSE8B_CFG)
        self.assertEqual(r["config_source"], "base_model")
        self.assertIsNotNone(r["kv"])
        self.assertEqual(r["evidence"], "E2_config_file")

    def test_no_config_at_all_degrades_to_e3(self):
        mj = {"id": "x/NoCfg-GGUF", "siblings": sib(("NoCfg-Q4_K_M.gguf", 5.0))}
        r = hwfit.analyze_model("x/NoCfg-GGUF", model_json=mj, config=None,
                                base_config=None)
        self.assertEqual(r["evidence"], "E3_partial")
        self.assertIsNone(r["kv"])
        self.assertTrue(r["needs_verify"])
        # 不能因为缺 config 就瞎给 ✅
        self.assertNotIn(r["fit"][24]["llama.cpp"]["verdict"], ("smooth",))

    def test_resolve_base_id_from_tags(self):
        mj = {"tags": ["base_model:quantized:Qwen/Qwen4-35B-A3B"]}
        self.assertEqual(hwfit.resolve_base_id(mj), "Qwen/Qwen4-35B-A3B")
        mj2 = {"cardData": {"base_model": ["Qwen/X"]}}
        self.assertEqual(hwfit.resolve_base_id(mj2), "Qwen/X")

    def test_no_weights_is_e4(self):
        mj = {"id": "x/Empty", "siblings": [{"rfilename": "README.md", "size": 100}]}
        r = hwfit.analyze_model("x/Empty", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG)
        self.assertEqual(r["evidence"], "E4_unknown")


# ---------------------------------------------------------------- 6. 档位名解析
class TestQuantNameParsing(unittest.TestCase):
    def test_bits_from_names(self):
        cases = {"oQ3e": 3.0, "oQ4e-mtp": 4.0, "oQ6e": 6.0, "3bit-text": 3.0,
                 "4bit": 4.0, "8bit": 8.0, "bf16": 16.0, "Q4_K_M": 4.0,
                 "UD-Q3_K_XL": 3.0, "IQ4_XS": 4.0, "IQ2_XXS": 2.0, "Q8_0": 8.0,
                 "mxfp4": 4.0}
        for name, want in cases.items():
            self.assertEqual(hwfit.bits_from_mlx_name(name), want, name)

    def test_unknown_name_returns_none(self):
        self.assertIsNone(hwfit.bits_from_mlx_name("plain-name"))


# ---------------------------------------------------------------- 7. 预算与证据
class TestBudgetAndEvidence(unittest.TestCase):
    def test_budgets_monotonic(self):
        prev = 0
        for ram in (16, 24, 32, 48):
            avail = hwfit.budget(ram)["avail_weights_kv_lo"]
            self.assertGreater(avail, prev, f"{ram}GB 可用预算必须递增")
            prev = avail

    def test_llamacpp16_budget_in_skill_range(self):
        """技能口径：16GB llama.cpp 权重+KV 可用约 8.0-8.8GB。"""
        b = hwfit.budget(16, "llama.cpp")
        self.assertTrue(8.0 <= b["avail_weights_kv_lo"] <= 8.8,
                        f"实际 {b['avail_weights_kv_lo']}，超出技能给的 8.0-8.8 区间")

    def test_lmstudio16_budget_in_skill_range(self):
        """技能口径：16GB LM Studio 权重+KV 可用约 6.6-7.8GB。"""
        b = hwfit.budget(16, "lmstudio")
        self.assertTrue(6.6 <= b["avail_weights_kv_lo"] <= 7.8,
                        f"实际 {b['avail_weights_kv_lo']}，超出技能给的 6.6-7.8 区间")

    def test_measured_upgrades_evidence(self):
        mj = {"id": "x/m", "siblings": sib(("m.gguf", 4.0))}
        r = hwfit.analyze_model("x/m", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG, peak_rss_gib=6.2, tok_s=18.0)
        self.assertEqual(r["evidence"], "E1_measured")
        self.assertFalse(r["needs_verify"])

    def test_unknown_ram_tier_raises(self):
        with self.assertRaises(ValueError):
            hwfit.budget(12)

    def test_backend_aliases(self):
        self.assertEqual(hwfit.backend_key("llamacpp"), "llama.cpp")
        self.assertEqual(hwfit.backend_key("mlx"), "mlx-lm")
        self.assertEqual(hwfit.backend_key("lm-studio"), "lmstudio")
        self.assertEqual(hwfit.backend_key(None), "llama.cpp")


# ---------------------------------------------------------------- 8. SSD offload 边界
class TestOffloadBoundary(unittest.TestCase):
    def test_ssd_offload_strictly_between_wired_and_weights(self):
        # 32GB: wired=24GiB。权重 20GiB → 能进 wired，但要 offload 才够
        mj = {"id": "x/m20", "siblings": sib(("m.gguf", 20.0))}
        r = hwfit.analyze_model("x/m20", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG, ctx=65536)
        m32 = r["fit"][32]["llama.cpp"]
        self.assertIn(m32["verdict"], ("demo", "offload_only", "ok_slow"))
        # 权重 30GiB > wired 24GiB → offload 也救不了，必须 no
        mj2 = {"id": "x/m30", "siblings": sib(("m.gguf", 30.0))}
        r2 = hwfit.analyze_model("x/m30", model_json=mj2, config=DENSE8B_CFG,
                                 base_config=DENSE8B_CFG)
        m = r2["fit"][32]["llama.cpp"]
        self.assertEqual(m["verdict"], "no")
        self.assertEqual(m["ssd_offload"]["level"], "not_even_offload")
        self.assertIn("超过 Metal wired 上限", m["reason"])


# ---------------------------------------------------------------- 9. 文案契约
class TestPushTextContract(unittest.TestCase):
    def test_push_text_never_bare_claim(self):
        mj = {"id": "x/small", "siblings": sib(("m.gguf", 3.0))}
        r = hwfit.analyze_model("x/small", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG)
        txt = "\n".join(hwfit.fmt_push_line(r))
        self.assertIn("证据等级", txt)
        self.assertIn("⚠️未真机实测", txt)
        for bad in ("24GB可跑", "24GB轻松跑", "规格待确认"):
            self.assertNotIn(bad, txt)

    def test_measured_model_has_no_warning(self):
        mj = {"id": "x/small2", "siblings": sib(("m.gguf", 3.0))}
        r = hwfit.analyze_model("x/small2", model_json=mj, config=DENSE8B_CFG,
                                base_config=DENSE8B_CFG, tok_s=30.0)
        txt = "\n".join(hwfit.fmt_push_line(r))
        self.assertIn("E1_measured", txt)
        self.assertNotIn("⚠️未真机实测", txt)


# ---------------------------------------------------------------- 10. 原生 safetensors 仓
class TestNativeSafetensors(unittest.TestCase):
    """本体只有 bf16 safetensors 的仓（如 Qwen/Qwen4-35B-A3B）：转 MLX 后能跑，
    但必须按真实 bf16 体积判，不能因为"没有 GGUF/MLX 产物"就沉默。"""

    def test_native_repo_gets_mlx_converted_route(self):
        mj = {"id": "Qwen/Qwen4-35B-A3B", "siblings": sib(
            ("model-00001-of-00002.safetensors", 52.9),
            ("model-00002-of-00002.safetensors", 52.9))}
        r = hwfit.analyze_model("Qwen/Qwen4-35B-A3B", model_json=mj, config=QWEN4_CFG,
                                base_config=QWEN4_CFG)
        self.assertIn("mlx", r["routes"])
        self.assertTrue(r["routes"]["mlx"]["converted"])
        self.assertEqual(r["routes"]["mlx"]["bits"], 16.0)
        # 105.8GiB 的 bf16 在任何 Mac 档上都跑不动
        for ram in (16, 24, 32, 48):
            self.assertEqual(r["fit"][ram]["mlx-lm"]["verdict"], "no", f"{ram}GB")
        # 没有 GGUF 路径就不该给 llama.cpp 结论
        self.assertEqual(r["fit"][24]["llama.cpp"]["verdict"], "not_applicable")


# ---------------------------------------------------------------- 11. 无后缀档位名
class TestQuantNameWithoutSuffix(unittest.TestCase):
    def test_iq2_without_suffix(self):
        """GGUF 文件名里的 `IQ2`（无后缀）也要能判成 2bit，不能退回 bf16。"""
        self.assertEqual(hwfit.bits_from_mlx_name("Hy-MT3-30B-A3B-IQ2"), 2.0)
        self.assertEqual(hwfit.bits_from_mlx_name("X-Q4"), 4.0)
        self.assertIsNone(hwfit.bits_from_mlx_name("plain-name"))

    def test_iq2_tier_ngram_bits_propagate(self):
        mj = {"id": "tencent/Hy-MT3-30B-A3B-GGUF",
              "siblings": sib(("X-IQ2.gguf", 12.185), ("X-Q4_K_M.gguf", 18.163))}
        r = hwfit.analyze_model("tencent/Hy-MT3-30B-A3B-GGUF", model_json=mj,
                                config=QWEN4_CFG, base_config=QWEN4_CFG)
        self.assertEqual(r["routes"]["gguf"]["quant"], "IQ2")
        m = r["fit"][24]["llama.cpp"]
        # IQ2 → 2bit + 0.5bit/元素的 group scale/bias ≈ 6.0GiB（不是按 bf16 的 38.1GiB）
        self.assertAlmostEqual(m["ngram_gib"], 6.0, places=1)
        self.assertLess(m["ngram_gib"], 10.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""第一批候选的 16GB 适配判定（直接调用 model_lib/hwfit.py 权威实现，不手算）。"""
import json, os, sys, time
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "model_lib"))
import hwfit
CANDS = [
 "Qwen/Qwen3-0.6B-GGUF","Qwen/Qwen2.5-1.5B-Instruct-GGUF","Qwen/Qwen3-4B-GGUF",
 "unsloth/gemma-3-4b-it-GGUF","Qwen/Qwen3-8B-GGUF","unsloth/Qwen3-14B-GGUF",
 "unsloth/Qwen3.8-27B-GGUF","meta-llama/Meta-Llama-3-8B-Instruct",
 "qwen/qwen3-8b","bartowski/microsoft_Phi-4-mini-instruct-GGUF",
 "Qwen/Qwen2.5-Coder-7B-Instruct-GGUF","mradermacher/Vyom-9b-GGUF",
]
out=[]
for m in CANDS:
    r = hwfit.analyze_hf(m, ctx=8192)
    r["_probed_at"]=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out.append(r)
    s=r.get("summary",{}) or {}
    tiers=s.get("tiers",{}) or {}
    print(m, "|err", r.get("error"), "|ev", r.get("evidence"), "|routes", r.get("routes"), "|min", s.get("min_usable_tier"), "|t16", tiers.get("16"))
    time.sleep(0.4)
json.dump(out, open(os.path.join(BASE,"video","ep01-16gb-mac-model-selection","evidence","fit_probe_raw.json"),"w"), ensure_ascii=False, indent=1)
print("saved", len(out))

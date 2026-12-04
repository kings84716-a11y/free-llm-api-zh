#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按当前 HF 监控快照重算整个模型库（不改快照，只写 model_lib/）。

用途：修正历史误判（如 Qwen4-35B-A3B 被推成"24GB可跑"）。之前入过库的模型如果
按新口径结论变了，就要整体重算一遍，不能只补一条。

跑法: python3 scripts/recompute_lib.py [--limit N]
"""
import argparse
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
sys.path.insert(0, os.path.join(BASE, "model_lib"))
import screen  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="只重算前 N 条（0 = 全部）")
    ap.add_argument("--only-existing", action="store_true",
                    help="只重算库里已有的 model_id（默认就按监控快照全量）")
    a = ap.parse_args()
    con = screen.db_init()
    ids = screen.candidates_from_state()
    if a.only_existing:
        have = {r[0] for r in con.execute("SELECT model_id FROM models")}
        ids = [x for x in ids if x in have]
    if a.limit:
        ids = ids[:a.limit]
    print(f"待重算 {len(ids)} 条（口径：hwfit 真实字节 + base config）", flush=True)
    ok = err = 0
    for i, mid in enumerate(ids, 1):
        try:
            rec = screen.enrich(mid)
            screen.upsert(con, rec)
            ok += 1
            print(f"[{i}/{len(ids)}] {mid} → 24GB={rec.get('fit_mac24b')} "
                  f"({rec.get('fit_mac24b_backend')}) 证据={rec.get('hwfit_evidence')}", flush=True)
        except Exception as e:
            err += 1
            print(f"[{i}/{len(ids)}] {mid} ✗ {type(e).__name__}: {e}", flush=True)
    print(f"\n完成：成功 {ok} / 失败 {err} → {screen.DB}")


if __name__ == "__main__":
    main()

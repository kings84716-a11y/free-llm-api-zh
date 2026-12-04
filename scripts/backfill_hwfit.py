#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只回填"多内存档判定"（hwfit 列），不重抓 API / 不改快照。

场景：库里历史记录是旧口径入库的（只有 fit_mac24 那套参数拍脑袋），
需要按新口径把判定列补/刷新一遍。它**不覆盖**模型类型、评分等其它字段，
因此比 recompute_lib.py 更快、更安全。

跑法:
  python3 scripts/backfill_hwfit.py            # 全部（含库里已有但没 hwfit 列的）
  python3 scripts/backfill_hwfit.py --limit 20
  python3 scripts/backfill_hwfit.py --only-missing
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
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only-missing", action="store_true",
                    help="只处理 hwfit_fit_json 为空的行")
    a = ap.parse_args()
    con = screen.db_init()
    q = "SELECT model_id FROM models" + (" WHERE hwfit_fit_json IS NULL" if a.only_missing else "")
    ids = [r[0] for r in con.execute(q)]
    if a.limit:
        ids = ids[:a.limit]
    print(f"待判定 {len(ids)} 条（hwfit 口径）", flush=True)
    ok = err = 0
    for i, mid in enumerate(ids, 1):
        try:
            upd = screen.hwfit_multi({"model_id": mid})
        except Exception as e:
            err += 1
            print(f"[{i}/{len(ids)}] {mid} ✗ {type(e).__name__}: {e}", flush=True)
            continue
        cols = [k for k in upd]
        sets = ", ".join(f"{c}=?" for c in cols)
        con.execute(f"UPDATE models SET {sets} WHERE model_id=?", [upd[c] for c in cols] + [mid])
        ok += 1
        print(f"[{i}/{len(ids)}] {mid} → 24GB={upd.get('fit_mac24b')} "
              f"({upd.get('fit_mac24b_backend')}) 证据={upd.get('hwfit_evidence')}", flush=True)
    con.commit()
    print(f"\n完成：成功 {ok} / 失败 {err} → {screen.DB}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 edge-tts 估算每个分镜的真实口播时长（只测时，不出片）。
把时长写进 evidence/narration_timing.json，供 storyboard 的 est_sec 校验。
"""
import asyncio
import json
import os
import subprocess
import sys

import edge_tts

EP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                  "video", "ep01-16gb-mac-model-selection")
SB = os.path.join(EP, "storyboard_vertical.json")
OUT = os.path.join(EP, "evidence", "narration_timing.json")
TMP = "/home/ubuntu/.hermes/cache/scratch/tts_timing"
os.makedirs(TMP, exist_ok=True)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
    return float(r.stdout.strip())


async def main():
    sb = json.load(open(SB))
    voice, rate = sb["voice"], sb.get("rate", "+0%")
    rows = []
    total = 0.0
    for i, sc in enumerate(sb["scenes"]):
        p = os.path.join(TMP, f"s{i}.mp3")
        if True:
            await edge_tts.Communicate(sc["narration"], voice, rate=rate).save(p)
        d = dur(p)
        rows.append({"index": i, "id": sc["id"], "est_sec": d,
                     "chars": len(sc["narration"])})
        total += d
        print(f"{i:2d} {sc['id']:<22} {d:5.1f}s  {len(sc['narration']):3d}字")
    json.dump({"generated_at": None, "voice": voice, "rate": rate,
               "total_sec": round(total, 2), "scenes": rows},
              open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"\nTOTAL {total:.1f}s = {total/60:.2f} min")


if __name__ == "__main__":
    asyncio.run(main())

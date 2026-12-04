#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1：edge-tts 配音 → 实测时长 → 时间码 → storyboard.json

时间码铁律：不手写。每镜时长 = TTS 实测 + 静音 padding，
          目标 4:10（250s）；超出就报 WARN 并把差额落到「呼吸帧」而不是硬拉语速。
"""
import asyncio
import json
import os
import subprocess
import sys

import edge_tts

RC = os.path.dirname(os.path.abspath(__file__))
VOICE = "zh-CN-YunxiNeural"
RATE = "+12%"
TARGET = 250.0
GAP = 0.28          # 镜间呼吸
AUDIO = os.path.join(RC, "audio")
os.makedirs(AUDIO, exist_ok=True)


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
    return float(r.stdout.strip())


import re as _re
SPOKEN = {
    "2.326": "二点三三", "1.125": "一点一二", "4.682": "四点六八",
    "1.042": "一点零四", "6.819": "六点八二", "10.184": "十点一八",
    "1.972": "一点九七", "8.722": "八点七二", "0.596": "零点六零",
}


def humanize(text: str) -> str:
    return _re.sub(r"\d+\.\d{3,}", lambda m: SPOKEN.get(m.group(0), m.group(0)), text)


def split_cues(text, limit=30):
    """按句号分句 → 每句再按逗号切 → 合并过短片段。

    铁律：不产出纯标点或 <4 字的碎片（曾经切出「。」「六 G。」这种条）。
    """
    import re
    # 1. 先按句末标点切片
    sents = [x for x in re.split(r"(?<=[。？！；])", text) if x.strip()]
    cues = []
    for s in sents:
        if len(s) <= limit:
            cues.append(s)
            continue
        # 2. 长句按逗号/顿号切
        parts, buf = [], ""
        for ch in s:
            buf += ch
            if ch in "，、" and len(buf) >= 13:
                parts.append(buf)
                buf = ""
        if buf:
            parts.append(buf)
        # 3. 合并过短片段（< 10 字）到前一条
        merged = []
        for p_ in parts:
            if merged and len(p_) < 13 and len(merged[-1]) + len(p_) <= limit + 4:
                merged[-1] += p_
            else:
                merged.append(p_)
        cues.extend(merged)
    # 4. 单个 cue 超长再硬切（按标点优先）
    out = []
    for c in cues:
        while len(c) > limit + 4:
            cut = max(c.rfind("，", 0, limit), c.rfind("、", 0, limit))
            cut = cut + 1 if cut > 13 else len(c)
            out.append(c[:cut])
            c = c[cut:]
        if c.strip():
            out.append(c)
    return out


async def main():
    draft = json.load(open(os.path.join(RC, "narration_draft.json"), encoding="utf-8"))
    scenes = draft["scenes"]
    total_audio = 0.0
    for sc in scenes:
        mp3 = os.path.join(AUDIO, f"{sc['id']}.mp3")
        if not os.path.exists(mp3) or os.environ.get("RETTS") == "1":
            c = edge_tts.Communicate(sc["narration"], VOICE, rate=RATE)
            await c.save(mp3)
        d = dur(mp3)
        sc["_tts_sec"] = round(d, 3)
        total_audio += d
        print(f"  {sc['id']:22s} tts {d:6.2f}s  目标 {sc['target_sec']:4.0f}s  差 {d - sc['target_sec']:+6.2f}s")

    budget = TARGET - total_audio
    natural_gaps = GAP * len(scenes)
    breath = max(0.0, budget - natural_gaps) / len(scenes)
    print(f"\n音频合计 {total_audio:.2f}s | 目标 {TARGET}s | 余 {budget:.2f}s "
          f"→ 平均每镜呼吸 {GAP + breath:.2f}s（按各镜目标时长分配，上限 3s）")

    t = 0.0
    out_scenes = []
    for sc in scenes:
        tts = sc.pop("_tts_sec")
        natural = tts + GAP
        # 该镜的目标时长 + 按比例分到的呼吸；呼吸每镜封顶 3s，避免单镜静止太久
        share = breath * (sc["target_sec"] / sum(x["target_sec"] for x in scenes)) if breath > 0 else 0.0
        # 阅读型镜头（瀑布/五步/命令/CTA）留更长的读题时间，静态卡可停 6s 不算僵
        pad_max = 6.0 if sc["id"] in ("s4_waterfall", "s5_steps", "s10_verify", "s11_cta") else 3.2
        dur_sc = max(natural, round(min(sc["target_sec"] + share, tts + pad_max), 3))
        # 语毕后静音：前半放画面进入（lead_in），后半放收尾（tail），字幕第一条从 lead_in 开始
        pad = max(0.0, dur_sc - tts)
        lead_in = round(min(0.55, pad * 0.45), 3)
        text_spoken = humanize(sc["narration"])
        cues = split_cues(text_spoken)
        # 字幕按字数比例分配（TTS 内部语速稳定，比例分配误差 < 0.15s）
        chars = sum(len(c) for c in cues) or 1
        speech = dur_sc - lead_in               # 字幕在这段内铺完
        ct = t + lead_in
        cue_list = []
        for c in cues:
            cd = speech * len(c) / chars
            cue_list.append({"start": round(ct, 3), "end": round(ct + cd, 3), "text": c})
            ct += cd
        MIN_CUE = 0.85
        # 短条兜底：< MIN_CUE 的条向后借时间（从后续条里扣，最后一镜用 tail 补）
        for j in range(len(cue_list) - 1):
            span = cue_list[j]["end"] - cue_list[j]["start"]
            if span < MIN_CUE:
                need = MIN_CUE - span
                cue_list[j]["end"] = round(cue_list[j]["start"] + MIN_CUE, 3)
                cue_list[j + 1]["start"] = cue_list[j]["end"]
                cue_list[j + 1]["end"] = round(max(cue_list[j + 1]["end"],
                                                   cue_list[j + 1]["start"] + 0.6), 3)
        e = dict(sc)
        e.update({
            "t_start": round(t, 3),
            "t_end": round(t + dur_sc, 3),
            "dur": dur_sc,
            "tts_sec": tts,
            "lead_in_sec": lead_in,
            "tail_sec": round(dur_sc - lead_in - speech, 3),
            "narration_text": sc["narration"],
            "cues": cue_list,
        })
        e.pop("narration", None)
        out_scenes.append(e)
        t += dur_sc

    sb = {
        "version": "rough-cut-v1",
        "label": "受限预算方法演示版 · rough cut（非发布版）",
        "status": "METHOD_DEMO · 0 条真机实测 · 无 tok/s 数字",
        "canvas": draft["canvas"],
        "voice": VOICE,
        "rate": RATE,
        "target_total_sec": TARGET,
        "total_sec": round(t, 3),
        "corner_badge": {"text": "物理 24GB · 预算 16GB", "position": "top-right",
                         "all_frames": True},
        "scenes": out_scenes,
    }
    json.dump(sb, open(os.path.join(RC, "storyboard.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    delta = t - TARGET
    print(f"\n✅ storyboard.json  total {t:.2f}s ({int(t)//60}:{int(t)%60:02d})  "
          f"目标 {TARGET:.0f}s  偏差 {delta:+.2f}s")
    if abs(delta) > 3:
        print(f"⚠️ WARN 时长偏差 {delta:+.1f}s 超过 3s")
    for sc in out_scenes:
        print(f"   {sc['id']:22s} {sc['t_start']:6.2f}–{sc['t_end']:6.2f} "
              f"({sc['dur']:5.1f}s) cues={len(sc['cues'])} visual={sc['visual']}")


asyncio.run(main())

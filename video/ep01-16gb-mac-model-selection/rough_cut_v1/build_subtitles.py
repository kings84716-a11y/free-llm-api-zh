#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 字幕 + 旁白稿（从 narration.py 派生，时间码由 TTS 实测时长累加）。

输出
----
  subtitles/rough_cut_v1.srt
  subtitles/rough_cut_v1.ass   ← 合成只用这个（SRT + force_style 会挡数据）
  narration_script.md          人读版旁白稿（含时间码/画面/证据/待换标记）
"""
import json
import os

RC = os.path.dirname(os.path.abspath(__file__))
SB = json.load(open(os.path.join(RC, "storyboard.json"), encoding="utf-8"))
os.makedirs(os.path.join(RC, "subtitles"), exist_ok=True)


def ts_srt(s):
    h, m = int(s // 3600), int(s % 3600 // 60)
    return f"{h:02d}:{m:02d}:{s % 60:06.3f}".replace(".", ",")


def ts_ass(s):
    h, m = int(s // 3600), int(s % 3600 // 60)
    cs = int(round((s % 1) * 100))
    if cs == 100:
        s += 1
        cs = 0
    return f"{h:d}:{m:02d}:{int(s % 60):02d}.{cs:02d}"


# ---------------- SRT：按字幕条（每条已 ≤26 字）单独成条
srt = []
n = 0
for sc in SB["scenes"]:
    for cue in sc["cues"]:
        n += 1
        srt.append(f"{n}\n{ts_srt(cue['start'])} --> {ts_srt(cue['end'])}\n{cue['text']}\n")
open(os.path.join(RC, "subtitles", "rough_cut_v1.srt"), "w", encoding="utf-8").write("\n".join(srt))

# ---------------- ASS：屏幕底部字幕，MarginV=150（距底 150px，落在安全区内）
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans CJK SC,50,&H00FFFFFF,&H000000FF,&H00000000,&HC0000000,1,0,0,0,100,100,0,0,1,4,2,2,60,60,150,1
Style: Marker,Noto Sans CJK SC,26,&H00999999,&H000000FF,&H00404040,&H80000000,0,0,0,0,100,100,0,0,1,2,0,2,60,60,58,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = [HEAD]
for sc in SB["scenes"]:
    for cue in sc["cues"]:
        txt = cue["text"].replace("\n", r"\N").replace("\\", "＼")
        n = len(cue["text"])
        if n >= 24:
            txt = r"{\fs44}" + txt   # 长条降字号，保证单行不出画面
        ev.append(f"Dialogue: 0,{ts_ass(cue['start'])},{ts_ass(cue['end'])},Sub,,0,0,0,,{txt}")
open(os.path.join(RC, "subtitles", "rough_cut_v1.ass"), "w", encoding="utf-8").write("\n".join(ev) + "\n")

# ---------------- 人读版旁白稿
L = []
L.append("# EP01 rough-cut-v1 · 旁白稿与字幕\n")
L.append(f"> 版本：`{SB['version']}`（{SB['label']}）\n")
L.append(f"> 画布：{SB['canvas']['w']}×{SB['canvas']['h']} · {SB['canvas']['fps']}fps 竖屏 · 不出镜\n")
L.append(f"> 配音：{SB['voice']} {SB['rate']} · 实测总长 **{SB['total_sec']:.1f}s（{int(SB['total_sec'])//60}:{int(SB['total_sec'])%60:02d}）**\n")
L.append(f"> 数字来源：`numbers.json`（build_numbers.py 调 budget_gate.py 现算）\n")
L.append("> 字幕文件：`subtitles/rough_cut_v1.ass`（合成用）/ `.srt`（上传用）\n")
L.append("\n## 铁律\n")
L.append("1. 本版**没有真机**：不说「我实测」，速度一律「待真机测量」。\n")
L.append("2. 27B 超支 = **5.16GiB**（8K 口径）；round3 里 0.12 / 3.66 已废弃。\n")
L.append("3. 4B 余量 **3.25GiB** / 8B 余量 **0.89GiB**（heavy 口径）；4.75 / 2.39 已废弃。\n")
L.append("4. 标 `needs_live` 的镜头本版是占位，必须角标「待真机替换」。\n")
L.append("\n---\n")
L.append("\n## 结构总览（9 段 / 11 镜）\n")
L.append("| # | 时间 | 时长 | 段 | 标题 | 真机 |\n|---|---|---|---|---|---|\n")
for i, sc in enumerate(SB["scenes"], 1):
    live = "占位·待换" if sc["needs_live"] else "—"
    L.append(f"| {i} | {int(sc['t_start'])//60}:{int(sc['t_start'])%60:02d}–{int(sc['t_end'])//60}:{int(sc['t_end'])%60:02d} "
             f"| {sc['dur']:.1f}s | {sc['age']} | {sc['title']} | {live} |\n")

L.append("\n---\n")
for i, sc in enumerate(SB["scenes"], 1):
    L.append(f"\n## {i}. {sc['id']} · {sc['title']}\n\n")
    L.append(f"`{int(sc['t_start'])//60}:{int(sc['t_start'])%60:02d}` – "
             f"`{int(sc['t_end'])//60}:{int(sc['t_end'])%60:02d}` · {sc['dur']:.1f}s · "
             f"字幕 {len(sc['cues'])} 条 · 证据：{sc['evidence']}\n\n")
    L.append(f"**旁白**：{sc.get('narration_text')}\n\n")
    L.append(f"**画面**：`{sc['visual']}`（{sc['visual_kind']}）")
    if sc.get("placeholder_label"):
        L.append(f" —— 🔴 {sc['placeholder_label']}")
    L.append("\n")
    if sc.get("on_screen"):
        L.append("\n**上屏**：" + " ｜ ".join(f"`{x}`" for x in sc["on_screen"]) + "\n")
    L.append(f"\n**备注**：{sc['note']}\n")
    if sc["needs_live"]:
        L.append(f"\n> 🔴 待真机：{sc['live_shot_id']}（见 `shot_execution_checklist.md`）\n")
open(os.path.join(RC, "narration_script.md"), "w", encoding="utf-8").write("".join(L))

print(f"✅ srt {n-1} 条 / ass 就绪 / 旁白稿就绪")
print(f"   总长 {SB['total_sec']:.2f}s")

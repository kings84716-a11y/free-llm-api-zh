#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 合成器：assets + audio + ASS → rough_cut_v1.mp4

每个镜头一层 ffmpeg 表达式：
  - 静态卡：慢推（zoompan）让画面不死
  - 动效卡：帧序列按时间切换（瀑布逐项 / 五步点亮 / 印章逐条 / 终端逐行）
  - 全程叠加：右上角角标「物理 24GB · 预算 16GB」+ 帧号进度条
  - 声音：该镜 TTS，按 lead_in 偏移进入轨道，末尾补静音到镜头结束
"""
import json
import os
import subprocess
import sys

RC = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(RC, "assets")
SEG = os.path.join(RC, "segments")
FPS = 30
W, H = 1080, 1920
os.makedirs(SEG, exist_ok=True)

# 镜头 → 画面方案
#   kind: static | frames
PLAN = {
    "s1_hook": dict(kind="static", src="static/mem_bar.png", zoom="in"),
    # 钩子镜：开头 3.2s 直接给「命令 + 27B 拒绝行」，之后才补全表格
    "s2_gate_reject": dict(kind="frames", src="motion/s2_term_", frames=[
        "s2_hook_head.png", "s2_hook_head.png", "s2_term_f09.png", "s2_term_f12.png",
        "s2_term_f15.png", "s2_term_f18.png", "s2_term_fall.png", "s2_term_fall.png"]),
    "s3_verdict": dict(kind="static", src="static/verdict_3tier.png", zoom="in"),
    "s4_waterfall": dict(kind="frames", src="motion/s4_waterfall_f", frames=[
        f"s4_waterfall_f{i}.png" for i in range(7)]),
    "s5_steps": dict(kind="frames", src="motion/s5_steps_f", frames=[
        f"s5_steps_f{i}.png" for i in range(5)]),
    "s6_choice_4b": dict(kind="static", src="static/choice_4b.png", zoom="out"),
    "s7_try_two": dict(kind="static", src="static/try_two.png", zoom="in"),
    "s8_avoid": dict(kind="frames", src="motion/s8_avoid_f", frames=[
        f"s8_avoid_f{i}.png" for i in range(3)]),
    "s9_demo_placeholder": dict(kind="static", src="static/demo_slot.png", zoom="none"),
    "s10_verify": dict(kind="static", src="static/verify_cmds.png", zoom="in"),
    "s11_cta": dict(kind="static", src="static/cta_boundary.png", zoom="out"),
}

BADGE = "物理 24GB · 预算 16GB"


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("❌ CMD FAIL:", " ".join(cmd[:6]))
        print(r.stderr[-2500:])
        sys.exit(1)
    return r


def build_segment(sc, idx, total):
    sid = sc["id"]
    spec = PLAN[sid]
    dur = sc["dur"]
    nframes = int(round(dur * FPS))
    outp = os.path.join(SEG, f"{idx:02d}_{sid}.mp4")
    audio = os.path.join(RC, "audio", f"{sid}.mp3")
    lead = sc["lead_in_sec"]

    inputs = []
    if spec["kind"] == "static":
        # 输入 -t 多加一点余量：真正的裁剪交给输出端（见 cmd 里的 -t），
        # 否则输入流先结束会让 zoompan 少出帧（曾每镜少 2–4s）
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + 0.5:.3f}",
                   "-i", os.path.join(AS, spec["src"])]
        if spec["zoom"] == "in":
            vf = (f"scale={W*2}:-2,zoompan=z='min(zoom+0.00012,1.06)':x='iw/2-(iw/zoom/2)'"
                  f":y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
        elif spec["zoom"] == "out":
            vf = (f"scale={W*2}:-2,zoompan=z='if(lte(zoom,1.0),1.06,max(1.001,zoom-0.00012))'"
                  f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
        else:
            vf = f"scale={W}:{H}:flags=lanczos"
    else:
        # 帧序列：每帧按 (dur/n) 停留 —— 用相同的输入时长 + fps 滤镜精确取帧，
        # 不依赖各输入自身 pts（曾因各输入时长不同导致整段只剩 2.5s）
        hold = dur / len(spec["frames"])
        for f in spec["frames"]:
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{hold + 0.2:.3f}",
                       "-i", os.path.join(AS, "motion", f)]
        # 帧序列：先各自 scale 成独立标签，再 concat（直接串 filter 会丢大部分帧）
        n = len(spec["frames"])
        pre = "".join(f"[{i}:v]scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p[v{i}];"
                      for i in range(n))
        streams = "".join(f"[v{i}]" for i in range(n))
        vf = (pre + f"{streams}concat=n={n}:v=1:a=0,fps={FPS},"
              f"fade=t=in:st=0:d=0.12,fade=t=out:st={max(dur-0.12,0):.2f}:d=0.12")

    # 音频：lead_in 静音 + TTS + 补到镜头结束
    n_in = len(spec.get("frames") or [1])
    inputs += ["-i", audio]
    a_idx = n_in
    af = (f"adelay={int(lead*1000)}|{int(lead*1000)},apad,atrim=0:{dur:.3f},"
          f"asetpts=N/SR/TB,volume=1.0")

    # 角标（右上）+ 底部进度条，画在所有镜头之上
    badge = (
        f"drawbox=x={W-470}:y=100:w=440:h=64:color=0x101820@0.86:t=fill,"
        f"drawtext=fontfile=/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
        f":text='{BADGE}':fontsize=34:fontcolor=0xFFD166:x={W-450}:y=114"
    )
    pw = int(W * idx / total)
    progress = f"drawbox=x=0:y={H-8}:w={pw}:h=8:color=0x1D2836:t=fill,drawbox=x=0:y={H-6}:w={pw}:h=6:color=0x63D2FF@0.9:t=fill"

    if spec["kind"] == "static":
        fc = (f"[0:v]{vf},setsar=1,{badge},{progress},format=yuv420p[v];"
              f"[{a_idx}:a]{af}[a]")
    else:
        # 帧序列的 vf 自带输入标签（[v0][v1]…），不能加 [0:v] 前缀
        fc = f"{vf}[vpre];[vpre]{badge},{progress},format=yuv420p[v];[{a_idx}:a]{af}[a]"

    cmd = ["ffmpeg", "-y", *inputs,
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-t", f"{dur:.3f}",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           outp]
    run(cmd)
    return outp


def main():
    sb = json.load(open(os.path.join(RC, "storyboard.json"), encoding="utf-8"))
    scenes = sb["scenes"]
    total = len(scenes)
    segs = []
    for i, sc in enumerate(scenes, 1):
        p = build_segment(sc, i, total)
        sz = os.path.getsize(p) // 1024
        print(f"  [{i}/{total}] {sc['id']:22s} {sc['dur']:5.1f}s  {sz:5d} KB")
        segs.append(p)

    lst = os.path.join(SEG, "concat.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    rough = os.path.join(SEG, "rough_no_subs.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", rough])

    ass = os.path.join(RC, "subtitles", "rough_cut_v1.ass")
    out = os.path.join(RC, "rough_cut_v1.mp4")
    run(["ffmpeg", "-y", "-i", rough, "-vf", f"ass={ass}", "-c:v", "libx264",
         "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "copy", "-movflags", "+faststart", out])
    print(f"\n✅ {out}")


main()

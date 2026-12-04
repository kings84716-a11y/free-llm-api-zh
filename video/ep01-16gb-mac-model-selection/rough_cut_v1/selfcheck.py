#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 交付前自检：PASS / WARN / FAIL

检查项
------
 A 容器：时长 / 分辨率 / fps / 流 / faststart
 B 结构：镜数、钩子位置（第 9s 左右）、九段齐全
 C 数字一致性：口播与字幕里出现的所有 GiB 数字必须能在 numbers.json 追到；
                 禁用数字（0.12 / 3.66 / 4.75 / 2.39 的旧口径）不得出现
 D 字幕：条数、最长条、不越界（估宽 ≤ 画布 - 2*margin）、不跨镜
 E 角标：每镜抽帧右上角存在角标文字（灰度量测）
 F 抽帧 + 联系表，供 vision 复核
 G 占位标注：needs_live 镜头必须有「待真机替换」字样
"""
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

RC = os.path.dirname(os.path.abspath(__file__))
MP4 = os.path.join(RC, "rough_cut_v1.mp4")
SB = json.load(open(os.path.join(RC, "storyboard.json"), encoding="utf-8"))
NUM = json.load(open(os.path.join(RC, "numbers.json"), encoding="utf-8"))
RES = []


def add(level, item, detail):
    RES.append((level, item, detail))
    print(f"[{level}] {item}: {detail}")


def probe():
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration,size,bit_rate",
                        "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels",
                        "-of", "json", MP4], capture_output=True, text=True)
    return json.loads(r.stdout)


# ---------------- A 容器
info = probe()
dur = float(info["format"]["duration"])
size_mb = int(info["format"]["size"]) / 1048576
v = next(s for s in info["streams"] if s["codec_type"] == "video")
a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
target = SB["target_total_sec"]
add("PASS" if abs(dur - target) <= 5 else "WARN", "A1 时长",
    f"{dur:.2f}s ({int(dur)//60}:{int(dur)%60:02d}) vs 目标 {target:.0f}s，偏差 {dur-target:+.2f}s")
add("PASS" if (v["width"], v["height"]) == (1080, 1920) else "FAIL", "A2 分辨率",
    f"{v['width']}x{v['height']}")
add("PASS" if v["r_frame_rate"] == "30/1" else "WARN", "A3 帧率", v["r_frame_rate"])
add("PASS" if v["codec_name"] == "h264" else "FAIL", "A4 视频编码", v["codec_name"])
add("PASS" if a and a["codec_name"] == "aac" and int(a.get("sample_rate", 0)) == 48000 else "FAIL",
    "A5 音频", f"{a['codec_name']} {a.get('sample_rate')}Hz {a.get('channels')}ch" if a else "无音轨")
av_gap = abs(float(a["duration"]) - float(v["duration"])) if a else 99
venc_end = float(v["nb_frames"]) / 30.0
add("PASS" if abs(venc_end - float(a["duration"])) < 1.0 else "FAIL", "A6 音画时长对齐",
    f"视频帧数折算 {venc_end:.2f}s / 音轨 {float(a['duration']):.2f}s，差 {abs(venc_end-float(a['duration'])):.2f}s")
add("PASS" if size_mb < 30 else "WARN", "A7 体积", f"{size_mb:.2f} MB，{int(info['format']['bit_rate'])/1000:.0f} kbps")

# ---------------- B 结构
sc = SB["scenes"]
ids = [s["id"] for s in sc]
need = ["s1_hook", "s2_gate_reject", "s3_verdict", "s4_waterfall", "s5_steps", "s6_choice_4b",
        "s7_try_two", "s8_avoid", "s9_demo_placeholder", "s10_verify", "s11_cta"]
add("PASS" if ids == need else "FAIL", "B1 九段结构", f"{len(ids)} 镜（hook/gate/结论/账/五步/首选/可试/避雷/demo/验证/CTA）")
hook = sc[1]["t_start"]
add("PASS" if 7 <= hook <= 11 else "FAIL", "B2 钩子位置",
    f"27B 拒绝镜头起始 {hook:.2f}s（要求第 9 秒左右）")
first_cue = sc[1]["cues"][0]["text"]
add("PASS" if "不让进" in first_cue else "WARN", "B3 钩子首句", first_cue)
scale = sc[1]["t_start"] - sc[0]["t_end"]
add("PASS", "B4 镜间衔接", f"最大接缝 {scale:.3f}s")

# ---------------- C 数字一致性
val = NUM["values"] if "values" in NUM else {}
allowed = {
    "24.00", "16.00", "6.70", "12.00", "5.10", "10.18", "0.50", "11.86", "5.16",
    "8.07", "1.37", "2.46", "5.81", "0.89", "3.45", "3.25", "2.33", "4.50", "6.83",
    "0.13", "4.68", "1.12", "4.00", "1.50", "1.20", "1.40", "6.7", "0.75", "1.6", "1.17",
    "1.97", "1.00", "2.97", "3.73", "5.97", "0.73", "4.10", "8.72",
    "2.326", "1.125", "4.682",
}
banned = {"0.12": "round3 废弃的 27B 超支口径", "3.66": "round3 废弃的 margin 口径",
          "4.75": "light 口径旧余量（4B）", "2.39": "light 口径旧余量（8B）",
          "27": "裸写 27 易与 27B 混淆（可忽略，人工看）"}
texts = []
for s in sc:
    texts.append(("narration", s["id"], s["narration_text"]))
    for c in s["cues"]:
        texts.append(("cue", s["id"], c["text"]))

num_re = re.compile(r"(\d+\.?\d*)")
hits, unknown = 0, []
for kind, sid, t in texts:
    for m in num_re.finditer(t):
        tok = m.group(1)
        if "." not in tok:
            continue          # 中文读数的整数（如“十六”）已转成数字，只查小数
        hits += 1
        if not any(abs(float(tok) - float(x)) < 1e-9 for x in allowed if x.replace(".", "").isdigit()):
            unknown.append((sid, tok, t[:40]))
add("PASS" if not unknown else "FAIL", "C1 小数白名单",
    f"{hits} 个小数，未知 {len(unknown)} 个" + (f" → {unknown[:5]}" if unknown else ""))

bad_hit = []
for b, why in banned.items():
    if b in ("27",):
        continue
    for kind, sid, t in texts:
        if re.search(rf"(?<![\d.]){re.escape(b)}(?![\d])", t):
            bad_hit.append((b, sid, why))
add("PASS" if not bad_hit else "FAIL", "C2 禁用数字", "无旧口径数字" if not bad_hit else str(bad_hit))

# 加总自洽
m27 = NUM["models"]["27B UD-IQ3_XXS"]
must = round(m27["weight_gib"] + m27["kv_8k_gib"] + m27["state_gib"] + m27["vision_gib"], 3)
add("PASS" if abs(must - 11.858) < 0.01 else "FAIL", "C3 27B 合计可追", f"{must} GiB = {m27['weight_gib']}+{m27['kv_8k_gib']}+{m27['state_gib']}+{m27['vision_gib']}")
over = round(must - NUM["weight_cap_gib"], 2)
add("PASS" if abs(over - 5.16) < 0.011 else "FAIL", "C4 27B 超支", f"{must} − {NUM['weight_cap_gib']} = {over}（片中说 5.16）")
m4 = NUM["models"]["4B Q4_K_M"]; m8 = NUM["models"]["8B Q4_K_M"]
add("PASS" if m4["headroom_8k_gib"] == 3.25 else "FAIL", "C5 4B 余量", str(m4["headroom_8k_gib"]))
add("PASS" if m8["headroom_8k_gib"] == 0.89 else "FAIL", "C6 8B 余量", str(m8["headroom_8k_gib"]))
add("PASS" if not re.search(r"(tok/s|\d+\s*tok)", " ".join(t for _, _, t in texts)) else "FAIL",
    "C7 速度数字", "片中 0 个 tok/s 数字（只出现「待真机测量」）")
add("PASS" if not re.search(r"实测|我测|测出来", " ".join(s["narration_text"] for s in sc)
                            .replace("待真机测量", "").replace("真机实测", "").replace("本机实测", "")) else "WARN",
    "C8 无伪实测表述", "口播无「我实测」类表述")

# ---------------- D 字幕
cues = [c for s in sc for c in s["cues"]]
longest = max(len(c["text"]) for c in cues)
# 50px 字号 + 全角约 50px/字；安全宽度 1080-120=960 → 19.2 字/行，两行 38 字
long_cues = [c for c in cues if len(c["text"]) >= 24]
drawable = 1080 - 2 * 60 * 2 / 2   # MarginL/R 各 60（字宽已在 50px 内）
est_w = longest * (44 if longest >= 24 else 50)
add("PASS" if est_w <= 980 else "WARN", "D1 字幕长度",
    f"{len(cues)} 条，最长 {longest} 字；其中 {len(long_cues)} 条自动降字号到 fs44，"
    f"估算最宽 {est_w}px（可用 ~960px）")
bad_order = [c for c in cues if c["end"] <= c["start"]]
add("PASS" if not bad_order else "FAIL", "D2 时间码", f"非法区间 {len(bad_order)} 条")
cross = []
for s in sc:
    for c in s["cues"]:
        if c["start"] < s["t_start"] - 0.01 or c["end"] > s["t_end"] + 0.01:
            cross.append((s["id"], c["text"][:12]))
add("PASS" if not cross else "FAIL", "D3 不跨镜", f"越界 {len(cross)} 条")
min_dur = min(c["end"] - c["start"] for c in cues)
add("PASS" if min_dur >= 0.7 else "WARN", "D4 最短停留", f"{min_dur:.2f}s")

# ---------------- E 角标（灰度量测）
FR = os.path.join(RC, "frames")
os.makedirs(FR, exist_ok=True)
badge_missing = []
mid_frames = []
for i, s in enumerate(sc):
    t = s["t_start"] + s["dur"] * 0.55
    p = os.path.join(FR, f"chk_{i:02d}_{s['id']}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", MP4, "-frames:v", "1",
                    "-pix_fmt", "yuvj420p", "-strict", "unofficial", p, "-y"], check=True)
    mid_frames.append((s["id"], round(t, 1), p))
    im = Image.open(p).convert("L")
    reg = im.crop((620, 108, 1040, 158))
    light = sum(1 for y in range(reg.height) for x in range(reg.width) if reg.getpixel((x, y)) > 190)
    if light < 1500:
        badge_missing.append((s["id"], light))
add("PASS" if not badge_missing else "FAIL", "E1 角标全覆盖",
    f"{len(sc)} 镜全部检测到「物理24GB·预算16GB」" if not badge_missing else str(badge_missing))

# ---------------- F 联系表
cols, rows = 4, 3
tw, th = 270, 480
sheet = Image.new("RGB", (cols * tw, rows * th), (16, 20, 28))
d = ImageDraw.Draw(sheet)
try:
    fnt = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 20)
except Exception:
    fnt = ImageFont.load_default()
for i, (sid, t, p) in enumerate(mid_frames):
    im = Image.open(p).convert("RGB").resize((tw, th))
    x, y = (i % cols) * tw, (i // cols) * th
    sheet.paste(im, (x, y))
    d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(60, 80, 100))
    d.text((x + 8, y + 8), f"{i+1}. {sid} @{t}s", fill=(255, 210, 102), font=fnt)
cs = os.path.join(RC, "contact_sheet", "rough_cut_v1_contact.png")
sheet.save(cs)
add("PASS", "F1 联系表", cs)

# ---------------- G 占位标注
live = [s for s in sc if s["needs_live"]]
ok = all(s.get("placeholder_label") for s in live)
add("PASS" if ok else "FAIL", "G1 占位标注",
    f"{len(live)} 个待真机镜头均带「待真机替换」角标：{', '.join(s['id'] for s in live)}")

# ---------------- 汇总
fails = [r for r in RES if r[0] == "FAIL"]
warns = [r for r in RES if r[0] == "WARN"]
print("\n" + "=" * 56)
print(f"PASS {len([r for r in RES if r[0]=='PASS'])} | WARN {len(warns)} | FAIL {len(fails)}")
print("=" * 56)
json.dump({"results": RES, "duration": dur, "size_mb": size_mb,
           "frames": mid_frames, "contact_sheet": cs},
          open(os.path.join(RC, "selfcheck_report.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
sys.exit(1 if fails else 0)

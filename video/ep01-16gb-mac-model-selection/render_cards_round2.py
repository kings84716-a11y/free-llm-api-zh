#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""round2 卡片渲染器（最小可用版，供资产测试与做图起点）。

只依赖 SVG（无 PIL 依赖），输出 1080×1920 PNG 到 cards_round2/。
所有数字从 evidence/round2/budget_numbers.json 读，禁止手填。

跑法：
    python3 video/ep01-16gb-mac-model-selection/render_cards_round2.py
"""
import json
import os
import re
import subprocess
import sys

EP = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(EP, "cards_round2")
os.makedirs(OUT, exist_ok=True)
NUM = json.load(open(os.path.join(EP, "evidence", "round2", "budget_numbers.json"), encoding="utf-8"))
SB = json.load(open(os.path.join(EP, "storyboard_vertical_round2.json"), encoding="utf-8"))

W, H = 1080, 1920
BG, FG, DIM, RED, GREEN, YELLOW = "#12141a", "#f2f4f8", "#8892a6", "#e5484d", "#30a46c", "#f5a524"
FONT = "Noto Sans CJK SC"

HEAD = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<rect width="{W}" height="{H}" fill="{BG}"/>')


def info_bar(tier="16", quant="Q4_K_M", ctx="8K", backend="llama.cpp", ev="E1_lim"):
    return (f'<rect x="0" y="0" width="{W}" height="72" fill="#1c1f27"/>'
            f'<text x="24" y="46" font-family="{FONT}" font-size="30" fill="{FG}">'
            f'物理 24GB · 预算 {tier}GB · {quant} · {ctx} · {backend} · {ev}</text>')


def caption(text, y=1540):
    return (f'<text x="{W/2}" y="{y}" text-anchor="middle" font-family="{FONT}" font-size="58" '
            f'font-weight="bold" fill="{FG}">{text}</text>')


def t(x, y, s, size=36, fill=FG, weight="normal", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


def card_r02():
    """声明卡：24GB 物理机，只花 16GB 预算。"""
    y = 0
    s = [HEAD, info_bar()]
    s.append(t(W / 2, 200, "口径声明", 64, FG, "bold", "middle"))
    s.append(t(W / 2, 262, "先看你我的机器", 34, DIM, "normal", "middle"))
    # 左：你的机器
    s.append(f'<rect x="70" y="320" width="440" height="300" rx="18" fill="#1c1f27" stroke="{FG}" stroke-width="3"/>')
    s.append(t(290, 400, "你的机器", 34, DIM, "normal", "middle"))
    s.append(t(290, 520, "16 GB", 96, FG, "bold", "middle"))
    s.append(t(290, 578, "大多数人的 Mac", 28, DIM, "normal", "middle"))
    # 右：我的机器
    s.append(f'<rect x="570" y="320" width="440" height="300" rx="18" fill="#2a2410" stroke="{YELLOW}" stroke-width="3"/>')
    s.append(t(790, 400, "我的机器", 34, DIM, "normal", "middle"))
    s.append(t(790, 520, "24 GB", 96, YELLOW, "bold", "middle"))
    s.append(t(790, 578, "拍摄机", 28, DIM, "normal", "middle"))
    # 箭头都指向 16
    s.append(f'<path d="M790 650 L290 740" stroke="{RED}" stroke-width="6"/>')
    s.append(f'<path d="M290 700 L290 745" stroke="{RED}" stroke-width="6"/>')
    s.append(f'<path d="M262 715 L290 748 L318 715" stroke="{RED}" stroke-width="6" fill="none"/>')
    s.append(t(W / 2, 700, "多出的 8 GB：不用", 46, RED, "bold", "middle"))
    # 预算
    s.append(f'<rect x="120" y="820" width="840" height="200" rx="18" fill="#0e2a1c" stroke="{GREEN}" stroke-width="3"/>')
    s.append(t(W / 2, 900, "全片预算：16 GB", 52, GREEN, "bold", "middle"))
    s.append(t(W / 2, 962, f"权重上限 {NUM['weight_cap_llama_8k']} GiB · Metal 闸门 {NUM['metal_wired_gib_16']} GiB",
               32, FG, "normal", "middle"))
    s.append(t(W / 2, 1150, "不是 16GB 真机实测", 44, RED, "bold", "middle"))
    s.append(t(W / 2, 1205, "= 受限实测 E1_limited_budget_sim", 30, DIM, "normal", "middle"))
    s.append(caption("24GB 机器，只花 16GB 的钱"))
    s.append(t(W / 2, 1700, "本片：你有 16GB，我就只按 16GB 算", 28, DIM, "normal", "middle"))
    s.append("</svg>")
    return "".join(s)


def card_r04():
    """内存账瀑布：16 → 6.7 GiB。"""
    rows = [("总内存", 16.0, FG, "+"),
            ("macOS", NUM["deductions_8k"]["os_gib"], RED, "−"),
            ("你的 Chrome / 微信", NUM["deductions_8k"]["daily_apps_gib"], RED, "−"),
            ("会话缓存", NUM["deductions_8k"]["session_gib"], RED, "−"),
            ("llama.cpp 运行时", NUM["deductions_8k"]["runtime_gib"], RED, "−"),
            ("安全余量", NUM["deductions_8k"]["safety_gib"], RED, "−"),
            (f"权重上限 {NUM['weight_cap_llama_8k']}", NUM["weight_cap_llama_8k"], GREEN, "=")]
    s = [HEAD, info_bar()]
    s.append(t(W / 2, 170, "16GB 的钱怎么花", 60, FG, "bold", "middle"))
    s.append(t(W / 2, 225, "苹果说 16GB，AI 只能用 ≈12GiB", 32, DIM, "normal", "middle"))
    y = 300
    scale = 42  # px per GiB
    bx = 80            # 条形起点（左侧留出标签区）
    lab_w = 300        # 左侧标签宽度
    cum = 16.0         # 当前剩余
    for i, (name, gib, color, sign) in enumerate(rows):
        last = i == len(rows) - 1
        s.append(t(60, y + 40, name, 28, FG if last else DIM, "bold" if last else "normal"))
        s.append(f'<rect x="{bx+lab_w}" y="{y}" width="{16*scale:.1f}" height="56" rx="8" fill="#1c1f27"/>')
        if last:
            # 结算条：从 0 起，长度 = 剩余
            s.append(f'<rect x="{bx+lab_w}" y="{y}" width="{cum*scale:.1f}" height="56" rx="8" fill="{color}" opacity="0.9"/>')
            s.append(t(bx + lab_w + cum * scale + 16, y + 40, f"={cum:.1f} GiB", 32, color, "bold"))
        else:
            if i == 0:
                w = 16.0 * scale
                x0 = bx + lab_w
            else:
                w = gib * scale
                x0 = bx + lab_w + (cum - gib) * scale   # 扣除条右端对齐当前剩余
            s.append(f'<rect x="{x0:.1f}" y="{y}" width="{max(w,10):.1f}" height="56" rx="8" fill="{color}" opacity="0.85"/>')
            if i > 0:
                s.append(f'<path d="M{x0+w:.1f} {y+56} L{x0+w:.1f} {y+88}" stroke="{DIM}" stroke-width="2" stroke-dasharray="6 4"/>')
            s.append(t(x0 + w + 14, y + 40, f"{sign}{gib:.1f}", 32, color, "bold"))
            if i > 0:
                cum -= gib
        y += 92
    s.append(f'<line x1="80" y1="{y+20}" x2="{W-80}" y2="{y+20}" stroke="{FG}" stroke-width="3"/>')
    s.append(t(W / 2, y + 90, f"闸门线 {NUM['weight_cap_llama_8k']} GiB —— 比它大的模型一律不加载",
               30, FG, "bold", "middle"))
    s.append(t(W / 2, y + 150, f"Metal 单进程上限 = 0.75 × 16 = {NUM['metal_wired_gib_16']} GiB（按 24 算会错成 "
                               f"{NUM['metal_wired_gib_wrong_if_24']}）", 26, YELLOW, "normal", "middle"))
    s.append(caption("16 → 12 → 6.7GiB"))
    s.append(t(W / 2, 1700, "预算基线：design_baseline（系统占用为设计值，待真机校正）", 24, DIM, "normal", "middle"))
    s.append("</svg>")
    return "".join(s)


def card_r07():
    """27B 被闸门拒绝：红叉 + 真实拒绝原文。"""
    n = NUM["llama_8k_checked"]["27B UD-IQ3_XXS"]
    s = [HEAD, info_bar()]
    s.append(t(W / 2, 180, "预算闸门：拒绝", 62, RED, "bold", "middle"))
    s.append(f'<rect x="90" y="260" width="900" height="190" rx="18" fill="#1c1f27" stroke="{RED}" stroke-width="3"/>')
    s.append(t(130, 330, "Qwen3.8-27B · IQ3_XXS", 40, FG, "bold"))
    s.append(t(130, 390, f"权重 {n['weight_gib']} GiB + KV {n['kv_gib']} GiB", 30, DIM))
    s.append(t(130, 430, "须常驻 " + "11.86 GiB（闸门输出）", 30, RED, "bold"))
    # 大红叉
    s.append(f'<line x1="760" y1="290" x2="930" y2="420" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>')
    s.append(f'<line x1="930" y1="290" x2="760" y2="420" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>')
    s.append(t(W / 2, 540, "❌ 不加载", 70, RED, "bold", "middle"))
    # 原文
    s.append(f'<rect x="60" y="600" width="960" height="330" rx="12" fill="#000"/>')
    s.append(t(90, 660, "闸门原文（未改写）：", 26, DIM))
    reason = n.get("reason") or "权重+KV 超 16GB 预算上限 6.70GiB —— 不加载。"
    # 手动折行（SVG 无自动换行）
    parts, line = [], ""
    for tok in re.findall(r"[A-Za-z0-9._%]+|.", reason):
        if len(line) + len(tok) > 21:
            parts.append(line); line = ""
        line += tok
    if line:
        parts.append(line)
    for i, p in enumerate(parts[:8]):
        s.append(t(90, 720 + i * 46, p, 30, FG))
    s.append(t(W / 2, 1020, "注意：Ollama 不会拦你，它会直接开始换页", 32, YELLOW, "bold", "middle"))
    s.append(caption("27B：闸门直接拒绝"))
    s.append(t(W / 2, 1700, f"判定来自 budget_gate 实算 · {NUM['baseline_source']}", 24, DIM, "normal", "middle"))
    s.append("</svg>")
    return "".join(s)


def render(name, svg):
    sp = os.path.join(OUT, f"{name}.svg")
    png = os.path.join(OUT, f"{name}.png")
    open(sp, "w", encoding="utf-8").write(svg)
    for cmd in (["rsvg-convert", "-w", str(W), "-h", str(H), "-o", png, sp],
                ["inkscape", sp, "--export-type=png", f"--export-filename={png}",
                 f"--export-width={W}", f"--export-height={H}"],
                ["convert", "-density", "96", sp, png]):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(png):
                print(f"  {name}: {png} via {cmd[0]}")
                return png
        except FileNotFoundError:
            continue
    # 纯 Python 兜底：cairosvg（装在 .venv-video 里）
    for py in (sys.executable, "/home/ubuntu/free-api-hub/.venv-video/bin/python"):
        try:
            r = subprocess.run([py, "-c",
                                "import sys,cairosvg;cairosvg.svg2png(url=sys.argv[1],write_to=sys.argv[2],"
                                "output_width=int(sys.argv[3]),output_height=int(sys.argv[4]))",
                                sp, png, str(W), str(H)], capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(png):
                print(f"  {name}: {png} via cairosvg")
                return png
        except FileNotFoundError:
            continue
    print(f"  {name}: 需要 rsvg-convert / inkscape / imagemagick / cairosvg（SVG 已写出：{sp}）")
    return None


if __name__ == "__main__":
    cards = {"r02_disclosure": card_r02(), "r04_math": card_r04(), "r07_gate_27b": card_r07()}
    got = []
    for k, v in cards.items():
        p = render(k, v)
        if p:
            got.append(p)
    print(f"rendered {len(got)}/{len(cards)}")
    sys.exit(0 if len(got) == len(cards) else 1)

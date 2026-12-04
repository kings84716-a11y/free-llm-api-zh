#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rough-cut-v1 视觉资产渲染器（HTML/CSS → PNG，1080x1920 全画布）。

为什么用 HTML 而不是 PIL：中文字体、多行排版、精确对齐都是 CSS 的强项；
PIL 手算换行在本项目已经崩过一次（字幕压数据）。

三类资产
--------
  static/*.png      数据卡（钩子/结论/瀑布/五步/首选/可试/避雷/命令/CTA）
  term/*.png        模拟终端样式（**占位**，不是真机截图，角标必带「待真机替换」）
  motion/<id>_f*.png 需要动效的镜头烘焙成帧序列（瀑布逐项、印章、逐字点亮）
"""
import asyncio
import json
import os
import subprocess
import sys

from playwright.async_api import async_playwright

RC = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
N = json.load(open(os.path.join(RC, "numbers.json"), encoding="utf-8"))
M = N["models"]
V = dict(
    phy=N["physical_ram_gb"], bud=N["budget_ram_gb"], cap=N["weight_cap_gib"],
    wired=N["metal_wired_gib_16"], cap_lms=N["lms_weight_cap_gib"],
    os=N["baseline"]["os_gib"], apps=N["baseline"]["daily_apps_gib"],
    sess=N["baseline"]["session_gib"], rt=N["baseline"]["runtime_gib"],
    safe=N["baseline"]["safety_gib"],
)

# 安全区：抖音右侧 120px 按钮条、底部 420px 字幕区 → 内容区 1080 x (0..1420)
SAFE_BOTTOM = 1420

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:#0b0f14;overflow:hidden}
body{font-family:"Noto Sans CJK SC","Noto Sans SC",sans-serif;color:#e8eef7;
     -webkit-font-smoothing:antialiased;font-weight:500}
.wrap{position:absolute;inset:0}
.bar{position:absolute;left:0;right:0;top:0;height:86px;background:#111823;
     border-bottom:2px solid #1f2b3d;display:flex;align-items:center;
     justify-content:space-between;padding:0 34px;font-size:30px;color:#8fa3bd;letter-spacing:.5px}
.bar b{color:#ffd166;font-weight:700;font-size:32px}
.tag{font-size:24px;padding:6px 14px;border-radius:8px;background:#3a1f1f;color:#ff8a8a;
     border:1px solid #6b2b2b;letter-spacing:.5px}
.tag.blue{background:#132639;color:#7fc4ff;border-color:#22476b}
.tag.green{background:#122e22;color:#6ee7a8;border-color:#20553c}
.stage{position:absolute;left:0;right:0;top:86px;height:%dpx;padding:40px 56px}
h1{font-size:76px;line-height:1.18;font-weight:900;letter-spacing:-1px}
h2{font-size:58px;line-height:1.2;font-weight:900}
.sub{font-size:34px;color:#8fa3bd;line-height:1.5;margin-top:18px}
.hl{color:#ffd166}.red{color:#ff6b6b}.green{color:#6ee7a8}.cyan{color:#63d2ff}
.mono{font-family:"Noto Sans Mono CJK SC","DejaVu Sans Mono",monospace}
.card{background:#141b26;border:2px solid #223040;border-radius:22px;padding:34px 38px}
.footerbar{position:absolute;left:0;right:0;top:%dpx;height:%dpx;background:#0b0f14}
""" % (SAFE_BOTTOM - 86, SAFE_BOTTOM, H - SAFE_BOTTOM)


def topbar(right_html, left="EP01 · 16GB Mac 选型"):
    return (f'<div class="bar"><span>{left}</span><span>{right_html}</span></div>')


def env_badge():  # 物理 24 / 预算 16 —— 由 ffmpeg drawbox 单独叠加，卡片里不重复
    return ""


def page(inner, extra_css=""):
    return (f"<!doctype html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}{extra_css}</style></head><body><div class='wrap'>{inner}</div></body></html>")


# ------------------------------------------------------------------ 工具
def row(label, weight, verdict, extra="", cls=""):
    col = "#6ee7a8" if verdict == "✅" else "#ff6b6b"
    return (f'<div class="r {cls}"><span class="rl">{label}</span>'
            f'<span class="rw mono">{weight}</span>'
            f'<span class="rv" style="color:{col}">{verdict}</span>'
            f'<span class="rx">{extra}</span></div>')


ROWS_CSS = """
.r{display:flex;align-items:center;gap:18px;padding:19px 0;border-bottom:1px solid #1d2836;font-size:33px}
.rl{flex:1;font-weight:700}.rw{width:120px;text-align:right;color:#63d2ff;font-size:31px}
.rv{width:52px;text-align:center;font-size:34px;font-weight:900}
.rx{width:200px;text-align:right;font-size:27px;color:#8fa3bd}
"""

# ============================================================ 1 · 钩子
SCREEN_1 = page(
    topbar('<span class="tag">预算账 E2</span>') +
    f"""
<div class="stage" style="padding-top:120px">
  <h1 style="font-size:88px">网上都说<br><span class="hl">16GB 能跑 27B</span></h1>
  <div style="margin-top:70px" class="card">
    <div style="font-size:30px;color:#8fa3bd;margin-bottom:18px">预算闸门 · 上下文 8K</div>
    <div style="font-size:44px;font-weight:900;margin-bottom:26px">Qwen3.8-27B · UD-IQ3_XXS</div>
    <div class="mono" style="font-size:32px;color:#63d2ff;line-height:1.75">
      权重        {M['27B UD-IQ3_XXS']['weight_gib']:.2f} GiB<br>
      KV (8K)     {M['27B UD-IQ3_XXS']['kv_8k_gib']:.2f} GiB<br>
      状态 + 视觉塔 {(M['27B UD-IQ3_XXS']['state_gib']+M['27B UD-IQ3_XXS']['vision_gib']):.3f} GiB<br>
      <span style="color:#ffd166">合计        11.86 GiB</span><br>
      预算上限    {V['cap']:.2f} GiB
    </div>
    <div style="margin-top:30px;font-size:60px;font-weight:900;color:#ff6b6b;letter-spacing:2px">
      ⛔ 拒绝加载 · 超 {M['27B UD-IQ3_XXS']['over_8k_gib']:.2f} GiB
    </div>
  </div>
  <div class="sub" style="margin-top:40px;font-size:36px;color:#ff8a8a">
    不是慢，是预算里放不下 —— 今天先说结论
  </div>
</div>
""")

# ============================================================ 2 · 模拟终端（占位）
TERM_CELLS = [
    (0, "27B UD-IQ3_XXS  Q3     10.18   0.50   11.86  ⛔ 拒绝  [over_budget]"),
    (1, "14B Q3_K_M              Q3      6.82   1.25    8.07  ⛔ 拒绝  [over_budget]"),
    (2, "8B  Q4_K_M              Q4      4.68   1.12    5.81  ✅ 放行"),
    (3, "4B  Q4_K_M              Q4      2.33   1.12    3.45  ✅ 放行"),
]
TERM_BODY = f"""
==============================================
16GB 预算闸门（模拟 16GB，物理内存不参与计算）
backend=llama.cpp
基线来源：design_baseline  (设计假设，偏乐观)
  16.0 − 系统 4.0 − 日常App 1.5 − 杂项 1.2
       − 运行时 1.4 − 安全 1.2 = 权重上限 {V['cap']} GiB
  Metal wired 闸门 = 0.75×16 = {V['wired']} GiB（按 16 算，不是 24）
==============================================

## 上下文 8K
模型                    权重     KV    合计  判定
27B UD-IQ3_XXS         10.18   0.50   11.86  ⛔ 拒绝 [over_budget]
    超 16GB 预算上限 6.70GiB（多了 5.16GiB）
    预算里已经扣掉系统/日常 App/运行时/KV/安全余量 —— 不加载。
14B Q3_K_M              6.82   1.25    8.07  ⛔ 拒绝 [over_budget]
    超 16GB 预算上限 6.70GiB（多了 1.37GiB）
8B  Q4_K_M              4.68   1.12    5.81  ✅ 放行（余 0.89GiB）
4B  Q4_K_M              2.33   1.12    3.45  ✅ 放行（余 3.25GiB）

注意：这是**预算账（E2）**，不是实测。
放行 ≠ 一定不换页。
"""
TERM_LINES = TERM_BODY.split("\n")


def term_page(n_lines):
    shown = "\n".join(TERM_LINES[:n_lines])
    echo = '<span style="color:#6ee7a8">$</span> <span style="color:#e8eef7">python3 budget_gate.py --candidates evidence/fit_table.json</span>'
    return page(
        '<div class="bar"><span>模拟终端输出 · 复刻 budget_gate.py 格式</span>'
        '<span class="tag">待真机替换</span></div>'
        f"""
<div class="stage" style="padding-top:20px">
  <div class="card" style="margin-bottom:18px;border-color:#6b2b2b;background:#1d1010;padding:20px 24px">
    <div style="font-size:40px;font-weight:900;color:#ff6b6b;line-height:1.3">
      ⛔ 27B UD-IQ3_XXS 拒绝加载
    </div>
    <div class="mono" style="font-size:26px;color:#ffb3b3;margin-top:8px">
      11.86 GiB &gt; 上限 6.70 GiB（超 5.16 GiB）· over_budget
    </div>
  </div>
  <div class="card" style="background:#080b0f;border-color:#2a3a4d;padding:26px 24px">
    <div style="display:flex;gap:12px;margin-bottom:18px">
      <span style="width:22px;height:22px;border-radius:50%;background:#ff5f57"></span>
      <span style="width:22px;height:22px;border-radius:50%;background:#febc2e"></span>
      <span style="width:22px;height:22px;border-radius:50%;background:#28c840"></span>
      <span style="margin-left:16px;font-size:22px;color:#5b6b7f">bash — 88x46</span>
    </div>
    <div class="mono" style="font-size:24px;line-height:1.38;color:#c9d6e5;white-space:pre-wrap">{echo}
<span style="color:#5b6b7f">{shown}</span><span style="color:#6ee7a8">▊</span></div>
  </div>
  <div style="margin-top:22px;font-size:26px;color:#7d8ea3;line-height:1.5">
    占位素材：本屏是按 budget_gate.py 真实输出格式排版的模拟终端，<br>
    <b style="color:#ff8a8a">不是真机截图</b>，待 Mac 真机录屏后整段替换。
  </div>
</div>
""", extra_css=".stage{height:1334px}")


# ============================================================ 3 · 结论三档
SCREEN_3 = page(
    topbar('<span class="tag green">E2 预算账</span>') +
    f"""
<div class="stage" style="padding-top:60px">
  <h2 style="font-size:54px;color:#8fa3bd">16GB Mac · 8K · llama.cpp</h2>
  <h1 style="margin-top:14px">结论就三档</h1>
  <div class="card" style="margin-top:44px;border-color:#20553c;background:#0f1d16">
    <div style="font-size:34px;color:#8fa3bd">推荐档</div>
    <div style="font-size:64px;font-weight:900;color:#6ee7a8;margin-top:6px">4B Q4_K_M · 主力</div>
    <div class="mono" style="font-size:31px;color:#c9d6e5;margin-top:14px">2.33 + 1.12 = 3.45 GiB　余量 {M['4B Q4_K_M']['headroom_8k_gib']:.2f} GiB</div>
  </div>
  <div class="card" style="margin-top:22px;border-color:#6b5a20;background:#1d1809">
    <div style="font-size:34px;color:#8fa3bd">上限档 · 能装但贴边</div>
    <div style="font-size:60px;font-weight:900;color:#ffd166;margin-top:6px">8B Q4_K_M</div>
    <div class="mono" style="font-size:31px;color:#c9d6e5;margin-top:14px">4.68 + 1.12 = 5.81 GiB　余量 <b class="red">{M['8B Q4_K_M']['headroom_8k_gib']:.2f} GiB</b></div>
  </div>
  <div class="card" style="margin-top:22px;border-color:#6b2b2b;background:#1d1010">
    <div style="font-size:34px;color:#8fa3bd">别装档</div>
    <div style="font-size:60px;font-weight:900;color:#ff6b6b;margin-top:6px">14B 及以上</div>
    <div class="mono" style="font-size:31px;color:#c9d6e5;margin-top:14px">14B Q3_K_M 超预算 {M['14B Q3_K_M']['over_8k_gib']:.2f} GiB</div>
  </div>
  <div class="sub" style="margin-top:36px">依据：16GB 内存瀑布账 + 预算闸门（E2，非实测）</div>
</div>
""")

# ============================================================ 4 · 瀑布（帧序列）
WF_ITEMS = [
    ("16.0", "机器预算（按 16GB 算）", "#e8eef7", 16.0),
    ("−4.0", "系统 macOS", "#63d2ff", 4.0),
    ("−1.5", "日常 App 常驻（heavy）", "#63d2ff", 1.5),
    ("−1.2", "会话 / 杂项", "#63d2ff", 1.2),
    ("−1.4", "推理运行时（最坏值）", "#63d2ff", 1.4),
    ("−1.2", "安全余量", "#63d2ff", 1.2),
]


def waterfall_page(step):
    """step=0..6：0 只有总数，1..5 逐项减，6 显示结果 + wired 注解"""
    shown = WF_ITEMS[:step + 1]
    rows = ""
    run = 16.0
    for i, (num, lab, col, dec) in enumerate(shown):
        if i > 0:
            run -= dec
        rows += (f'<div class="wfr"><span class="num mono" style="color:{col}">{num}</span>'
                 f'<span class="lab">{lab}</span>'
                 f'<span class="bar"><i style="width:{max(run/16*100,4):.1f}%;'
                 f'background:{col}"></i></span></div>')
    res = ""
    if step >= 6:
        res = f"""
<div class="card" style="margin-top:38px;border-color:#20553c;background:#0f1d16">
  <div style="font-size:32px;color:#8fa3bd">能放权重的上限</div>
  <div class="mono" style="font-size:96px;font-weight:900;color:#6ee7a8;line-height:1.1">{V['cap']} GiB</div>
  <div style="font-size:30px;color:#c9d6e5;margin-top:10px">16 − 4.0 − 1.5 − 1.2 − 1.4 − 1.2 = {V['cap']}</div>
</div>
<div class="card" style="margin-top:20px;border-color:#22476b;background:#0f1a26">
  <div style="font-size:30px;color:#7fc4ff">Metal wired 闸门 = 0.75 × 16 = {V['wired']} GiB</div>
  <div style="font-size:27px;color:#8fa3bd;margin-top:8px">按 16 算，不是按 24 算</div>
</div>"""
    return page(
        topbar('<span class="tag blue">基线=设计值</span>') +
        f"""
<div class="stage" style="padding-top:50px">
  <h1 style="font-size:66px">16GB 不是全给模型</h1>
  <div class="card" style="margin-top:34px;padding:28px 32px">{rows}</div>{res}
</div>
""", extra_css="""
.wfr{display:flex;align-items:center;gap:18px;padding:15px 0;border-bottom:1px solid #1d2836}
.wfr:last-child{border-bottom:none}
.num{width:150px;font-size:48px;font-weight:900}
.lab{flex:1;font-size:30px;color:#c9d6e5}
.bar{width:250px;height:26px;background:#1b2532;border-radius:13px;overflow:hidden}
.bar i{display:block;height:100%}
""")


# ============================================================ 5 · 五步
def five_steps(step):
    STEPS = [
        ("①", "看机器", "sysctl -n hw.memsize hw.model", "16 / 24 / 32 / 48 GB"),
        ("②", "量基线", "ps -axo rss=,comm= | awk …", "日常 App 常驻占多少"),
        ("③", "定用途", "聊天 / 代码 / 看图 / 离线", "只选一个主用途"),
        ("④", "选后端+量化", f"llama.cpp {V['cap']} vs LM Studio {V['cap_lms']}", "GGUF Q4_K_M 起步"),
        ("⑤", "验证", "吞吐 / 内存压力 / swap", "流畅 / 只能演示 / 不推荐"),
    ]
    rows = ""
    for i, (n, t, cmd, out) in enumerate(STEPS):
        on = i <= step
        cls = "on" if on else "off"
        rows += (f'<div class="st {cls}"><span class="sn">{n}</span>'
                 f'<div class="sb"><div class="stt">{t}</div>'
                 f'<div class="sc mono">{cmd}</div></div>'
                 f'<div class="so">{out}</div></div>')
    return page(
        topbar('<span class="tag green">可照做</span>') +
        f"""
<div class="stage" style="padding-top:40px">
  <h1 style="font-size:64px">五步，自己算出该装哪个</h1>
  <div style="margin-top:30px">{rows}</div>
</div>
""", extra_css="""
.st{display:flex;align-items:center;gap:20px;padding:26px 26px;margin-bottom:16px;
    border-radius:18px;background:#141b26;border:2px solid #223040;transition:.2s}
.st.off{opacity:.28}
.st.on{border-color:#2d5a43}
.sn{width:62px;height:62px;border-radius:50%;background:#1e3a2c;color:#6ee7a8;
    display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:900;flex:none}
.sb{flex:1}
.stt{font-size:42px;font-weight:900}
.sc{font-size:25px;color:#63d2ff;margin-top:6px}
.so{width:230px;font-size:26px;color:#8fa3bd;text-align:right;line-height:1.35}
""")


# ============================================================ 6 · 首选 4B
SCREEN_6 = page(
    topbar('<span class="tag green">E2 预算账</span>') +
    f"""
<div class="stage" style="padding-top:44px">
  <h1 style="font-size:70px">首选：4B Q4_K_M</h1>
  <div class="card" style="margin-top:30px">
    <div class="mono" style="font-size:33px;line-height:1.85;color:#c9d6e5">
      权重          <span class="cyan">{M['4B Q4_K_M']['weight_gib']:.2f} GiB</span><br>
      KV @8K        <span class="cyan">{M['4B Q4_K_M']['kv_8k_gib']:.2f} GiB</span><br>
      合计          <span class="hl">3.45 GiB</span><br>
      上限          <span class="hl">{V['cap']:.2f} GiB</span><br>
      <span style="color:#6ee7a8">余量          {M['4B Q4_K_M']['headroom_8k_gib']:.2f} GiB</span>
    </div>
  </div>
  <div style="margin-top:26px;font-size:31px;color:#8fa3bd;line-height:1.55">
    这 {M['4B Q4_K_M']['headroom_8k_gib']:.2f} GiB 就是你还能开浏览器、开编辑器的地方。
  </div>
  <div class="card" style="margin-top:30px;border-color:#6b2b2b;background:#1d1010">
    <div style="font-size:32px;color:#ff8a8a;font-weight:900">上下文别贪：同一个模型拉到 32K</div>
    <div class="mono" style="font-size:30px;color:#c9d6e5;margin-top:14px;line-height:1.8">
      权重 {M['4B Q4_K_M']['weight_gib']:.2f} + KV {M['4B Q4_K_M']['kv_32k_gib']:.2f} = <b class="red">6.83 GiB</b><br>
      超上限 <b class="red">{M['4B Q4_K_M']['over_32k_gib']:.2f} GiB</b> → ⛔ 不放行
    </div>
  </div>
</div>
""")

# ============================================================ 7 · 两个可试
SCREEN_7 = page(
    topbar('<span class="tag blue">E2 预算账</span>') +
    f"""
<div class="stage" style="padding-top:44px">
  <h1 style="font-size:66px">两个可以试<br><span style="font-size:40px;color:#8fa3bd;font-weight:500">但要知道代价</span></h1>
  <div class="card" style="margin-top:30px;border-color:#6b5a20;background:#1d1809">
    <div style="display:flex;justify-content:space-between;align-items:baseline">
      <span style="font-size:48px;font-weight:900;color:#ffd166">8B Q4_K_M</span>
      <span class="tag" style="background:#2a220c;color:#ffd166;border-color:#6b5a20">上限</span>
    </div>
    <div class="mono" style="font-size:30px;color:#c9d6e5;margin-top:14px">
      {M['8B Q4_K_M']['weight_gib']:.2f} + {M['8B Q4_K_M']['kv_8k_gib']:.2f} = 5.81　余 <b class="red">{M['8B Q4_K_M']['headroom_8k_gib']:.2f} GiB</b>
    </div>
    <div style="font-size:28px;color:#ff8a8a;margin-top:8px">几乎等于没有，多开一点就压不动</div>
  </div>
  <div class="card" style="margin-top:22px;border-color:#20553c;background:#0f1d16">
    <div style="display:flex;justify-content:space-between;align-items:baseline">
      <span style="font-size:48px;font-weight:900;color:#6ee7a8">3.8B Q3_K_M</span>
      <span class="tag green">最宽松</span>
    </div>
    <div class="mono" style="font-size:30px;color:#c9d6e5;margin-top:14px">
      {M['3.8B Q3_K_M']['weight_gib']:.2f} + {M['3.8B Q3_K_M']['kv_8k_gib']:.2f} = 2.97　余 <b class="green">{M['3.8B Q3_K_M']['headroom_8k_gib']:.2f} GiB</b>
    </div>
    <div style="font-size:28px;color:#8fa3bd;margin-top:8px">
      32K 也还在预算内（余 {M['3.8B Q3_K_M']['headroom_32k_gib']:.2f} GiB）
    </div>
  </div>
  <div style="margin-top:26px;font-size:30px;color:#8fa3bd;line-height:1.55">
    速度：<b style="color:#ffd166">待真机测量</b> —— 本期不放任何 tok/s 数字<br>
    （没有同模型、同量化、同机型的可靠数据，不跨模型借用）
  </div>
</div>
""")

# ============================================================ 8 · 避雷（印章帧）
AVOID = [
    ("14B Q3_K_M", f"超 {M['14B Q3_K_M']['over_8k_gib']:.2f} GiB"),
    ("27B UD-IQ3_XXS", f"超 {M['27B UD-IQ3_XXS']['over_8k_gib']:.2f} GiB"),
    ("7B Q4_K_M", f"超 {M['7B Q4_K_M']['over_8k_gib']:.2f} GiB"),
]


def avoid_page(n):
    rows = ""
    for i, (nm, over) in enumerate(AVOID):
        on = i < n
        rows += (f'<div class="av {"on" if on else ""}"><span class="avn">{nm}</span>'
                 f'<span class="avo">{over}</span></div>')
    return page(
        topbar('<span class="tag" style="background:#3a1f1f">⛔ 别装</span>') +
        f"""
<div class="stage" style="padding-top:50px">
  <h1 style="font-size:72px">16GB 上要避开的</h1>
  <div style="margin-top:34px">{rows}</div>
  <div class="sub" style="margin-top:40px;font-size:34px;color:#ffd166;line-height:1.6">
    看到有人推荐 16G 装这些，<br>先让他报<b>上下文</b>和<b>量化档</b>。
  </div>
</div>
""", extra_css="""
.av{display:flex;justify-content:space-between;align-items:center;padding:38px 34px;
    margin-bottom:18px;border-radius:20px;background:#141b26;border:2px solid #223040;opacity:.16}
.av.on{opacity:1;border-color:#6b2b2b;background:#1d1010;
       box-shadow:inset 0 0 0 2px rgba(255,107,107,.15)}
.avn{font-size:46px;font-weight:900}
.avo{font-size:40px;font-weight:900;color:#ff6b6b}
""")


# ============================================================ 9 · demo 占位
SCREEN_9 = page(
    topbar('<span class="tag">待真机拍摄</span>') +
    """
<div class="stage" style="padding-top:90px">
  <h1 style="font-size:70px">装完能干嘛？</h1>
  <div style="margin-top:26px;font-size:34px;color:#8fa3bd;line-height:1.55">
    这一段要给你看三个真实任务。
  </div>
  <div style="margin-top:60px;border:4px dashed #3a4a5e;border-radius:26px;
              padding:70px 40px;text-align:center;background:#0e141c">
    <div style="font-size:120px;margin-bottom:10px">🎬</div>
    <div style="font-size:52px;font-weight:900;color:#8fa3bd">DEMO 占位</div>
    <div style="font-size:30px;color:#5b6b7f;margin-top:16px;line-height:1.6">
      待真机拍摄 · 不含任何实测画面<br>拍完替换本卡
    </div>
  </div>
  <div style="margin-top:50px">
    <div class="dm">① 改一封邮件（中英混排）</div>
    <div class="dm">② 读一篇长文并抽要点</div>
    <div class="dm">③ 写 20 行脚本</div>
  </div>
  <div style="margin-top:34px;font-size:32px;color:#ffd166">
    速度 / 内存：<b>待真机测量</b>
  </div>
</div>
""", extra_css="""
.dm{font-size:34px;color:#c9d6e5;padding:18px 26px;background:#141b26;border-radius:14px;
    margin-bottom:12px;border:1px solid #223040}
""")

# ============================================================ 10 · 验证命令
SCREEN_10 = page(
    topbar('<span class="tag green">可照做 · 通用命令</span>') +
    f"""
<div class="stage" style="padding-top:40px">
  <h1 style="font-size:64px">装完，自己验四步</h1>
  <div class="card" style="margin-top:28px;background:#080b0f;border-color:#2a3a4d">
    <div class="mono" style="font-size:29px;line-height:1.95;color:#c9d6e5">
<span style="color:#6ee7a8">$</span> sysctl -n hw.memsize hw.model<br>
<span style="color:#6ee7a8">$</span> llama-server -m model.gguf -c 8192<br>
<span style="color:#6ee7a8">$</span> llama-bench -m model.gguf -p 512 -n 128<br>
<span style="color:#6ee7a8">$</span> vm_stat | head -8<br>
<span style="color:#6ee7a8">$</span> memory_pressure | tail -3
    </div>
  </div>
  <div style="margin-top:26px">
    <div class="vk"><b>加载</b> 权重读进来了吗</div>
    <div class="vk"><b>吞吐</b> prompt / 生成 两个数</div>
    <div class="vk"><b>swap</b> 别从 0 起涨</div>
    <div class="vk"><b>压力</b> 绿 → 黄就降档</div>
  </div>
  <div class="card" style="margin-top:28px;border-color:#6b5a20;background:#1d1809">
    <div style="font-size:36px;font-weight:900;color:#ffd166;line-height:1.45">
      ⚠ 闸门放行，<br>不等于你的 16G 一定不换页
    </div>
  </div>
  <div style="margin-top:20px;font-size:25px;color:#7d8ea3">命令是通用 llama.cpp 用法，不是本机输出</div>
</div>
""", extra_css="""
.vk{font-size:31px;color:#c9d6e5;padding:12px 0;border-bottom:1px solid #1d2836}
.vk b{display:inline-block;width:120px;color:#63d2ff}
""")

# ============================================================ 11 · CTA + 声明
SCREEN_11 = page(
    topbar('<span class="tag">证据边界</span>') +
    f"""
<div class="stage" style="padding-top:80px">
  <h1 style="font-size:76px">你的机器<br>能不能跑？</h1>
  <div style="margin-top:40px;font-size:42px;color:#ffd166;font-weight:900;line-height:1.5">
    报：机型 + 内存 + 用途
  </div>
  <div style="margin-top:16px;font-size:30px;color:#8fa3bd">我按这本账帮你算</div>
  <div data-role="placeholder-space" style="height:150px"></div>
  <div style="margin-top:40px;font-size:28px;color:#8fa3bd">测试方法 / 复现命令 → 简介</div>
  <div style="margin-top:70px;font-size:24px;color:#5b6b7f;line-height:1.75">
    <b>证据边界</b>：本期为<b>预算账（E2）</b>方法演示，物理 {V['phy']}GB 机器按 {V['bud']}GB 预算守门；<br>
    0 条 16GB 真机实测，系统占用为设计值（真机基线待量）。
  </div>
</div>
""")


# ------------------------------------------------------------------ 渲染
CARDS = {
    "static/mem_bar.png": SCREEN_1,
    "static/verdict_3tier.png": SCREEN_3,
    "static/choice_4b.png": SCREEN_6,
    "static/try_two.png": SCREEN_7,
    "static/demo_slot.png": SCREEN_9,
    "static/verify_cmds.png": SCREEN_10,
    "static/cta_boundary.png": SCREEN_11,
}


async def main():
    for d in ("static", "term", "motion"):
        os.makedirs(os.path.join(RC, "assets", d), exist_ok=True)
    made = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--no-sandbox", "--disable-dev-shm-usage",
                                          "--font-render-hinting=none"])
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)

        async def shot(rel, html, wait=0):
            path = os.path.join(RC, "assets", rel)
            await pg.set_content(html, wait_until="load")
            if wait:
                await asyncio.sleep(wait)
            await pg.screenshot(path=path, clip={"x": 0, "y": 0, "width": W, "height": H})
            made.append(rel)

        for rel, html in CARDS.items():
            await shot(rel, html)

        # 瀑布 7 帧；五步 5 帧；避雷 3 帧；终端逐行 8 帧
        for i in range(7):
            await shot(f"motion/s4_waterfall_f{i}.png", waterfall_page(i))
        for i in range(5):
            await shot(f"motion/s5_steps_f{i}.png", five_steps(i))
        for i in range(3):
            await shot(f"motion/s8_avoid_f{i}.png", avoid_page(i))
        total = len(TERM_LINES)
        for i in range(0, total + 1, 3):
            await shot(f"motion/s2_term_f{i:02d}.png", term_page(max(i, 1)))
        await shot("motion/s2_term_fall.png", term_page(total))
        # 钩子用第 1 帧：命令 + 27B 拒绝行已经可见（否则第 9 秒看不到钩子）
        await shot("motion/s2_hook_head.png", term_page(9))
        await b.close()
    print(f"✅ 渲染 {len(made)} 张")
    for m in made:
        p_ = os.path.join(RC, "assets", m)
        print(f"   {m:34s} {os.path.getsize(p_)//1024:5d} KB")


asyncio.run(main())

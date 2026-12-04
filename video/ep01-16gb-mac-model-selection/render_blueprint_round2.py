#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 storyboard_vertical_round2.json 渲染成人类可读的逐镜头蓝图 video_blueprint_round2.md。

时间码全部来自 JSON（JSON 来自 edge-tts 实测），本脚本不手写任何时间。
跑法：python3 video/ep01-16gb-mac-model-selection/render_blueprint_round2.py
"""
import json
import os

EP = os.path.dirname(os.path.abspath(__file__))
SB = os.path.join(EP, "storyboard_vertical_round2.json")
NUM = os.path.join(EP, "evidence", "round2", "budget_numbers.json")
OUT = os.path.join(EP, "video_blueprint_round2.md")

sb = json.load(open(SB, encoding="utf-8"))
num = json.load(open(NUM, encoding="utf-8"))


def mmss(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


L = []
A = L.append
A("# EP01 · 第二轮逐镜头视频蓝图（不出镜 · 竖屏 1080×1920）")
A("")
A(f"> **总时长 {mmss(sb['total_sec_measured'])}**（{sb['total_sec_measured']:.1f}s，{len(sb['scenes'])} 个镜头，平均 "
  f"{sb['total_sec_measured']/len(sb['scenes']):.1f}s/镜）｜ 配音 {sb['voice']} {sb['rate']} ｜ 30fps")
A("> 时间码 = edge-tts 真实时长逐句累加（`evidence/narration_timing_round2.json`），**改旁白必须重跑 "
  "`measure_narration_round2.py` → `build_storyboard_round2.py` → 本脚本**。")
A("> 机器可读版：`storyboard_vertical_round2.json`（下游做图/做片的唯一数据源）。")
A("")
A("## 口径（本片最重要的三条）")
A("")
A("1. **拍摄机物理 24GB，全片只按 16GB 预算加载**。任何真机画面右上角信息条必须同时出现 `物理 24GB` 与 `预算 16GB`。")
A("2. **不许说「16GB 真机实测」**。本片 16GB 数据 = 24GB 机按 16GB 预算守门的**受限实测**（E1_limited_budget_sim）；"
  "16GB 物理机实测 **0 条**。")
A("3. **不出镜**：只有四类画面——录屏 / 终端 / 数据卡 / 声明卡。没有桌面壁纸、没有人脸、没有开箱。")
A("")
A("## 画面版式（每帧固定）")
A("")
A("```")
A("┌──────────────────────────────┐ y=0")
A("│  信息条 72px：物理 24GB · 预算 16GB · Q4_K_M · 8K · llama.cpp · E1_lim │")
A("├──────────────────────────────┤ y=72")
A("│                              │")
A("│   主画面区 1080×1100         │  ← 录屏 / 终端 / 数据卡")
A("│   （录屏放大到 1.8× 时只留一处数字） │")
A("│                              │")
A("├──────────────────────────────┤ y=1172")
A("│   数据条 200px：一行关键数字  │  ← 与口播同步，秒级切换")
A("├──────────────────────────────┤ y=1372")
A("│   字幕大字段 1450–1650（≤14字/行）│")
A("├──────────────────────────────┤ y=1700")
A("│   证据角标 80px：出处 / E 级    │")
A("└──────────────────────────────┘ y=1920")
A("```")
A("")
A("> 字幕**绝不**压到 y<1372（数据条）或 y>1700（证据角标）。竖屏手机单行可读字数实测上限约 14 个汉字。")
A("")
A("## 预算数字（画面里所有数字的唯一来源）")
A("")
d = num["deductions_8k"]
A(f"16.0 GiB − 系统 {d['os_gib']} − 日常 App {d['daily_apps_gib']} − 会话 {d['session_gib']} "
  f"− 运行时 {d['runtime_gib']} − 安全 {d['safety_gib']} = **权重上限 {num['weight_cap_llama_8k']} GiB**（llama.cpp @ 8K）")
A("")
A("| 模型 | 权重 GiB | 权重+KV GiB | 8K 余量 GiB | 判定 |")
A("|---|---|---|---|---|")
for k, v in num["llama_8k_checked"].items():
    must = v.get("must_gib")
    head = v.get("headroom_gib")
    over = v.get("reason") or ""
    A(f"| {k} | {v.get('weight_gib', '—')} | {must if must is not None else '超限'} | "
      f"{head if head is not None else '❌ ' + str(over)} | "
      f"{'✅ 通过' if v['admit'] else '❌ 拒绝'} |")
A("")
A(f"*预算基线来源：`{num['baseline_source']}`，`measured={num['baseline_measured']}`——**系统占用仍是设计值**，"
  "片内 r05 必须口播这一点；量完真机基线后替换 `budget_numbers.json` 并重渲染本文件。*")
A("")
A("---")
A("")
A("## 逐镜头蓝图")
A("")
for i, s in enumerate(sb["scenes"], 1):
    live = "🎬 真机必录" if s["needs_live"] else "🖼 图形卡（可直接生成）"
    A(f"### {mmss(s['t_start'])} – {mmss(s['t_end'])} ｜ {s['id']} ｜ {s['chapter']} ｜ {s['est_sec']}s ｜ {live}")
    A("")
    A(f"**字幕大字**：{s['caption']}")
    A("")
    A("**画面**：")
    A(f"{s['visual']}")
    A("")
    A("**旁白**：")
    A(f"> {s['narration']}")
    A("")
    A("**屏幕录制素材**：" + ("见 `shot_execution_checklist.md` 对应条目（G 组编号）" if s["needs_live"] else "不需要录屏，纯图形卡"))
    if s["needs_live"]:
        A(f"")
        A(f"* 素材组：**{s['live_group']}** ｜ 档位：**{s['tier']}GB** ｜ 证据：{s['evidence']}")
    A("")
    A("**上屏元素**：")
    for o in s["onscreen"]:
        A(f"- {o}")
    A("")
    A(f"**转场**：{s['transition']} ｜ **B-roll**：{s['broll']}")
    A("")
    A(f"<sub>证据：{s['evidence']}</sub>")
    A("")
    A("---")
A("")
A("## 结论重复的三次落点（学 Y2 的 *the sweet spot / final ranking*）")
A("")
A("| 第几次 | 时间 | 形式 |")
A("|---|---|---|")
A("| 1 | r03 " + mmss(next(s for s in sb['scenes'] if s['id'] == 'r03_bigconclusion')['t_start']) +
  " | 三张结论卡一次性闪出（最强记忆点） |")
A("| 2 | r09 " + mmss(next(s for s in sb['scenes'] if s['id'] == 'r09_verdict')['t_start']) +
  " | 同一张卡变成四行余量表 |")
A("| 3 | r14 " + mmss(next(s for s in sb['scenes'] if s['id'] == 'r14_cta')['t_start']) +
  " | 片尾声明里一句话带过 |")
A("")
A("## 不出镜的密度校验")
A("")
live_n = sum(1 for s in sb["scenes"] if s["needs_live"])
A(f"- 真机镜头 {live_n} 个 / 图形卡 {len(sb['scenes']) - live_n} 个 → 约 "
  f"{len(sb['scenes']) / (sb['total_sec_measured'] / 60):.1f} 个镜头/分钟")
A(f"- 平均每 {sb['total_sec_measured'] / len(sb['scenes']):.1f} 秒换一次画面（竞品清单类 Y2 为 8 分钟 11 章 ≈ 44 秒/章）")
A(f"- 每镜头至少 1 个可暂停核对的数字（见「上屏元素」），全片可核对点 ≥ {sum(len(s['onscreen']) for s in sb['scenes'])} 个")
A("")
A("## 需求对照（第 3 点要求的 0:00–0:15 / 0:15–0:45 … 分段）")
A("")
A("> 实际时间码按真实旁白走（下表），与「平均 30 秒一段」的写法不同——**以真实为准，不为凑整秒硬切**。")
A("")
for s in sb["scenes"]:
    A(f"- `{mmss(s['t_start'])} – {mmss(s['t_end'])}` {s['caption']}")
A("")
open(OUT, "w", encoding="utf-8").write("\n".join(L))
print("OK", OUT, len(L), "lines")

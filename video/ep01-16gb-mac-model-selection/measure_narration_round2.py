#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测 round2 每句旁白的 edge-tts 真实时长 → evidence/narration_timing_round2.json

只测时，不出片。镜头文案的唯一来源是本脚本里的 NARRATION；
改句子后重跑本脚本 + build_storyboard_round2.py，时间码自动刷新。

跑法（必须用带 edge-tts 的 venv）：
    ~/free-api-hub/.venv-video/bin/python \
        video/ep01-16gb-mac-model-selection/measure_narration_round2.py
"""
import asyncio
import json
import os
import subprocess

import edge_tts

EP = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(EP, "evidence", "narration_timing_round2.json")
TMP = "/home/ubuntu/.hermes/cache/scratch/tts_round2"
os.makedirs(TMP, exist_ok=True)

VOICE = "zh-CN-YunxiNeural"
RATE = "+12%"

NARRATION = {
 "r01_hook": "先说一个你可能已经遇到的事：十六 G 的 Mac 装完别人推荐的八 B 模型，打字开始延迟，切换窗口卡一下，风扇转起来，活动监视器里的内存压力条变黄。不是电脑坏了，是内存账算不过来。这期我不给你一张模型清单，我给你一道闸门：每个模型都按十六 G 的预算过一遍，超一点就不让它加载，最后只讲能通过的那几个，以及你回家怎么自己验一遍。",
 "r02_disclosure": "先把话说在前面：我这台拍摄机是二十四 G 的，比大多数人的机器多八 G。所以这期我不动那多出来的八 G，所有模型只按十六 G 的预算加载，超预算的当场拒绝，拒绝的过程我也会录下来给你看。这不是十六 G 真机实测，是受限实测；你的机器是几 G，评论区报一下，我按票数最高的机型出下一期。",
 "r03_bigconclusion": "结论先给你：十六 G 的机器，日常常驻就选四 B；八 B 是上限，能跑但没余量，适合你关掉其它程序专心问几句；十四 B 及以上别装，不是你装不上，是装上了别的程序就得让位。记住这三个判断，后面每一段都是在证明它。",
 "r04_math": "为什么？因为苹果说的十六 G，AI 真正能动的只有十二 G 左右，这是系统留给单个进程的 Metal 上限，等于物理内存乘零点七五，注意是按十六乘，不是按我这台二十四乘。再扣掉系统、你开着的浏览器和微信、推理框架自己跑的运行时、还有我故意留的安全余量，真正能分给模型权重的只剩六点七 G。模型文件比这个数大，就只能轮到硬盘来补，而硬盘补上一个 token，你就要等一秒。",
 "r05_runner": "这个预算不是我嘴上说的。终端第一行读这台机器的物理内存，第二行把预算强行设成十六，后面所有加载都看这张表。注意，表里的系统占用目前还是设计值，不是这台机量出来的，这是本期的诚实边界，我会在评论区补上真实基线。",
 "r06_gate_8b": "先看争议最大的 8B。四比特的权重文件真实字节是四点六八 G，再加八 K 上下文的缓存，权重加上八 K 的缓存，须常驻五点八一 G，闸门让它过了，但只剩零点八九 G 余量。零点八九 G 是什么概念？不到一个浏览器标签页。所以你一开视频会议、一开编辑器，它就得把页面换到硬盘上，你感受到的就是一卡一卡。这就是为什么网上普遍推荐 8B，我把它放在上限档，不建议当每天常驻的主力。",
 "r07_gate_27b": "再看那个总被拿来做标题的 27B。闸门给的结果是拒绝加载：权重加缓存六点八二 G，超上限零点一二 G。注意，Ollama 不会拦你，llama.cpp 也基本不拦你，它会直接开始疯狂换页，你只会觉得电脑卡了，还以为是芯片不行。所以我拍的是拒绝，不是硬跑出来的漂亮速度，因为后者在你的机器上没有意义。",
 "r08_4b": "真正能通过闸门、并且余量还够你继续开浏览器和微信的，是四 B。四比特权重两点三三 G，加上八 K 上下文，须常驻三点四五 G，还剩三点二五 G。从这个镜头开始，画面里出现的读数都是这台机器按十六 G 预算跑出来的，不是网上抄的，也不是我拿二十四 G 全余量硬跑出来的；画面右上角会一直挂着物理内存和预算两个数，你可以随时暂停核对。",
 "r08b_failure": "顺便把翻车也拍下来。同一个四 B，我把上下文一路加到三十二 K，模型还能吐字，但活动监视器的 swap 开始涨，压力条从绿变黄，切换窗口明显粘手。这不是模型不行，是你给它的上下文超过了预算。处理办法就两个：降上下文，或者换更小的模型档。记住这两条，比记住任何推荐清单都管用。",
 "r09_verdict": "预算之内还有四档能常驻：零点六 B 干自动补全这种不用脑子的活，一点五 B 做翻译和摘要，三点八 B 和四 B 做日常问答和写作。别追大，追的是你开着浏览器还能不能用得上。",
 "r10_backend": "同一个模型，换个工具结果就不一样。命令行 llama.cpp 能给出的权重上限是六点七 G；图形界面的 LM Studio 因为运行时更重，只剩五点一 G。同样一个四 B，在命令行里是绿色，在 LM Studio 里就变成黄色。所以别先问哪个模型好，先问你在哪个工具里跑。",
 "r11_ctx": "还有一个坑，比选模型更容易踩：上下文。八 B 在八 K 时刚好挤进去，你嫌它记性差，把它调到三十二 K，模型本身没爆，但你别的程序会开始被换到硬盘。判断方法很简单，命令行里看两列：本进程占了多少，系统 swap 有没有涨。两列一起涨，就是假能跑。",
 "r12_compare24": "有人会问，那多花八百块加到二十四 G 值不值。我按二十四 G 全余量又跑了一遍：八 B 在那边能常驻，二七 B 也只能算演示，还不算日常。值不值取决于你是否真的需要八 B 常驻；不需要，就省下这笔钱。这一段是二十四 G 的结论，别照抄到十六 G 的机器上。",
 "r13_checklist": "最后给你四条命令，五分钟自己验一遍：第一条看机器内存，第二条看压力等级，第三条看换页次数，第四条看模型实际占了多少。四条都正常，你这个模型才算常驻；任一条不正常，就往下退一档，退到正常为止，这就是你的上限。",
 "r14_cta": "评论区报一句：你的机型、内存、主要拿它干嘛，票数最高的机型我下一期按它的预算测一遍。本期十六 G 的数据是这台二十四 G 拍摄机按十六 G 预算跑出来的受限实测，不是十六 G 真机实测，方便的话也请你转告给刚入坑的朋友。"
}


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
    return float(r.stdout.strip())


async def main():
    rows, total = [], 0.0
    for i, (sid, text) in enumerate(NARRATION.items()):
        p = os.path.join(TMP, f"{i}.mp3")
        await edge_tts.Communicate(text, VOICE, rate=RATE).save(p)
        d = dur(p)
        rows.append({"index": i, "id": sid, "est_sec": round(d, 3), "chars": len(text)})
        total += d
        print(f"{i:2d} {sid:<18} {d:6.2f}s {len(text):3d}字")
    json.dump({"voice": VOICE, "rate": RATE, "total_sec": round(total, 2), "scenes": rows},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nTOTAL {total:.1f}s = {total/60:.2f} min")
    print(f"平均 {total/len(rows):.1f}s/镜；最长 {max(r['est_sec'] for r in rows):.1f}s")


if __name__ == "__main__":
    asyncio.run(main())

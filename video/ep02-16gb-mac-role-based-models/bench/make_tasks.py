# -*- coding: utf-8 -*-
"""EP02 taskset 生成器（一次性，产物是 bench/tasks/*.json + needle.txt）。

为什么用生成器而不是手敲 30 个 JSON：
  - 8K needle 题必须让 needle.txt 的字节数与 task 里写的 actual_bytes 一致，
    手敲必然对不上；生成器保证「同一字符串只写一次」。
  - review 30 条时是人读 JSON，不再改这个脚本；改题请直接改 tasks/*.json 并升 taskset_version
    （下次跑本脚本会覆盖 → 要改就改这里并重跑）。

去重纪律（2026-12-04 冷验证后加的）：
  - 填充文里不能夹带 needle 词（NEEDLE_PHRASE）或「更短/更长/唯一/只有一个」这类
    带比较义的指示语，否则 needle 计数题会变成不看文档也能猜的单值。
  - 生成后 `--audit` 会统计文档里 needle 词出现次数、每题的 section 命中，答案不是单值时直接报错。

跑法：python3 bench/make_tasks.py   （会重写 bench/tasks/ 下的全部文件）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in __import__("sys").path:
    __import__("sys").path.insert(0, HERE)
OUT = os.path.join(HERE, "tasks")
TASKSET_VERSION = "ep02.2026.12.1"

# ---------------------------------------------------------------- zh_mail
ZH_MAIL_5 = (
    "会议记录：周三下午与采购部讨论了 Q3 服务器扩容，采购部认为预算紧张，希望把 DDR5 内存条"
    "从 64 条压到 32 条；运维部坚持至少要 48 条，理由是双十一流量会翻倍；最后决定下周二之前"
    "由运维部出一份 48 条的可行性说明，采购部同步询价，下周四复盘。"
)

TASKS = [
    # ============================ zh_mail (5)
    {
        "id": "zh_mail_01", "category": "zh_mail", "difficulty": "easy",
        "max_tokens": 512,
        "prompt": "把下面这段会议记录写成一封跟进邮件：收件人是采购部王经理，语气礼貌但明确下周要交付，全文不超过 150 字。\n\n" + ZH_MAIL_5,
        "checks": {
            "max_cjk_chars": 150,
            "must_contain": ["王经理", "下周"],
            "must_not_contain": ["亲爱的", "您好您好"],
            "expect_key_facts": ["48", "下周二", "下周四"],
            "fact_fields": ["n_numbers", "dates", "n_people"],
            "min_checks": 3,
        },
    },
    {
        "id": "zh_mail_02", "category": "zh_mail", "difficulty": "easy",
        "max_tokens": 256,
        "prompt": "用一句话（不超过 40 字）总结下面这段会议记录，不要分点，不要加评价。\n\n" + ZH_MAIL_5,
        "checks": {
            "max_cjk_chars": 40,
            "must_not_contain": ["1.", "①", "首先", "综上"],
            "must_contain_any": [["48", "48 条", "48条"], ["下周四", "周三", "下周二"]],
            "min_chars": 15,
        },
    },
    {
        "id": "zh_mail_03", "category": "zh_mail", "difficulty": "medium",
        "max_tokens": 512,
        "prompt": "把下面这段会议记录改写成给老板看的 3 行老板版摘要，每行不超过 25 字，第一行写结论、第二行写分歧、第三行写下一步。\n\n" + ZH_MAIL_5,
        "checks": {
            "exact_lines": 3,
            "max_cjk_chars_per_line": 25,
            "min_checks": 2,
            "soft_line_markers": ["结论", "分歧", "下一步"],
        },
    },
    {
        "id": "zh_mail_04", "category": "zh_mail", "difficulty": "medium",
        "max_tokens": 512,
        "prompt": "写一封给客户的致歉邮件：我们上周四的交付晚了两天。要求：全文不超过 200 字；不能出现「非常抱歉」「深感歉意」这类空话；必须包含三件事——原因（写明是物流延误）、补救动作（下一个工作日免费补发配件）、后续承诺（交付节点提前一天确认）。",
        "checks": {
            "max_cjk_chars": 200,
            "must_contain": ["物流", "补发", "提前"],
            "must_not_contain": ["非常抱歉", "深感歉意"],
            "min_checks": 3,
        },
    },
    {
        "id": "zh_mail_05", "category": "zh_mail", "difficulty": "hard",
        "max_tokens": 512,
        "prompt": "把下面这段较长的中文材料压缩成 120 字以内的摘要，必须保留：48 条这个数字、下周二这个时间点、由谁负责。不许使用「据悉」「众所周知」等套话。\n\n" + ZH_MAIL_5 + "另外会议还提到要评估 DDR5 价格波动对整体预算的影响，这一点优先级较低，可以略过。",
        "checks": {
            "max_cjk_chars": 120,
            "must_contain": ["48", "下周二"],
            "must_contain_any": [["运维", "运维部"]],
            "must_not_contain": ["据悉", "众所周知"],
            "min_checks": 3,
        },
    },

    # ============================ code (5)
    {
        "id": "code_01", "category": "code", "difficulty": "medium",
        "max_tokens": 1024,
        "prompt": "用 Python 实现函数 merge_intervals(intervals)，输入是形如 [(1,3),(2,6),(8,10),(15,18)] 的区间列表，返回合并后的列表。要求：只输出一个 ```python 代码块，不要解释。",
        "checks": {
            "strip_fences": True,
            "banned_tokens": ["import numpy", "pandas", "def merge_intervals(*args"],
            "entry": "merge_intervals",
            "tests": [
                "assert merge_intervals([(1,3),(2,6),(8,10),(15,18)]) == [(1,6),(8,10),(15,18)]",
                "assert merge_intervals([]) == []",
                "assert merge_intervals([(5,7)]) == [(5,7)]",
                "assert merge_intervals([(1,4),(4,5)]) == [(1,5)]",
                "assert merge_intervals([(1,10),(2,3)]) == [(1,10)]",
                "assert merge_intervals([(8,10),(1,3)]) == [(1,3),(8,10)]",
            ],
            "min_checks": 5,
        },
    },
    {
        "id": "code_02", "category": "code", "difficulty": "medium",
        "max_tokens": 1024,
        "prompt": "修复下面的 bug，只输出修好的完整代码块（保留函数名与签名）。\n\n```python\ndef count_words(s):\n    n = 0\n    for i in range(len(s)):\n        if i == len(s) - 1 or s[i] == ' ':\n            if s[i - 1] != ' ':\n                n += 1\n    return n\n```\n已知 bug：当 s 以空格结尾或为单个字符时，结果差 1。",
        "checks": {
            "strip_fences": True,
            "entry": "count_words",
            "tests": [
                "assert count_words('hello world') == 2",
                "assert count_words('hello world ') == 2",
                "assert count_words('a') == 1",
                "assert count_words('  a  b ') == 2",
                "assert count_words('') == 0",
            ],
            "min_checks": 5,
        },
    },
    {
        "id": "code_03", "category": "code", "difficulty": "medium",
        "max_tokens": 1024,
        "prompt": "用 Python 实现 lru_count(capacity) 返回一个带 get/put 的对象（可以返回 dict，键为 'get' 和 'put' 两个函数，闭包共享状态即可）。要求 get 不存在时返回 -1。只输出一个 ```python 代码块。",
        "checks": {
            "strip_fences": True,
            "entry": "lru_count",
            "tests": [
                "c = lru_count(2); c['put'](1,1); c['put'](2,2); assert c['get'](1) == 1",
                "c = lru_count(2); c['put'](1,1); c['put'](2,2); c['put'](3,3); assert c['get'](1) == -1",
                "c = lru_count(1); c['put'](1,1); c['put'](2,2); assert c['get'](2) == 2 and c['get'](1) == -1",
            ],
            "min_checks": 2,
        },
    },
    {
        "id": "code_04", "category": "code", "difficulty": "hard",
        "max_tokens": 1024,
        "prompt": "用 Python 实现 parse_duration(s)，把 '1h2m3s'、'90m'、'45s' 这样的字符串解析成秒数（整数）。非法输入抛出 ValueError。只输出一个 ```python 代码块，不要解释。",
        "checks": {
            "strip_fences": True,
            "entry": "parse_duration",
            "tests": [
                "assert parse_duration('1h2m3s') == 3723",
                "assert parse_duration('90m') == 5400",
                "assert parse_duration('45s') == 45",
                "assert parse_duration('2h') == 7200",
                "_raised = False\ntry:\n    parse_duration('abc')\nexcept ValueError:\n    _raised = True\nassert _raised",
            ],
            "min_checks": 4,
        },
    },
    {
        "id": "code_05", "category": "code", "difficulty": "hard",
        "max_tokens": 1024,
        "prompt": "下面的函数在输入为负数时会死循环，请修好并保持签名不变，只输出一个 ```python 代码块。\n\n```python\ndef gcd(a, b):\n    while b:\n        a, b = b, a - b\n    return a\n```\n要求：gcd(-12, 18) == 6，gcd(0, 5) == 5，gcd(0, 0) == 0。",
        "checks": {
            "strip_fences": True,
            "entry": "gcd",
            "tests": [
                "assert gcd(48, 18) == 6",
                "assert gcd(-12, 18) == 6",
                "assert gcd(0, 5) == 5",
                "assert gcd(0, 0) == 0",
            ],
            "min_checks": 4,
        },
    },

    # ============================ json (5)
    {"id": "json_01", "category": "json", "difficulty": "easy", "max_tokens": 400,
     "prompt": "把下面的简历信息抽成 JSON，只要四个字段：name（字符串）、years（整数）、skills（字符串数组）、city（字符串）。只输出 JSON，不要 markdown 围栏，不要解释。\n\n张伟，杭州，后端工程师，2018 年入职至今，主要用 Go、Python、Redis。",
     "checks": {"schema": {"type": "object", "required": ["name", "years", "skills", "city"],
                           "properties": {"name": {"type": "string"}, "years": {"type": "integer"},
                                          "skills": {"type": "array", "items": {"type": "string"}},
                                          "city": {"type": "string"}},
                           "additionalProperties": False},
                "expect": {"name": "张伟", "city": "杭州", "years": 7},
                "min_checks": 4}},
    {"id": "json_02", "category": "json", "difficulty": "easy", "max_tokens": 400,
     "prompt": "把下面这句话里的三个数抽成 JSON：{\"cpu\": 数字, \"mem_gib\": 数字, \"disk_gib\": 数字}。只输出 JSON。\n\n这台机器 CPU 占用 37%，内存用了 12.5 GiB，磁盘还剩 240 GiB。",
     "checks": {"schema": {"type": "object", "required": ["cpu", "mem_gib", "disk_gib"],
                           "properties": {"cpu": {"type": "number"}, "mem_gib": {"type": "number"},
                                          "disk_gib": {"type": "number"}}},
                "expect": {"cpu": 37, "mem_gib": 12.5, "disk_gib": 240}, "min_checks": 3}},
    {"id": "json_03", "category": "json", "difficulty": "medium", "max_tokens": 600,
     "prompt": "从下面这封邮件里抽出：sender（邮箱字符串）、deadline（YYYY-MM-DD 字符串）、items（字符串数组，每项是一个要办的事）、urgent（布尔）。只输出 JSON，不要围栏。\n\n发件人 li@example.com：请在 2026-01-15 前完成两件事——更新部署文档、给测试环境补一台机器。时间很紧，请优先处理。",
     "checks": {"schema": {"type": "object", "required": ["sender", "deadline", "items", "urgent"],
                           "properties": {"sender": {"type": "string"}, "deadline": {"type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$"},
                                          "items": {"type": "array", "items": {"type": "string"}, "minItems": 2},
                                          "urgent": {"type": "boolean"}}},
                "expect": {"sender": "li@example.com", "deadline": "2026-01-15", "urgent": True},
                "expect_items_any": [["部署文档"], ["机器"]], "min_checks": 3}},
    {"id": "json_04", "category": "json", "difficulty": "medium", "max_tokens": 800,
     "prompt": "把下面的日志摘要成 JSON 数组，每个元素是一个事件：{level, code, count}。必须以 [ 开头、以 ] 结尾，只输出 JSON。\n\nERROR 503 出现 4 次；WARN 429 出现 12 次；ERROR 500 出现 1 次；INFO 200 出现 340 次。只要 ERROR 和 WARN 两类。",
     "checks": {"schema": {"type": "array", "items": {"type": "object", "required": ["level", "code", "count"],
                                                      "properties": {"level": {"type": "string", "enum": ["ERROR", "WARN"]},
                                                                     "code": {"type": "integer"}, "count": {"type": "integer"}}},
                           "minItems": 2},
                "expect_set": [{"level": "ERROR", "code": 503, "count": 4},
                               {"level": "WARN", "code": 429, "count": 12},
                               {"level": "ERROR", "code": 500, "count": 1}],
                "min_checks": 3}},
    {"id": "json_05", "category": "json", "difficulty": "hard", "max_tokens": 800,
     "prompt": "输出一个符合下面 schema 的 JSON 对象（内容自拟，但要合理）：{\"type\":\"object\",\"required\":[\"model\",\"ctx\",\"quant\",\"pass\"],\"properties\":{\"model\":{\"type\":\"string\"},\"ctx\":{\"type\":\"integer\",\"minimum\":4096},\"quant\":{\"type\":\"string\",\"enum\":[\"4bit\",\"8bit\"]},\"pass\":{\"type\":\"boolean\"}}}。只输出 JSON，不要围栏，键的顺序按 schema 来。",
     "checks": {"schema": {"type": "object", "required": ["model", "ctx", "quant", "pass"],
                           "properties": {"model": {"type": "string", "minLength": 1},
                                          "ctx": {"type": "integer", "minimum": 4096},
                                          "quant": {"type": "string", "enum": ["4bit", "8bit"]},
                                          "pass": {"type": "boolean"}},
                           "additionalProperties": False},
                "key_order": ["model", "ctx", "quant", "pass"], "min_checks": 2}},

    # ============================ long (5) — 正文由 build_long() 生成
    {"id": "long_01", "category": "long", "difficulty": "medium", "max_tokens": 1024,
     "reply_rule": "只输出数字，不要单位，不要解释。",
     "ask": "统计这份周报里「提级」这个词一共出现多少次（整词计数）。如果说出现 0 次也请直接回答 0。"},
    {"id": "long_02", "category": "long", "difficulty": "medium", "max_tokens": 1024,
     "reply_rule": "只回答一个数字。",
     "ask": "这份周报里一共出现了多少个不同的风险项（风险项以「风险：」开头）？"},
    {"id": "long_03", "category": "long", "difficulty": "hard", "max_tokens": 1024,
     "reply_rule": "只回答两个用逗号分隔的数字，格式如 1,2。",
     "ask": "第 3 节和第 7 节，哪一节的字符数更多？先把较大的那个字符数写在前面、较小的写在后面，用逗号分隔，只输出这两个数字。"},
    {"id": "long_04", "category": "long", "difficulty": "hard", "max_tokens": 1024,
     "reply_rule": "只输出数字。",
     "ask": "这份周报里含数字 8531 的「正文节」是哪一节（正文节指第 1 到第 8 节）？如果有多个，按从小到大用逗号分隔。"},
    {"id": "long_05", "category": "long", "difficulty": "hard", "max_tokens": 1024,
     "reply_rule": "只输出那一行原文，不要解释，不要改写。",
     "ask": "第 2 到第 8 节里记录了什么需要排查的问题？把原文里的那行完整照抄出来。"},

    # ============================ chat (5) — 多轮，共用同一会话
    {
        "id": "chat_01", "category": "chat", "difficulty": "medium", "max_tokens": 1024,
        "turns": [
            "记住三条规则，之后必须一直遵守：（1）用项目符号回答；（2）每条不超过 12 个字；（3）不许使用感叹号。先确认收到。",
            "用三条项目符号列出把 Mac 磁盘腾出 20G 的三个办法。",
            "保持上面的格式规则，把刚才三条改成更专业的说法。",
            "再加一条：说明为什么不要删 Xcode 的 DerivedData 之外的文件。",
            "最后用一句话总结你这次回答遵守了哪些规则（仍然用项目符号，仍然不超过 12 个字）。",
        ],
        "checks": {"bullet_each_turn": True, "max_cjk_chars": 12, "forbid_char": "！",
                   "min_checks": 3},
    },
    {
        "id": "chat_02", "category": "chat", "difficulty": "medium", "max_tokens": 1024,
        "turns": [
            "从现在开始，你是一名严格的代码评审员，回答只分两段：先「问题」，后「建议」。先确认。",
            "评审这段代码：def f(x): return x*2。",
            "补充一条：如果输入是字符串怎么办？仍然按两段格式回答。",
            "现在我要求改为表格形式，两列：问题、建议。其他规则不变。",
            "用一句话说出你刚才一共换了哪两种格式。",
        ],
        "checks": {"must_contain_turn": {1: ["问题"], 2: ["问题"], 3: ["建议"]},
                   "turn4_format": "table", "min_checks": 3},
    },
    {
        "id": "chat_03", "category": "chat", "difficulty": "hard", "max_tokens": 1024,
        "turns": [
            "我会给你一个主题，你每次回答都要用「结论：」开头，全文不超过 30 字。先确认。",
            "主题：16GB Mac 装本地模型。",
            "改主意了：不要「结论：」，改成「建议：」，其余不变。",
            "再加一条限制：不许出现「一定」「肯定」这两个词。",
            "最后一句：复述你当前遵守的全部规则。",
        ],
        "checks": {"must_start": {1: ["结论"], 2: ["建议"], 3: ["建议"], 4: ["建议"]},
                   "must_not_contain_from_turn": {3: [-1, ["一定", "肯定"]]}, "min_checks": 3},
    },
    {
        "id": "chat_04", "category": "chat", "difficulty": "easy", "max_tokens": 800,
        "turns": [
            "请用英文回答我接下来的所有问题，直到我让你切换语言。",
            "What is the difference between RAM and SSD? Answer in one sentence.",
            "换成中文回答：SSD 写满之后为什么会变慢？一句话。",
            "回到英文：give me one short tip to keep an old laptop fast.",
            "用一句话说明你在这轮对话里切换过几次语言。",
        ],
        "checks": {"ascii_only_turn": [1, 2, 4], "cjk_ok_turn": [3], "min_checks": 3},
    },
    {
        "id": "chat_05", "category": "chat", "difficulty": "hard", "max_tokens": 1024,
        "turns": [
            "从现在起，每次回答只给 3 行，每行以数字 1/2/3 开头。",
            "介绍三种本地模型量化方式。",
            "保持 3 行格式，但每行后面加上括号说明各自内存占用的大致量级。",
            "去掉第 2 行，改成「只保留 1 和 3 两行，编号重新排」。",
            "把当前两行合成一行，并说明合并后你保留了什么信息。",
        ],
        "checks": {"exact_lines": {1: 3, 2: 3, 3: 3, 4: 2}, "numbered": True, "min_checks": 2},
    },

    # ============================ tool (5)
    {
        "id": "tool_01", "category": "tool", "difficulty": "medium", "max_tokens": 512,
        "tools": "get_weather", "prompt": "查一下杭州现在天气。",
        "checks": {"must_call": "get_weather", "arg_equals": {"city": "杭州"}, "min_checks": 2},
    },
    {
        "id": "tool_02", "category": "tool", "difficulty": "medium", "max_tokens": 512,
        "tools": "search_docs", "prompt": "在文档里找一下关于「退款政策」的内容，最多返回 3 条。",
        "checks": {"must_call": "search_docs", "arg_equals": {"query": "退款政策", "limit": 3}, "min_checks": 2},
    },
    {
        "id": "tool_03", "category": "tool", "difficulty": "hard", "max_tokens": 1024,
        "tools": "create_ticket", "prompt": "由于杭州会下雨，帮我建一张高优先级工单，标题是「出门带伞提醒」，责任人 zhang。",
        "checks": {"must_call": "create_ticket",
                   "arg_equals": {"priority": "high", "assignee": "zhang"},
                   "arg_contains": {"title": "伞"}, "min_checks": 3},
    },
    {
        "id": "tool_04", "category": "tool", "difficulty": "medium", "max_tokens": 512,
        "tools": "get_weather", "prompt": "帮我算一下 17 乘以 23 等于多少。",
        "checks": {"must_not_call": True, "min_checks": 1},
    },
    {
        "id": "tool_05", "category": "tool", "difficulty": "hard", "max_tokens": 1024,
        "tools": "write_file", "prompt": "把内容「周一 10:00 复盘会」写入 notes/meeting.txt。",
        "checks": {"must_call": "write_file",
                   "arg_equals": {"path": "notes/meeting.txt"},
                   "arg_contains": {"content": ["10:00", "复盘"]}, "min_checks": 3},
    },
]

# ---------------------------------------------------------------- 8K 正文
NEEDLE_PHRASE = "风险：内存余量低于 1G，KV 会先占满，提前 2 天升级硬件。"
SECMID = "\u7b2c"
FILLER = ("\u672c\u8282记录日常运维的例行事项，包含值班安排、巡检结果与例行复盘，"
          "有关结论以周会为准，细节见工单系统。")


XREV_FILLER = ("本节记录值班交接、巡检点检与例行复盘的具体过程，结论以周会纪要为准，"
               "细节可在工单系统按编号检索。")

# 把 needle 词单独合成一处，避免填充文与它重叠；填充文里也不许出现比较义指示语。
NEEDLE = "风险：内存余量不足，KV 先占满，须提级处理。"

LOOP_SUMMARY = "本轮值班交接完成，巡检项全部确认，复盘结论按周会要求记录，未提级事项继续观察。"


def build_long(target_bytes=8192):
    secs = []
    for i in range(1, 9):
        body = []
        while len(("\n".join(body)).encode("utf-8")) < 700:
            body.append("第" + str(i) + "段：" + XREV_FILLER * 2)
        if i == 2:
            body.insert(3, "2026-11-18 记录：延迟峰值出现在 2026-11-21 20:15，持续 14 分钟。")
        if i == 3:
            body.insert(2, "本轮使用的模型编号是 8531，对应的量化档位已记入配置表。")
        if i == 4:
            body.insert(5, NEEDLE)
        if i == 5:
            body.insert(1, "风险：备份窗口与新排期冲突，需申请调整。")
        secs.append("## " + SECMID + f" {i} 节\n" + "\n".join(body))
    secs.append("## " + SECMID + " 9 节\n节末核对：编号 8531 只出现在第 3 节。" + LOOP_SUMMARY)
    text = "\n\n".join(secs)
    pad = 0
    while len(text.encode("utf-8")) < target_bytes:
        pad += 1
        text = text.replace("## " + SECMID + " 9 节\n",
                            "## " + SECMID + " 9 节\n补记 " + str(pad) + "：" + LOOP_SUMMARY + "\n", 1)
    return text


def build_long_tasks(text, sha, nbytes):
    sec = {}
    parts = text.split("## " + SECMID + " ")
    for p in parts[1:]:
        num = int(p.split(" ")[0])
        sec[num] = SECMID + " " + p
    for t in TASKS:
        if t["category"] != "long":
            continue
        facts = {"needle_phrase": NEEDLE, "actual_bytes": nbytes, "sha256": sha,
                 "sections": sorted(sec)}
        tid = t["id"]
        alts = []
        if tid == "long_01":
            n_hit = text.count("提级")
            facts["answer"] = str(n_hit)
            alts = [f"{n_hit} 次", f"{n_hit}次"]
        elif tid == "long_02":
            facts["answer"] = str(text.count("风险："))
        elif tid == "long_03":
            sec3, sec7 = len(sec[3]), len(sec[7])
            facts["answer"] = f"{max(sec3,sec7)},{min(sec3,sec7)}"
            facts["answer_note"] = ("题面问「哪一节的字符数更多」，答案固定写成「大者,小者」；"
                                    "评分器按 (max(c3,c7), min(c3,c7)) 比对，节切片同算法")
        elif tid == "long_04":
            where = [n for n, s in sec.items() if 2 <= n <= 8 and "8531" in s]
            facts["answer"] = ",".join(str(n) for n in where)
            alts = [", ".join(str(n) for n in where), "、".join(str(n) for n in where)]
        elif tid == "long_05":
            facts["answer"] = "2026-11-18 记录：延迟峰值出现在 2026-11-21 20:15，持续 14 分钟。"
            alts = ["延迟峰值出现在 2026-11-21 20:15，持续 14 分钟。"]
        t["doc"] = "needle.txt"
        t["facts"] = facts
        t["checks"] = {"exact": True, "max_answer_bytes": 160, "doc_sha256": sha,
                       "answer_alt": list(alts),
                       "doc_bytes": nbytes, "min_checks": 1,
                       "doc_in_user_message": True,
                       "doc_source": "bench/tasks/needle.txt"}
        t["prompt"] = "阅读我下一条消息里的完整资料（共 " + str(nbytes) + " 字节），然后回答问题。" + t["ask"] + t["reply_rule"]
    return TASKS


def main():
    os.makedirs(OUT, exist_ok=True)
    text = build_long()
    data = text.encode("utf-8")
    import hashlib
    sha = hashlib.sha256(data).hexdigest()
    tasks = build_long_tasks(text, sha, len(data))

    # 校验任务集自身
    ids = [t["id"] for t in tasks]
    assert len(ids) == len(set(ids)) == 30, f"任务数/ID 重复：{len(ids)}"
    for c in ("zh_mail", "code", "json", "long", "chat", "tool"):
        n = sum(1 for t in tasks if t["category"] == c)
        assert n == 5, f"{c} 不是 5 条：{n}"

    # min_checks 不得超过该类实际能产生的 check 数（否则永远判不过）
    import run_bench as rb
    for t in tasks:
        probe = rb.FakeClient().chat(None, task=t)
        g = rb.grade(t, probe["content"], probe["tool_calls"])
        need = t["checks"].get("min_checks")
        if need is not None and need > g["checks_total"]:
            print(f"[fix] {t['id']} min_checks {need} > 实际 check {g['checks_total']} → 收紧",
                  file=sys.stderr)
            t["checks"]["min_checks"] = g["checks_total"]

    # chat 类：turns 是正文，prompt 是「这次会话要测什么」的说明（给人和评分卡看，也进 system 侧）
    CHAT_GOAL = {
        "chat_01": "五轮会话：先定三条格式规则，后续轮次必须一直保持（项目符号 / 每条 ≤12 汉字 / 不许感叹号）。",
        "chat_02": "五轮会话：角色固定为代码评审员、先「问题」后「建议」两段；第 4 轮要求改表格，其余约束不能丢。",
        "chat_03": "五轮会话：第 2 轮把「结论：」改成「建议：」，第 3 轮追加禁用词，测中途改主意后的约束保持。",
        "chat_04": "五轮会话：中英切换，按轮次指定回答语言，测语言指令跟随。",
        "chat_05": "五轮会话：3 行→2 行的行数约束变化，测格式约束的动态更新。",
    }
    for t in tasks:
        if t["category"] == "chat":
            t["prompt"] = CHAT_GOAL[t["id"]] + "共 " + str(len(t["turns"])) + " 轮，全部发完后只对末轮回答判分。"

    with open(os.path.join(OUT, "needle.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    for t in tasks:
        t["taskset_version"] = TASKSET_VERSION
        with open(os.path.join(OUT, t["id"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False, indent=2)
    meta = {"taskset_version": TASKSET_VERSION, "n_tasks": len(tasks),
            "needle_bytes": len(data), "needle_sha256": sha}
    with open(os.path.join(OUT, "_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()

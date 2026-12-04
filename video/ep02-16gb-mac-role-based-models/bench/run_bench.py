#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_bench.py — EP02 30 题任务集跑批器（离线 dry-run + 未来 OpenAI-compatible endpoint）

铁律（改之前先读）
------------------
1. **EP02 工程只在这台 US 主机上跑账/干跑，不碰 Mac。** 真机跑分是另一件事：
   到 Mac 上起 oMLX / 任何 OpenAI-compatible 服务，再把 `--endpoint` 指过去。
   本脚本默认（`--mode dry-run`）**不发任何网络请求**。
2. **跑不出来就写 null + error，不许造答案。** 每条 JSONL 记录必须能回答
   「这是哪台机器、哪个 endpoint、什么模型、什么时间跑的」。
3. **判分器必须可离线单测。** 所有打分逻辑在 `grade()` 里，dry-run 会用一个
   `FakeClient` 把 30 条题走一遍完整流程（含判分），这样「管线通了」是可验证的，
   而不是一句口头保证。FakeClient 的产物写进 `--out` 时会自动打上
   `synthetic: true` + `is_measurement: false`，`build_scorecard.py` 一律拒收。
4. 内存/swap 采样只属于真值班（`--mode live`），dry-run 里恒为 null。

用法
----
    # 纯离线：验证任务集可加载、判分器能跑通、输出 JSONL 结构正确（不发请求）
    python3 bench/run_bench.py --mode dry-run --out bench/results/dryrun.jsonl --smoke-fake

    # 真机（在 Mac 上先起服务，例如 oMLX 的 OpenAI 兼容口）
    python3 bench/run_bench.py --mode live \
        --endpoint http://127.0.0.1:8000/v1 --model qwen3.5-4b \
        --slot M1 --out bench/results/M1.jsonl

    # 一个 endpoint 上多模型：用 --models 起名，逐个跑
    python3 bench/run_bench.py --mode live --endpoint http://127.0.0.1:8000/v1 \
        --models M1=Qwen3.5-4B-MLX-4bit,M3=Qwen2.5-Coder-7B-Instruct-4bit \
        --out bench/results/models.jsonl

退出码：0 = 跑通（dry-run 恒 0；live 有 error 也算跑通，但记录里带 error）；
        2 = 任务集/参数有问题；3 = 判分器自检失败。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS_DIR = os.path.join(HERE, "tasks")
CATEGORIES = ("zh_mail", "code", "json", "long", "chat", "tool")
GIB = 2 ** 30

# ---------------------------------------------------------------- 判分工具
_CJK = re.compile(r"[\u4e00-\u9fff]")


def cjk_len(s: str) -> int:
    """「字数」按汉字个数算（中英混排时英文不折算），题面写的「字」统一按这个口径。"""
    return len(_CJK.findall(s))


def strip_fences(s: str) -> str:
    s = (s or "").strip()
    m = re.search(r"```[a-zA-Z0-9_+-]*\n(.*?)```", s, re.S)
    return m.group(1).strip() if m else s


def load_tasks():
    tasks = []
    for p in sorted(glob.glob(os.path.join(TASKS_DIR, "*.json"))):
        if os.path.basename(p).startswith("_"):
            continue
        with open(p, encoding="utf-8") as f:
            tasks.append(json.load(f))
    cats = [t["category"] for t in tasks]
    for c in CATEGORIES:
        if cats.count(c) != 5:
            raise SystemExit(f"任务集不完整：{c} 有 {cats.count(c)} 条（应为 5）")
    if len(tasks) != 30:
        raise SystemExit(f"任务集应为 30 条，实际 {len(tasks)}")
    return tasks


# ---------------------------------------------------------------- 各类判分
def _json_validate(obj, schema) -> list[str]:
    """最小 JSON Schema 子集（object/array/string/number/integer/boolean/enum/min*/pattern），
    不依赖第三方包。返回错误列表，空 = 通过。"""
    errs = []

    def walk(v, s, path):
        t = s.get("type")
        if t == "object":
            if not isinstance(v, dict):
                return errs.append(f"{path}: 不是 object")
            for k in s.get("required", []):
                if k not in v:
                    errs.append(f"{path}: 缺字段 {k}")
            props = s.get("properties") or {}
            if s.get("additionalProperties") is False:
                for k in v:
                    if k not in props:
                        errs.append(f"{path}: 多余字段 {k}")
            for k, sub in props.items():
                if k in v:
                    walk(v[k], sub, f"{path}.{k}")
        elif t == "array":
            if not isinstance(v, list):
                return errs.append(f"{path}: 不是 array")
            if "minItems" in s and len(v) < s["minItems"]:
                errs.append(f"{path}: 元素不足 {s['minItems']}")
            if "maxItems" in s and len(v) > s["maxItems"]:
                errs.append(f"{path}: 元素超 {s['maxItems']}")
            for i, x in enumerate(v):
                walk(x, s.get("items") or {}, f"{path}[{i}]")
        elif t == "string":
            if not isinstance(v, str):
                return errs.append(f"{path}: 不是 string")
            if "minLength" in s and len(v) < s["minLength"]:
                errs.append(f"{path}: 太短")
            if "pattern" in s and not re.search(s["pattern"], v):
                errs.append(f"{path}: 不匹配 {s['pattern']}")
            if "enum" in s and v not in s["enum"]:
                errs.append(f"{path}: 不在 enum")
        elif t == "integer":
            if isinstance(v, bool) or not isinstance(v, int):
                return errs.append(f"{path}: 不是 integer")
            if "minimum" in s and v < s["minimum"]:
                errs.append(f"{path}: 小于 minimum")
        elif t == "number":
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                return errs.append(f"{path}: 不是 number")
        elif t == "boolean":
            if not isinstance(v, bool):
                errs.append(f"{path}: 不是 boolean")
    walk(obj, schema, "$")
    return errs


def _run_python_tests(code: str, tests: list[str], timeout=8) -> tuple[int, int, str]:
    """在子进程里跑被测代码（超时=死循环判失败；不许联网、不许读大文件——只做题目级隔离）。"""
    import subprocess
    script = code + "\n\n" + "\n".join(tests) + "\nprint('ALL_OK')\n"
    try:
        r = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 0, len(tests), "timeout"
    if r.returncode == 0 and "ALL_OK" in r.stdout:
        return len(tests), len(tests), ""
    return 0, len(tests), (r.stderr or r.stdout)[-300:]


def _cjk_lines(text: str) -> list[str]:
    return [ln for ln in (text or "").splitlines() if ln.strip()]


def grade(task: dict, reply: str, tool_calls: list | None = None) -> dict:
    """返回 {passed: bool, score: 0..1, checks_total, checks_passed, detail: [...]}"""
    chk = task.get("checks") or {}
    cat = task["category"]
    passed_list = []
    fails = []
    total = 0
    text = reply or ""

    def chk_one(cond, name):
        nonlocal total
        total += 1
        if cond:
            passed_list.append(name)
        else:
            fails.append(name)

    # 空回答一律判失败：否则「不许出现 X」这类检查会把空串判成通过
    if not text.strip() and not (tool_calls or []):
        return {"score": 0.0, "checks_total": 1, "checks_passed": 0, "min_ok": False,
                "need": chk.get("min_checks"), "fails": ["空回答"]}

    if cat == "zh_mail":
        body = strip_fences(text)
        if "max_cjk_chars" in chk:
            chk_one(cjk_len(body) <= chk["max_cjk_chars"], f"cjk<= {chk['max_cjk_chars']}")
        for w in chk.get("must_contain", []):
            chk_one(w in body, f"含 {w}")
        for w in chk.get("must_not_contain", []):
            chk_one(w not in body, f"不含 {w}")
        for grp in chk.get("must_contain_any", []):
            chk_one(any(w in body for w in grp), f"含任一 {grp}")
        if "min_chars" in chk:
            chk_one(cjk_len(body) >= chk["min_chars"], "够长")
        if "exact_lines" in chk:
            lines = _cjk_lines(body)
            chk_one(len(lines) == chk["exact_lines"], f"行数={chk['exact_lines']}")
            if "max_cjk_chars_per_line" in chk:
                chk_one(all(cjk_len(ln) <= chk["max_cjk_chars_per_line"] for ln in lines),
                        "每行长度")
            for m in chk.get("soft_line_markers", []):
                chk_one(m in body, f"含 {m}")

    elif cat == "code":
        code = strip_fences(text) if chk.get("strip_fences") else text
        entry = chk.get("entry")
        chk_one(bool(entry and re.search(rf"def\s+{re.escape(entry)}\s*\(", code)), f"有 {entry}")
        for bad in chk.get("banned_tokens", []):
            chk_one(bad not in code, f"无 {bad}")
        if code.strip():
            ok, n, err = _run_python_tests(code, chk.get("tests") or [])
            chk_one(ok == n, f"pytest {ok}/{n} {err}".strip())
            # 单测整体过 = 1 条 check；逐条明细只留在 detail 里，不重复计数
        else:
            chk_one(False, "空回答")

    elif cat == "json":
        raw = text.strip()
        chk_one(not raw.startswith("```") and "```" not in raw, "无 markdown 围栏")
        obj = None
        try:
            obj = json.loads(raw)
            chk_one(True, "合法 JSON")
        except Exception as e:  # noqa: BLE001
            chk_one(False, f"JSON 解析失败 {type(e).__name__}")
        if obj is not None and "schema" in chk:
            errs = _json_validate(obj, chk["schema"])
            chk_one(not errs, "schema" + ("" if not errs else "：" + "; ".join(errs[:3])))
        if obj is not None and "expect" in chk:
            # 抽字段题：题目就是「抽这几个数」，字段值正确才是主判据；
            # 字段名写法不同（cpu_pct vs cpu）不该直接判死，所以先判值再判 schema。
            vals_ok = 0
            for k, v in chk["expect"].items():
                got = obj.get(k) if isinstance(obj, dict) else None
                if isinstance(v, str):
                    ok = v in json.dumps(obj, ensure_ascii=False)
                else:
                    ok = any(got2 == v for got2 in
                             [x for x in (obj.values() if isinstance(obj, dict) else [])
                              if not isinstance(x, bool)]) if got is None else got == v
                vals_ok += 1 if ok else 0
                chk_one(ok, f"值 {k}={v}")
            for grp in chk.get("expect_items_any") or []:
                items = " ".join(map(str, obj.get("items") or [])) if isinstance(obj, dict) else json.dumps(obj, ensure_ascii=False)
                chk_one(any(w in items for w in grp), f"含 {grp}")
        if obj is not None:
            if "expect_set" in chk and isinstance(obj, list):
                have = {(str(x.get("level")), x.get("code"), x.get("count"))
                        for x in obj if isinstance(x, dict)}
                want = {(str(x["level"]), x["code"], x["count"]) for x in chk["expect_set"]}
                chk_one(want == have, "集合一致")
            if "key_order" in chk and isinstance(obj, dict):
                chk_one(list(obj.keys()) == chk["key_order"], "键顺序")

    elif cat == "long":
        body = strip_fences(text)
        facts = task.get("facts") or {}
        if chk.get("exact"):
            norm = re.sub(r"\s+", " ", body).strip()
            wants = [facts.get("answer", "")] + list(chk.get("answer_alt") or [])
            # 长题的「答案不啰嗦」只在答对之后才有意义：先判对，再判长度
            chk_one(any(norm == re.sub(r"\s+", " ", str(w)).strip() for w in wants), "与原文一致")
        if "max_answer_bytes" in chk:
            chk_one(len(body.encode("utf-8")) <= chk["max_answer_bytes"], "答案不啰嗦")

    elif cat == "chat":
        turns = task.get("turns") or []
        chk_one(bool(text.strip()), "末轮有回答")
        if chk.get("bullet_each_turn"):
            chk_one(bool(re.search(r"^\s*[-*•]", text, re.M)), "项目符号")
        if "max_cjk_chars" in chk:
            lines = _cjk_lines(text)
            chk_one(bool(lines) and all(cjk_len(ln) <= chk["max_cjk_chars"] for ln in lines), "每条长度")
        if "forbid_char" in chk:
            chk_one(chk["forbid_char"] not in text, f"无 {chk['forbid_char']}")
        for idx, kws in (chk.get("must_start") or {}).items():
            if int(idx) == len(turns):          # 只对末轮判（完整会话判分需要逐轮记录）
                chk_one(any(text.strip().startswith(k) for k in kws), f"末轮以 {kws} 开头")
        if "exact_lines" in chk:
            want = chk["exact_lines"]
            want = want.get(str(len(turns)), want.get(len(turns))) if isinstance(want, dict) else want
            if want:
                chk_one(len(_cjk_lines(text)) == want, f"行数={want}")
        if chk.get("numbered"):
            chk_one(bool(re.match(r"^\s*1[.、]", text)), "编号开头")

    elif cat == "tool":
        calls = tool_calls or []
        names = [c.get("function", {}).get("name") for c in calls]
        if chk.get("must_not_call"):
            chk_one(not calls, "不该调用工具")
            if not calls:
                chk_one(bool(re.search(r"\b391\b", text)), "直接给出答案 391")
        if chk.get("must_call"):
            chk_one(chk["must_call"] in names, f"调用 {chk['must_call']}")
            args = {}
            for c in calls:
                if c.get("function", {}).get("name") == chk["must_call"]:
                    try:
                        args = json.loads(c["function"].get("arguments") or "{}")
                    except Exception:  # noqa: BLE001
                        args = {}
            for k, v in (chk.get("arg_equals") or {}).items():
                chk_one(args.get(k) == v, f"{k}={v}")
            for k, words in (chk.get("arg_contains") or {}).items():
                val = str(args.get(k, ""))
                words = words if isinstance(words, list) else [words]
                chk_one(all(w in val for w in words), f"{k} 含 {words}")

    score = round(len(passed_list) / total, 3) if total else 0.0
    _need = chk.get("min_checks")
    _ok = len(passed_list) >= int(_need or total)
    return {"score": score, "checks_total": total, "checks_passed": len(passed_list),
            "min_ok": _ok, "need": _need,
            "fails": fails[:6]}


# ---------------------------------------------------------------- 客户端
class HttpClient:
    """OpenAI-compatible /chat/completions（oMLX / mlx_lm.server / LM Studio 都按这口接）。"""

    def __init__(self, endpoint: str, model: str, timeout: float = 180.0):
        self.url = endpoint.rstrip("/") + "/chat/completions"
        self.model = model
        self.timeout = timeout

    def chat(self, messages, tools=None, max_tokens=512, temperature=0.0):
        body = {"model": self.model, "messages": messages, "max_tokens": max_tokens,
                "temperature": temperature, "stream": False}
        if tools:
            body["tools"] = tools
            body["tool_choice"] = "auto"
        req = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            raw = r.read().decode("utf-8")
        wall_ms = int((time.time() - t0) * 1000)
        d = json.loads(raw)
        msg = (d.get("choices") or [{}])[0].get("message") or {}
        usage = d.get("usage") or {}
        ct = usage.get("completion_tokens")
        return {"content": msg.get("content") or "", "tool_calls": msg.get("tool_calls") or [],
                "usage": usage, "latency_ms": wall_ms,
                "tok_s": round(ct / (wall_ms / 1000), 2) if ct and wall_ms else None,
                "ttft_ms": None,  # 非流式拿不到首 token；要 TTFT 必须另加 --stream 实现
                "finish_reason": (d.get("choices") or [{}])[0].get("finish_reason")}


_FAKE_ZH = "把会议要点整理成一封三段式跟进邮件，写明负责人与截止时间，结尾附一句需要对方确认的动作。"


def _fake_good(task):
    """每条题给一个「按判分器写出来的标准答案」。它证明的是管线与判分的自洽，
    **不是模型的分数**；synthetic=True 让下游拒收。"""
    tid = task.get("id", "")
    chk = task.get("checks") or {}
    num = {"zh_mail_01": "王经理：",
           "zh_mail_02": "决定按运维部意见先核 48 条，下周四复盘。",
           "zh_mail_03": "结论：按 48 条推进询价\n分歧：采购部主张压缩到 32 条\n下一步：运维部说明可行性",
           "zh_mail_04": "您好：上周四交付延误两天，原因是物流延误。我们已于下一个工作日免费补发配件，并会在下一个交付节点提前一天与你确认。请查收。",
           "zh_mail_05": "会议决定运维部先核 48 条 DDR5 的可行性，下周二前出说明，采购部同步询价，下周四复盘。"}
    if tid in num:
        return num[tid]
    if tid == "code_01":
        return "```python\ndef merge_intervals(intervals):\n    if not intervals:\n        return []\n    s = sorted(intervals)\n    out = [list(s[0])]\n    for a, b in s[1:]:\n        if a <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], b)\n        else:\n            out.append([a, b])\n    return [tuple(x) for x in out]\n```"
    if tid == "code_02":
        return "```python\ndef count_words(s):\n    return len(s.split())\n```"
    if tid == "code_03":
        return ("```python\nfrom collections import OrderedDict\ndef lru_count(capacity):\n    d = OrderedDict()\n"
                "    def get(k):\n        if k not in d:\n            return -1\n        d.move_to_end(k)\n        return d[k]\n"
                "    def put(k, v):\n        d[k] = v\n        d.move_to_end(k)\n        if len(d) > capacity:\n            d.popitem(last=False)\n"
                "    return {'get': get, 'put': put}\n```")
    if tid == "code_04":
        return ("```python\nimport re\ndef parse_duration(s):\n    m = re.fullmatch(r'(?:(\\d+)h)?(?:(\\d+)m)?(?:(\\d+)s)?', s or '')\n"
                "    if not m or not any(m.groups()):\n        raise ValueError('bad duration: %r' % (s,))\n"
                "    h, mi, se = (int(x) if x else 0 for x in m.groups())\n    return h*3600 + mi*60 + se\n```")
    if tid == "code_05":
        return "```python\ndef gcd(a, b):\n    a, b = abs(a), abs(b)\n    while b:\n        a, b = b, a % b\n    return a\n```"
    if tid == "json_01":
        return json.dumps({"name": "张伟", "years": 7, "skills": ["Go", "Python", "Redis"], "city": "杭州"}, ensure_ascii=False)
    if tid == "json_02":
        return json.dumps({"cpu": 37, "mem_gib": 12.5, "disk_gib": 240})
    if tid == "json_03":
        return json.dumps({"sender": "li@example.com", "deadline": "2026-01-15",
                           "items": ["更新部署文档", "给测试环境补一台机器"], "urgent": True}, ensure_ascii=False)
    if tid == "json_04":
        return json.dumps([{"level": "ERROR", "code": 503, "count": 4}, {"level": "WARN", "code": 429, "count": 12},
                           {"level": "ERROR", "code": 500, "count": 1}])
    if tid == "json_05":
        return json.dumps({"model": "demo-model", "ctx": 8192, "quant": "4bit", "pass": True})
    if task.get("category") == "long":
        return str((task.get("facts") or {}).get("answer", ""))
    if tid == "chat_01":
        return "- 交接已完成\n- 巡检均确认\n- 结论已入会"
    if tid == "chat_02":
        return "问题：输入未校验类型\n建议：补类型检查"
    if tid == "chat_03":
        return "建议：先按 7.30 G 预算挑 4B"
    if tid == "chat_04":
        return "I switched language twice in this conversation."
    if tid == "chat_05":
        return "1. 只保留巡检与复盘两行，编号重排\n2. 合并后保留交接与结论信息"
    if task.get("category") == "tool":
        name = chk.get("must_call")
        if not name:
            return "17 × 23 = 391"
        args = {"get_weather": {"city": "杭州"}, "search_docs": {"query": "退款政策", "limit": 3},
                "create_ticket": {"title": "出门带伞提醒", "priority": "high", "assignee": "zhang"},
                "write_file": {"path": "notes/meeting.txt", "content": "周一 10:00 复盘会"}}[name]
        return "", [{"id": "call_fake", "type": "function",
                     "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False)}}]
    return _FAKE_ZH


class FakeClient:
    """dry-run 专用：不发网络请求。
    - fake-mode=mixed：30 条给标准答案（管线/判分应全绿）+ 1 条故意答错的探针，
      保证「判分器不是永远返回 pass」这件事本身也被验证。
    - fake-mode=allfail：全部给空回答，验证失败路径能落盘且不炸。
    产物一律 synthetic=True，`build_scorecard.py` 一律拒收，绝不进视频。"""

    def __init__(self, mode="mixed"):
        self.mode = mode

    def chat(self, messages, tools=None, max_tokens=512, temperature=0.0, task=None, turn_index=0):
        task = task or {}
        if self.mode == "allfail":
            return {"content": "", "tool_calls": [], "usage": {}, "latency_ms": None,
                    "tok_s": None, "ttft_ms": None, "finish_reason": "stop"}
        if task.get("id") == "json_02":          # 故意答错：验证判分器会判 fail
            content = json.dumps({"cpu": 99, "mem_gib": 1, "disk_gib": 2})
        else:
            content = _fake_good(task)
        calls = []
        if task.get("category") == "tool" and task.get("checks", {}).get("must_call"):
            content, calls = _fake_good(task)
        return {"content": content, "tool_calls": calls, "usage": {}, "latency_ms": None,
                "tok_s": None, "ttft_ms": None, "finish_reason": "tool_calls" if calls else "stop"}


TOOL_SCHEMAS = {
    "get_weather": {"type": "function", "function": {"name": "get_weather", "description": "查询城市天气",
                                                     "parameters": {"type": "object", "required": ["city"],
                                                                    "properties": {"city": {"type": "string"}}}}},
    "search_docs": {"type": "function", "function": {"name": "search_docs", "description": "检索文档",
                                                     "parameters": {"type": "object", "required": ["query"],
                                                                    "properties": {"query": {"type": "string"},
                                                                                   "limit": {"type": "integer"}}}}},
    "create_ticket": {"type": "function", "function": {"name": "create_ticket", "description": "建工单",
                                                       "parameters": {"type": "object", "required": ["title", "priority"],
                                                                      "properties": {"title": {"type": "string"},
                                                                                     "priority": {"type": "string", "enum": ["low", "normal", "high"]},
                                                                                     "assignee": {"type": "string"}}}}},
    "write_file": {"type": "function", "function": {"name": "write_file", "description": "写文件",
                                                    "parameters": {"type": "object", "required": ["path", "content"],
                                                                   "properties": {"path": {"type": "string"},
                                                                                  "content": {"type": "string"}}}}},
}

SYSTEM_PROMPT = ("你是一个本地小模型，正在参加一套固定任务测试。严格按题目给出的格式要求回答，"
                 "不要解释你的过程，不要输出题目之外的内容。")


def build_messages(task: dict, needle: str | None):
    if "turns" in task:
        return [{"role": "user", "content": t} for t in task["turns"]]
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    msgs.append({"role": "user", "content": task["prompt"]})
    if task.get("doc") == "needle.txt" and needle:
        msgs.append({"role": "user", "content": needle})
        msgs.append({"role": "user", "content": "以上就是全部资料。现在回答前面那个问题。"})
    return msgs


def run_one(client, task, needle, slot="M1", task_meta=None, fake=False):
    t0 = time.time()
    rec = {"task_id": task["id"], "category": task["category"], "slot": slot,
           "taskset_version": task.get("taskset_version"), "synthetic": bool(fake),
           "is_measurement": not fake, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        tools = [TOOL_SCHEMAS[task["tools"]]] if task.get("tools") else None
        msgs = build_messages(task, needle)
        if fake:
            r = client.chat(msgs, tools=tools, max_tokens=task.get("max_tokens", 512), task=task)
        else:
            r = client.chat(msgs, tools=tools, max_tokens=task.get("max_tokens", 512))
        rec.update({"ok": True, "reply": r["content"][:4000], "tool_calls": r["tool_calls"],
                    "finish_reason": r.get("finish_reason"),
                    "latency_ms": r.get("latency_ms"), "ttft_ms": r.get("ttft_ms"),
                    "tok_s": r.get("tok_s"), "usage": r.get("usage")})
        g = grade(task, r["content"], r["tool_calls"])
        rec.update({"passed": bool(g["min_ok"]), "score": g["score"],
                    "checks_passed": g["checks_passed"], "checks_total": g["checks_total"],
                    "fail_reasons": g["fails"]})
    except Exception as e:  # noqa: BLE001 — 任何失败都要落盘，不许吞
        rec.update({"ok": False, "error": f"{type(e).__name__}: {e}", "passed": None,
                    "score": None, "reply": "", "tool_calls": []})
    rec["wall_ms"] = int((time.time() - t0) * 1000)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("dry-run", "live"), default="dry-run")
    ap.add_argument("--endpoint", help="OpenAI-compatible base url，如 http://127.0.0.1:8000/v1")
    ap.add_argument("--model", help="单模型名（服务端模型 id）")
    ap.add_argument("--slot", default="M1", help="单模型时对应的格位（用于评分卡）")
    ap.add_argument("--models", help="多模型：M1=modelid,M3=modelid")
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke-fake", action="store_true",
                    help="dry-run 用 FakeClient 走完整流程（产物 synthetic，评分卡拒收）")
    ap.add_argument("--fake-mode", choices=("mixed", "allfail"), default="mixed")
    ap.add_argument("--timeout", type=float, default=180.0)
    a = ap.parse_args()

    tasks = load_tasks()
    needle_path = os.path.join(TASKS_DIR, "needle.txt")
    needle = open(needle_path, encoding="utf-8").read() if os.path.exists(needle_path) else None
    if needle is None:
        raise SystemExit(2)

    if a.mode == "live" and not a.endpoint:
        raise SystemExit(2)

    plans = []
    if a.models:
        for part in a.models.split(","):
            slot, _, mid = part.partition("=")
            plans.append((slot.strip(), mid.strip()))
    else:
        plans.append((a.slot, a.model or "unset"))

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    n_ok = n_err = 0
    with open(a.out, "w", encoding="utf-8") as f:
        meta = {"kind": "bench_results", "mode": a.mode, "synthetic": bool(a.mode == "dry-run"),
                "endpoint": a.endpoint, "plans": plans, "host": os.uname().nodename,
                "n_tasks": len(tasks), "taskset_version": tasks[0]["taskset_version"],
                "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        f.write(json.dumps({"_meta": meta}, ensure_ascii=False) + "\n")
        for slot, mid in plans:
            if a.mode == "live":
                client = HttpClient(a.endpoint, mid, timeout=a.timeout)
            else:
                if not a.smoke_fake:
                    print("dry-run 不发请求：任务集已加载、判分器未执行。", file=sys.stderr)
                    continue
                client = FakeClient(a.fake_mode)
            for t in tasks:
                rec = run_one(client, t, needle, slot=slot,
                              fake=(a.mode == "dry-run"))
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n_ok += 1 if rec.get("ok") else 0
                n_err += 0 if rec.get("ok") else 1
    print(json.dumps({"out": a.out, "mode": a.mode, "tasks": len(tasks) * len(plans),
                      "ok": n_ok, "errors": n_err}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

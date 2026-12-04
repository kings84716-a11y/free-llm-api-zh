"""负向测试：把资产故意改坏，确认 check_round4.py 真的会 FAIL（而不是空转 PASS）。

做法：把整个 EP02 目录复制到临时目录，改坏一处，再跑副本里的 check。
"""
import json
import os
import shutil
import subprocess
import sys

SRC = "/home/ubuntu/free-api-hub/video/ep02-16gb-mac-role-based-models"
TMP = "/tmp/ep02_negcheck"


def run_case(name, mutate, expect_kw):
    d = os.path.join(TMP, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(SRC, d, ignore=shutil.ignore_patterns("__pycache__", "*.mp4", "audio"))
    mutate(d)
    r = subprocess.run([sys.executable, os.path.join(d, "check_round4.py")],
                       capture_output=True, text=True, cwd=d)
    hit = expect_kw in r.stdout
    status = "CAUGHT" if (r.returncode != 0 and hit) else "MISSED"
    print(f"[{status}] {name}  rc={r.returncode}  want≈{expect_kw!r}")
    if status == "MISSED":
        print(r.stdout[-800:], r.stderr[-400:])
    return status == "CAUGHT"


def edit_json(path, fn):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    fn(d)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def m_headroom(d):
    edit_json(os.path.join(d, "models_final.json"),
              lambda x: x["models"][0].__setitem__("headroom_gib", 5.22))


def m_six_models(d):
    edit_json(os.path.join(d, "models_final.json"),
              lambda x: x["models"].append(dict(x["models"][0], slot="M9")))


def m_x2_refused(d):
    edit_json(os.path.join(d, "models_final.json"),
              lambda x: x["counter_examples"][1].__setitem__("gate", "refused_by_budget"))


def m_bench_number(d):
    def f(x):
        x["scenes"][2]["narration"] += " 实测下来是 38 tok/s。"
    edit_json(os.path.join(d, "storyboard_round4.json"), f)


def m_bench_verb(d):
    def f(x):
        x["scenes"][2]["narration"] = "这五格我都实测跑过了，M1 最强。"
    edit_json(os.path.join(d, "storyboard_round4.json"), f)


def m_budget_mix(d):
    """把预算镜头里的 7.30 换成 6.70（节点没有「旧口径」标签）——这才是真混用。"""
    def f(x):
        sc = x["scenes"][1]
        sc["budget_free"] = True
        sc["onscreen"] = [s.replace("7.30", "6.70") for s in sc["onscreen"]]
        sc["onscreen"] = [s for s in sc["onscreen"] if "旧口径" not in s]
        sc["narration"] = sc["narration"].replace("七点三", "六点七")
        x["budget"]["gib"] = 6.70
    edit_json(os.path.join(d, "storyboard_round4.json"), f)


def m_x2_as_unrunnable(d):
    def f(x):
        x["counter_examples"]["X2"]["on_screen_verb"] = "这个模型跑不动，超预算"
    edit_json(os.path.join(d, "storyboard_round4.json"), f)


def m_task_count(d):
    os.remove(os.path.join(d, "bench", "tasks", "code_03.json"))


def m_task_version(d):
    def f(x):
        x["taskset_version"] = "ep02.2026.11.0"
    edit_json(os.path.join(d, "bench", "tasks", "zh_mail_02.json"), f)


def m_scorecard_fake(d):
    def f(x):
        x["measured"] = False
        x["rows"][0]["pass"] = 27
    edit_json(os.path.join(d, "evidence", "round4", "scorecard.json"), f)


CASES = [
    ("headroom_wrong", m_headroom, "余量不等于"),
    ("six_models", m_six_models, "推荐格必须 5 个"),
    ("x2_as_refused", m_x2_refused, "X2 禁止标成"),
    ("fake_tok_s", m_bench_number, "性能数字"),
    ("fake_verb", m_bench_verb, "结果性动词"),
    ("budget_mix", m_budget_mix, "旧口径"),
    ("x2_unrunnable", m_x2_as_unrunnable, "X2 是装得下"),
    ("task_count", m_task_count, "任务集必须 30 条"),
    ("task_version", m_task_version, "版本不一致"),
    ("scorecard_fake", m_scorecard_fake, "未实测却出现"),
]

if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    caught = sum(run_case(*c) for c in CASES)
    print(f"\n{caught}/{len(CASES)} 负向用例被拦住")
    sys.exit(0 if caught == len(CASES) else 1)

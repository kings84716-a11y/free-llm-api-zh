# EP02 · 16GB Mac 的真实常驻模型（按分工推荐）

> 证据等级 **E2（预算账）**，本机实测 **0 条**。所有 pass / 质量分 / TTFT / tok/s 一律 `pending`。

## 文件

| 文件 | 作用 |
|---|---|
| `models_final.json` / `.md` | 五模型最终名单（分工 / repo / license / 权重 / KV / 常驻 / 余量）+ 两个反例 |
| `video_blueprint_round4.md` | 方案正文：口径、名单、30 题设计、跑批流程、分镜结构、红线 |
| `storyboard_round4.json` | 竖屏 12 镜 / 360 s（设计值），实测镜全 pending |
| `bench/tasks/*.json` | 30 条任务（6 类 × 5），每题含 prompt / 评分规则 / 通过标准 |
| `bench/tasks/needle.txt` | 8K 长上下文正文（8272 B，sha256 记在 5 道长题里） |
| `bench/make_tasks.py` | 任务集生成器（改题改这里再重跑，保证 needle 字节/哈希自洽） |
| `bench/run_bench.py` | 跑批器：`--mode dry-run`（默认，不联网）/ `--mode live --endpoint ...` |
| `bench/build_scorecard.py` | 评分卡汇总；无真实结果 → 全 pending，synthetic 一律拒收 |
| `evidence/round4/scorecard.json` / `.md` | 当前评分卡（0/5 格，全部 pending） |
| `check_round4.py` | 硬校验：名单 / 任务数 / 虚构实测 / 预算口径 / 反例性质 |
| `_negcheck_round4.py` | 负向自测：故意改坏 10 处，确认校验器都能拦住 |

## 常用命令

```bash
python3 bench/make_tasks.py                       # 重新生成任务集
python3 bench/run_bench.py --mode dry-run --out bench/results/dryrun.jsonl
python3 bench/run_bench.py --mode dry-run --smoke-fake --out bench/results/dryrun_fake.jsonl
python3 bench/build_scorecard.py                  # 汇总（现在只会得到 pending）
python3 check_round4.py && echo 可以开拍
python3 _negcheck_round4.py                       # 校验器自身是否有效
```

真机跑分（在 Mac 上，本集不做）：

```bash
python3 bench/run_bench.py --mode live --endpoint http://127.0.0.1:8000/v1 \
    --slot M1 --model Qwen3.5-4B-MLX-4bit --out bench/results/M1_E1.jsonl
```

## 预算口径（只用一个）

```
oMLX heavy：16 − 系统4.0 − 杂项1.2 − 运行时2.3 − 安全1.2 = 7.30 GiB
```

旧视频的 `6.70 GiB`（llama.cpp）只用于对账，**不可混用**（差 0.60，运行时开销不同）。
只算**单独常驻**：M1 + M3 = 7.51 G 已经破账，切换靠卸载重载。

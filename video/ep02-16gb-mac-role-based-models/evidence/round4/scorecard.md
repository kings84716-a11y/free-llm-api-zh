# EP02 评分卡（自动生成，勿手改）

- 生成器：`bench/build_scorecard.py`　预算：oMLX-heavy 7.3 GiB
- 已完成格位：0/5　实测有效：否（全部 pending）

| 格 | 分工 | 常驻 | 余量 | 通过 | 质量 | TTFT | tok/s | 状态 |
|---|---|---|---|---|---|---|---|---|
| M1 | 通用 / 中文 | 3.08 G | +4.22 G | pending | pending | pending | pending | pending |
| M2 | 轻量高速 / 后台摘要 | 1.7 G | +5.6 G | pending | pending | pending | pending | pending |
| M3 | 代码 | 4.43 G | +2.87 G | pending | pending | pending | pending | pending |
| M4 | Agent / 工具调用 | 3.96 G | +3.34 G | pending | pending | pending | pending | pending |
| M5 | 结构化 / 推理 | 4.35 G | +2.95 G | pending | pending | pending | pending | pending |

## 被拒收的结果文件

- `dryrun.jsonl`：synthetic / dry-run 产物，禁止进评分卡
- `dryrun_allfail.jsonl`：synthetic / dry-run 产物，禁止进评分卡
- `dryrun_fake.jsonl`：synthetic / dry-run 产物，禁止进评分卡

> 所有 pending 格子在画面/口播里只能写「待测」，禁止念数字。

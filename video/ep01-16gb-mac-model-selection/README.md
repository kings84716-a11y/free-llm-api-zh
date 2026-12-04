# EP01 · 你的 Mac 到底能跑哪个本地模型？（16GB 主线）

> **定位：选型教程 / 决策工具**，不是模型清单，也不是「别装 9B」的劝退片。
>
> 主线三问：**我的 Mac 能不能跑？该装哪个？怎么验证它真的适合我？**

## 档位纪律（最重要）

| 档位 | 角色 | 证据 |
|---|---|---|
| **16GB** | **目标观众 / 决策基准**——大多数用户买的就是这个 | E2 实算（16GB 真机实测**尚未补齐**） |
| **24GB** | 创作者对照机（自有机，可拍 E1） | 只用于验证模型 + 演示「多 8GB 的跃迁」 |

**两条红线**：16GB 不得拿 24GB 结果外推；引用 24GB 必须显式标「24GB」。

## 文件地图

| 文件 | 作用 |
|---|---|
| `model_picker_guide.md` | **5 步决策法教程**（发布用长文，含命令与检查清单） |
| `evidence/decision_tree.json` | 决策树：4 内存 × 3 上下文 × 3 后端 × 5 用途 = 36 分支 |
| `evidence/decision_tree.md` | 决策树的可读摘要（含 16→24GB 跃迁表） |
| `storyboard_vertical.json` | 竖屏 17 场景分镜（含实测时长与时间码） |
| `narration_script.md` | 中文旁白稿（含数字来源对照表） |
| `live_shot_list.json` | 真机素材清单：A 组 24GB 可拍 / B 组 16GB 缺口 |
| `publish_kit.md` | 标题 / 封面 / 简介 / 标签 / 60s 剪辑点 / 发布红线 |
| `evidence/fit_table.json` | 权重字节与逐模型内存账（hwfit 实算） |
| `evidence/external_perf_ledger.json` | 社区速度数据台账（C 级，带 URL） |
| `competitor_breakdown.md` | 13 个竞品拆解（抄什么 / 躲什么） |

## 复现

```bash
# 重新算决策树（只调 model_lib/hwfit.py，不手算）
python3 video/ep01-16gb-mac-model-selection/build_decision_tree.py

# 重新测口播时长（改稿后必跑，刷新时间码要配合脚本）
python3 video/ep01-16gb-mac-model-selection/measure_narration.py

# 校验：24 项产出物一致性 + 35 项 hwfit 回归
python3 tests/test_ep01_assets.py
python3 tests/test_hwfit.py
```

## 16GB 的核心结论（8K 上下文 / llama.cpp）

| 模型 | 余量 | 判定 |
|---|---|---|
| Qwen3 4B Q4_K_M | +4.75 GiB | 🟢 日常主力 |
| Qwen3 8B Q4_K_M | +2.39 GiB | 🟡 上限档，能跑但一开长上下文就换页 |
| Qwen3 14B Q3_K_M | +3.38 GiB | 🟡 只有 3bit 档挤得进来 |
| Qwen3.8 27B IQ3_XXS | +0.26 GiB | 🟠 只能演示 |

**目前没有任何一条是 16GB 真机实测。** 视频里凡出现速度，必须念「社区实测 · 出处」。

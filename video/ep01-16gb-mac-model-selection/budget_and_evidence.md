# EP01 · 24GB 拍摄机按 16GB 预算守门：可执行测试方案

> 本文只讲**怎么测、测出来算什么等级的证据**。内存账数字由 `build_decision_tree.py` /
> `budget_gate.py` 生成，不在这里手抄。
> 结论一句话：**我们能做"预算守门 + 真机观测"，做不到"把这台 Mac 变成 16GB"。**

---

## 1. 为什么不能真的把内存限制成 16GB

| 手段 | macOS 上的实测行为 | 结论 |
|---|---|---|
| `ulimit -v` / `ulimit -m` | `cannot modify limit: Invalid argument`（Apple Silicon 上 `RLIMIT_AS` 与 `RLIMIT_RSS` 是同一常量） | 不可用 |
| `setrlimit(RLIMIT_AS)` | 同上，内核直接拒绝 | 不可用 |
| cgroups | macOS 没有 | 不可用 |
| Metal wired limit 调小 | 属于改系统/驱动参数，风险高且不属于"内存上限"语义 | **不做** |
| 外部 RSS 轮询 + kill | 只能**事后**杀掉（内存已经被占走）；`memlimit` / `stageload guard` 这类工具走的是"分配前拒绝"或"超限即杀" | 可做守护，但不是"限制成 16GB" |

所以本期的做法是三层，**不伪装**：

1. **预算守门（加载前）**：按 16GB 建账，超限的模型**根本不加载**，并留下拒绝原因。
2. **真机观测（加载后）**：采样 RSS / swap / 内存压力 / tok/s / 首 token。
3. **压力反应模拟（可选）**：`memory_pressure -S -l warn -s N` 人工制造 warn 级压力，
   只看"压力出现时系统/后端怎么反应"，**内存池根本没变小**，故不算证据。

---

## 2. 16GB 预算公式

```
预算档 16 GiB
 − (macOS 常驻 + 日常 App 基线)     ← plan_16gb_sim.py collect 实测；无实测时 4.0 + 1.5(heavy)
 − 后端运行时（取区间高值）          ← llama.cpp 1.4 / LM Studio 3.0 / mlx-lm 1.8 / ollama 2.2
 − 会话杂项                         ← 1.2
 − 安全余量                         ← 1.2
 = 权重上限（8K / 32K 同一套预算，差别只在 KV 计入「权重 + KV + 状态 + 附加」总量）
```

硬闸门：**Metal wired = 0.75 × 16 = 12.0 GiB**（按 16 算，**不是** 0.75 × 24 = 18 GiB）。

| 口径 | 权重上限 |
|---|---|
| llama.cpp / heavy（8K 或 32K） | **6.70 GiB** |
| LM Studio / heavy | **5.10 GiB** |
| llama.cpp / none（只跑模型） | 8.20 GiB |

> 8K 与 32K 预算相同 —— 32K 之所以更容易被拒，是因为 KV 涨了 4 倍，把「权重 + KV」顶过上限。

`plan_16gb_sim.py collect` 量到的基线如果来自**非 Mac** 主机（`os_gib` 为 null），
`budget_gate.load_baseline()` 会拒绝使用并退回设计假设，防止把 Linux 的读数当 Mac 基线。

---

## 3. 测试流程（每一步都有可核查产物）

| # | 命令 | 产物 | 证据角色 |
|---|---|---|---|
| 1 | `plan_16gb_sim.py collect --out evidence/16gb_sim/baseline.json` | 机型锚点 + 系统/日常 App 基线 + 压力等级 | E1（基线） |
| 2 | `plan_16gb_sim.py gate --baseline …` | 每个候选 8K/32K 的放行/拒绝表 | E2（账） |
| 3 | `plan_16gb_sim.py run --file … --kv-kib … --ctx 8192,32768` | `runs.jsonl`：闸门 + 采样序列 + tok/s + 首 token | E1_limited_budget_sim |
| 4 | `plan_16gb_sim.py check` | usable / unusable 清单 | 证据准入 |
| 5 | `plan_16gb_sim.py pressure-test --seconds 20` | reaction_sim 记录 | 仅反应模拟 |
| 6 | `plan_16gb_sim.py run --model <27B>` | `status=refused_by_budget_gate` | 闸门拒绝（可上屏） |

**流程铁律**

- 步骤 3 只允许跑步骤 2 放行的模型；`run` 内部会自己再判一次，`denied` 直接
  `status=refused_by_budget_gate` 并**不启动进程**。
- 每条 `run` 记录必带 `evidence_level=E1_limited_budget_sim`、
  `evidence_limits=[host_is_larger_than_budget, not_a_16gb_physical_machine]`；
  基线没实测时再追加 `baseline_unmeasured`。
- `check` 认为缺 `tok_s` / `peak_rss_gib` / `swap_delta_gib` / `max_pressure_level`
  的记录 **不可用**；拒绝记录本身是有效证据（证明守门生效）。
- `run` 会给出 `judgement.label`：
  - `gate_held`：预算内加载、没进压力、没换页 → 说明这套预算参数在这台机器上守住了；
  - `gate_too_loose`：预算内却进 warn / 开始 swap → **预算参数要收紧，不许嘴硬**；
  - `should_not_have_loaded`：闸门本该拒绝却跑起来了（程序性错误）。

---

## 4. 证据等级定义

| 等级 | 定义 | 本期 |
|---|---|---|
| `E1_measured` | **16GB 物理机**上的 tok/s / 峰值内存 | **0 条** |
| `E1_limited_budget_sim` | 24GB 拍摄机**按 16GB 预算守门** + 完整真机读数 | 拍摄后产生 |
| `E2_config_file` | HF 真实字节 + 原仓 config 实算（只有账） | 当前全部结论 |
| `E3_partial` | 缺量化档 / KV 参数 / 原仓 config | Gemma 3 视觉档 |
| `C` | 社区一手实测（带 URL） | 所有速度数字 |

**可称"受限实测"的**：有闸门记录 + 有完整采样读数 + 明确标 `E1_limited_budget_sim` 的结论。
**只能是"估算"的**：`E2/E3` 的内存账、任何没有本机读数的预测、32K 下被闸门拒绝后"它大概会怎样"的推断。
**永远不能说的**：把受限实测说成「16GB 真机实测」；把压力模拟说成「模拟出 16GB」。

---

## 5. macOS 观测命令清单（全部只读）

```bash
sysctl -n hw.memsize hw.model                                  # 机型锚点
vm_stat | head -12                                             # free/active/wired/compressor + swapins/outs
sysctl -n vm.swapusage                                         # swap 已用
sysctl -n kern.memorystatus_vm_pressure_level                  # 1 绿 / 2 黄 / 4 红
memory_pressure | grep "memory free percentage"                # 空闲百分比（会跑 ~1s）
ps -axo pid=,rss=,comm=                                        # 进程 RSS（mmap 会让人高估）
memory_pressure -S -l warn -s 20                               # 压力反应模拟（非证据）
```

`plan_16gb_sim.py` 把上面这些打包成 `sample_once()`，按 `--interval` 采样并落盘。

---

## 6. 拍摄机怎么取数（给剪辑的约定）

1. 顶部信息条**永远同时**写「物理 24GB / 预算 16GB」。
2. 拒绝画面：终端 `⛔ 拒绝` + 拒绝原因全屏，旁边贴「活动监视器里没有这个进程」。
3. 放行画面：`gate_held` 判定 + swap 增量 + 压力等级同屏。
4. 24GB 全余量段落：角标换成「24GB 全余量 · 不属于 16GB 结论」。
5. 任何 tok/s 必须带出处（本机 = 受限实测；其余 = 社区 C 级 + URL）。

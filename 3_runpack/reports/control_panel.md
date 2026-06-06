# Project Control Panel —— 控制面板（顶栏先看这四个数）

> 每次运行后更新。这四个数若有红，下面再漂亮也不算健康。

| 指标 | 当前值 | 红线 | 状态 |
|---|---|---|---|
| **closure（本轮自我优化是否接地）** | _上一轮 v0.5→v1.0：closed_ | 封闭轮禁记 improvement | 🔴 待首个外部见证 |
| **primary endpoint**（最近一次 HSR：Kernel 轨 next-step 决策质量是否优于 baseline） | _未结算_ | 无外部结算=不得称改进 | 🟡 待 HSR-0001 |
| **calibration_debt**（到期未结算的概率主张数） | 0 | >阈值则 Exit Ticket 拒放 V4/V5 | 🟢 |
| **sunset_candidates**（重流程零拦错的组件数） | 0 | 有则须走 off-run | 🟢 |
| **open RBRs**（未修复的推理 bug） | 0 | 高赌注未修=阻断 | 🟢 |

## 二级仪表（辅助，不得僭越 primary endpoint）

- 反膨胀净增量（本版加几/砍几/净几）：`<填>`
- 最近 Reliability Report：`reliability/<period>_report.md`
- 最近 Decision Diff：`reports/decision_diffs.md`

> 警报规则：当二级仪表全面变绿而 primary endpoint 未改善 → 判**测量学漂移**，触发测量学封顶（规格 §5.5），相关新测量层进 Sunset 候选。

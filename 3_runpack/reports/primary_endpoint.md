# Primary Endpoint —— 唯一一级判据

**预注册定义（不可事后修改）：** 在相同人时预算下，真实案例中 Kernel 轨的 next-step 决策质量是否优于 baseline 轨。

> 一切二级仪表（反膨胀计数、校准分、信度系数、可复现率）都是辅助，**不得僭越**这条。

## 结算记录

| HSR id | 任务 | resolve_by | action_changed | errors_caught | kernel 人时 | baseline 人时 | 外行复核耗时 | verdict |
|---|---|---|---|---|---|---|---|---|
| HSR-0001 | _待填真实任务_ | — | — | — | — | — | — | pending |

## 判读规则

- `verdict = kernel_better`：Kernel 轨改了行动**或**抓到 baseline 会漏的错，且人时不显著更高 → 支持本版机制。
- `verdict = no_difference`：机制未在此任务体现价值 → 相关新机制进 Sunset 候选。
- `verdict = baseline_better`：机制净拖累 → 触发回退讨论（regression）。

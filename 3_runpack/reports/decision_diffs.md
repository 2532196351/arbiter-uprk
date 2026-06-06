# Decision Diffs —— 版本/案例升级判决账

> 准入门槛：记为 `improvement` 必须有一次 Hard Settlement Run 的外部结果支撑；否则最多 `inconclusive`。该判据由 `closure_check` 机检（见 [closure_check.md](closure_check.md)）。

## v0.5 → v1.0（系统级 · 已记账）

```
SystemDecisionDiff // ARBITER-UPRK v0.5(探索日志) -> v1.0(规格定稿)
frame_diff:    无重构。边界从"无强制约束的探索日志"收紧为"具约束力规格 + runtime 硬闸"。
claim_diff:    新增承重主张——"内部测量若不锚定外部现实即缸中之脑"（来自独立审计，升为不变量）。
evidence_diff: 仍主要是论证 + v0.5 的 5 个示例案例；外部现实结算 = 0（HSR 尚未跑）。
action_diff:   Exit Ticket 从 checklist 升为 runtime 硬闸；Decision Diff 钉到外部现实准入门槛；
               deferred verdict 收紧为有界、default-deny、独立签字、宽限≤1 窗口。
attack_diff:   红队矛头转向 v1.0 自己（见各部分末尾残余风险）。
cost_diff:     一份完整规格文档。
verdict:       inconclusive —— 兑现"把每处自审钉一根现实桩"，
               但 primary endpoint 尚无外部结算，不得记为 improvement。
closure:       closed —— evidence_diff 外部结算=0，本轮未接地；
               按 closure_check 规则 closed→inconclusive 封顶（禁记 improvement 与
               conditional-improvement）；早期标的 conditional-improvement 已下调（自审 v1.0.1·T2）。
```

## v1.0.1 → v1.0.2（系统级 · 补"最佳估计引擎"）

```
SystemDecisionDiff // v1.0.1 -> v1.0.2
frame_diff:    无重构。应用户反馈补强"不确定主张的最佳估计"。
claim_diff:    净 +1 显式模块（最佳估计引擎）；它是把既有"外部视角/基率"扩成完整方法
               阶梯（参照类→贝叶斯→对手类型化→鲁棒区间→聚合），非全新子系统。新增承重主张 0。
evidence_diff: 外部现实结算 = 0（HSR 仍未跑）。依据=决策论/博弈论/贝叶斯/校准/学习理论
               的标准结果（内部论证 V1）。
action_diff:   改 L1 内核(加第 2.5 步)、L2 skill(加 2.5 节)、cheatsheet(加方法阶梯表)。
attack_diff:   自攻：该引擎仍只产 [模型最优]/V2 估计；未经一次校准结算前不得宣称"估得准"，
               按 §5.5 同样在 probation。
cost_diff:     三处文档小幅增补 + 重打包 skill。
closure:       closed —— evidence_diff 外部结算=0，本轮未接地。
verdict:       inconclusive —— closure_check 规则 closed→inconclusive 强制封顶；
               该引擎的价值只有靠 Calibration Scorecard 的 Brier track record 兑现。
```

## 下一条（待 HSR-0001 结算后回填）

```
SystemDecisionDiff // v1.0 -> v1.1
verdict: <pending —— 取决于 HSR-0001 的 primary endpoint 外部结果>
```

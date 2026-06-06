# Sunset Ledger —— 日落分类账

状态机：`active → sunset_candidate → off_run → deprecate → graveyard → (revival)`。规则见规格第五部分 5.2。

## deferred verdict 边界（default-deny，照此判，不得放宽）

| 规则项 | 硬约束 |
|---|---|
| delayed-benefit 定义 | 价值只能在 `resolve_by` 后兑现，仅限 Calibration / Pre-mortem 两类 |
| 谁批准 | 独立审计人签字（非组件作者、非治理层负责人）；无签字→不予 |
| 最长宽限 | ≤1 个收益窗口，不得以"还需观察"续期 |
| 自动失效 | resolve_by 到期未兑现 → deferred 失效，落回主流程 |
| 默认裁决 | default-deny；burden 恒在组件，禁止反转成"审计者证明它永无价值" |

## 复活防污染

复活即 `reset observation_window`、打标 `revived@run-N`；复活前后运行**不得**混入同一统计样本。

## 分类账条目

```yaml
# 示例条目（填真实组件后替换）
- component_id:        EQV-6 (六维评分)
  state:              graveyard
  trigger:            N=5 运行, excessive×3, decision_changed=0, errors_caught=0
  off_run_evidence:   关停六维仅留 triage, 5/5 运行决策不变, 成本下降
  deferred:           false   # EQV 收益应即时体现于决策, 非延迟收益
  reason:             伪精度, 六维对决策零边际信息
  revival_condition:  出现一案例：六维联合评分确实改变了某承重★决策（而非仅最弱维度）
  graveyard_since:    <run-id>
  revived_at:         null
```
